#include "tcp_sender.hh"
#include "tests.hh"

#include <optional>
#include <string>

using namespace std;

static constexpr uint64_t TEST_RTO = 4000;

static ByteStream mk_stream( uint64_t cap )
{
  return ByteStream( cap );
}

HIANA_CASE( first_push_sends_syn )
{
  ByteStream bs = mk_stream( 100 );
  TCPSender sender( TEST_RTO, Wrap32( 12345 ) );
  sender.push( bs.reader() );
  auto msg = sender.maybe_send();
  REQUIRE_SENT( msg );
  CHECK( msg->seqno == Wrap32( 12345 ) );
  CHECK( msg->SYN );
  CHECK( msg->payload.empty() );
  CHECK( not msg->FIN );
  CHECK_EQ( sender.sequence_numbers_in_flight(), uint64_t( 1 ) );
  CHECK( not sender.maybe_send().has_value() ); // nothing else pending
}

HIANA_CASE( short_writes_sequence )
{
  ByteStream bs = mk_stream( 100 );
  TCPSender sender( TEST_RTO, Wrap32( 100 ) );
  sender.push( bs.reader() ); // SYN (window still defaults to 1: only SYN goes out)
  auto m0 = sender.maybe_send();
  REQUIRE_SENT( m0 );
  CHECK( m0->SYN );
  sender.receive( TCPReceiverMessage { .ackno = Wrap32( 101 ), .window_size = 100 } );
  bs.writer().push( "ab" );
  sender.push( bs.reader() );
  auto m1 = sender.maybe_send();
  REQUIRE_SENT( m1 );
  CHECK( m1->seqno == Wrap32( 101 ) );
  CHECK_EQ( m1->payload, string( "ab" ) );
  CHECK( not m1->SYN );
  CHECK_EQ( sender.sequence_numbers_in_flight(), uint64_t( 2 ) );
  bs.writer().push( "cd" );
  sender.push( bs.reader() );
  auto m2 = sender.maybe_send();
  REQUIRE_SENT( m2 );
  CHECK( m2->seqno == Wrap32( 103 ) );
  CHECK_EQ( m2->payload, string( "cd" ) );
  CHECK_EQ( sender.sequence_numbers_in_flight(), uint64_t( 4 ) );
}

HIANA_CASE( window_is_respected )
{
  ByteStream bs = mk_stream( 1000 );
  TCPSender sender( TEST_RTO, Wrap32( 0 ) );
  sender.push( bs.reader() );
  (void)sender.maybe_send(); // SYN
  sender.receive( TCPReceiverMessage { .ackno = Wrap32( 1 ), .window_size = 4 } );
  bs.writer().push( "hello world" ); // 11 bytes, window is 4
  sender.push( bs.reader() );
  auto m1 = sender.maybe_send();
  REQUIRE_SENT( m1 );
  CHECK_EQ( m1->payload, string( "hell" ) );
  CHECK( not sender.maybe_send().has_value() ); // window full
  sender.receive( TCPReceiverMessage { .ackno = Wrap32( 5 ), .window_size = 4 } );
  sender.push( bs.reader() );
  auto m2 = sender.maybe_send();
  REQUIRE_SENT( m2 );
  CHECK( m2->seqno == Wrap32( 5 ) );
  CHECK_EQ( m2->payload, string( "o wo" ) );
}

HIANA_CASE( zero_window_treated_as_one )
{
  ByteStream bs = mk_stream( 100 );
  TCPSender sender( TEST_RTO, Wrap32( 0 ) );
  sender.push( bs.reader() );
  (void)sender.maybe_send(); // SYN
  sender.receive( TCPReceiverMessage { .ackno = Wrap32( 1 ), .window_size = 0 } );
  bs.writer().push( "abcdef" );
  sender.push( bs.reader() );
  auto m = sender.maybe_send();
  REQUIRE_SENT( m );
  CHECK_EQ( m->payload, string( "a" ) );
  CHECK_EQ( sender.sequence_numbers_in_flight(), uint64_t( 1 ) );
  CHECK( not sender.maybe_send().has_value() );
  // window stays truly zero in the sender's memory: not remembered as 1
  sender.receive( TCPReceiverMessage { .ackno = Wrap32( 2 ), .window_size = 0 } );
  bs.writer().push( "xyz" );
  sender.push( bs.reader() );
  auto m2 = sender.maybe_send();
  REQUIRE_SENT( m2 );
  CHECK_EQ( m2->payload, string( "b" ) );
}

HIANA_CASE( max_payload_split )
{
  ByteStream bs = mk_stream( 100000 );
  TCPSender sender( TEST_RTO, Wrap32( 0 ) );
  sender.push( bs.reader() );
  (void)sender.maybe_send(); // SYN
  sender.receive( TCPReceiverMessage { .ackno = Wrap32( 1 ), .window_size = 4000 } );
  bs.writer().push( string( 3000, 'x' ) );
  sender.push( bs.reader() );
  auto m1 = sender.maybe_send();
  REQUIRE_SENT( m1 );
  CHECK_EQ( m1->payload.size(), uint64_t( 1452 ) );
  auto m2 = sender.maybe_send();
  REQUIRE_SENT( m2 );
  CHECK_EQ( m2->payload.size(), uint64_t( 1452 ) );
  auto m3 = sender.maybe_send();
  REQUIRE_SENT( m3 );
  CHECK_EQ( m3->payload.size(), uint64_t( 96 ) );
  CHECK( not sender.maybe_send().has_value() );
}

HIANA_CASE( fin_occupies_a_seqno )
{
  ByteStream bs = mk_stream( 100 );
  TCPSender sender( TEST_RTO, Wrap32( 7000 ) );
  sender.push( bs.reader() );
  (void)sender.maybe_send(); // SYN
  sender.receive( TCPReceiverMessage { .ackno = Wrap32( 7001 ), .window_size = 100 } );
  bs.writer().push( "hi" );
  bs.writer().close();
  sender.push( bs.reader() );
  auto m = sender.maybe_send();
  REQUIRE_SENT( m );
  CHECK_EQ( m->payload, string( "hi" ) );
  CHECK( m->FIN );
  CHECK_EQ( sender.sequence_numbers_in_flight(), uint64_t( 3 ) );
  sender.receive( TCPReceiverMessage { .ackno = Wrap32( 7004 ), .window_size = 100 } );
  CHECK_EQ( sender.sequence_numbers_in_flight(), uint64_t( 0 ) );
  CHECK( not sender.maybe_send().has_value() );
}

HIANA_CASE( retransmit_on_rto_expiry )
{
  ByteStream bs = mk_stream( 100 );
  TCPSender sender( TEST_RTO, Wrap32( 300 ) );
  sender.push( bs.reader() );
  auto m0 = sender.maybe_send(); // SYN
  REQUIRE_SENT( m0 );
  sender.tick( TEST_RTO - 1 );
  CHECK_EQ( sender.consecutive_retransmissions(), uint64_t( 0 ) );
  CHECK( not sender.maybe_send().has_value() );
  sender.tick( 1 ); // timer expires
  auto m1 = sender.maybe_send();
  REQUIRE_SENT( m1 );
  CHECK( m1->seqno == Wrap32( 300 ) );
  CHECK( m1->SYN );
  CHECK_EQ( sender.consecutive_retransmissions(), uint64_t( 1 ) );
  sender.tick( TEST_RTO * 2 - 1 ); // RTO doubled to 8000: one tick just short of it
  CHECK( not sender.maybe_send().has_value() );
  CHECK_EQ( sender.consecutive_retransmissions(), uint64_t( 1 ) );
  sender.tick( 1 ); // now the doubled timer expired
  auto m2 = sender.maybe_send();
  REQUIRE_SENT( m2 );
  CHECK_EQ( sender.consecutive_retransmissions(), uint64_t( 2 ) );
}

HIANA_CASE( new_ack_resets_rto )
{
  ByteStream bs = mk_stream( 100 );
  TCPSender sender( TEST_RTO, Wrap32( 300 ) );
  sender.push( bs.reader() );
  (void)sender.maybe_send(); // SYN
  sender.tick( TEST_RTO );
  (void)sender.maybe_send(); // 1st retransmission
  CHECK_EQ( sender.consecutive_retransmissions(), uint64_t( 1 ) );
  sender.receive( TCPReceiverMessage { .ackno = Wrap32( 301 ), .window_size = 100 } );
  CHECK_EQ( sender.consecutive_retransmissions(), uint64_t( 0 ) );
  CHECK_EQ( sender.sequence_numbers_in_flight(), uint64_t( 0 ) );
  // timer stopped: no more retransmissions
  sender.tick( TEST_RTO * 4 );
  CHECK( not sender.maybe_send().has_value() );
  CHECK_EQ( sender.consecutive_retransmissions(), uint64_t( 0 ) );
}

HIANA_CASE( earliest_outstanding_retransmitted )
{
  ByteStream bs = mk_stream( 100 );
  TCPSender sender( TEST_RTO, Wrap32( 0 ) );
  sender.push( bs.reader() );
  (void)sender.maybe_send(); // SYN
  sender.receive( TCPReceiverMessage { .ackno = Wrap32( 1 ), .window_size = 100 } );
  bs.writer().push( "aa" );
  sender.push( bs.reader() );
  (void)sender.maybe_send();
  bs.writer().push( "bb" );
  sender.push( bs.reader() );
  (void)sender.maybe_send();
  CHECK_EQ( sender.sequence_numbers_in_flight(), uint64_t( 4 ) );
  sender.tick( TEST_RTO );
  auto m = sender.maybe_send();
  REQUIRE_SENT( m );
  CHECK( m->seqno == Wrap32( 1 ) );
  CHECK_EQ( m->payload, string( "aa" ) );
  CHECK_EQ( sender.consecutive_retransmissions(), uint64_t( 1 ) );
  // ack both segments; only then does the timer stop
  sender.receive( TCPReceiverMessage { .ackno = Wrap32( 5 ), .window_size = 100 } );
  CHECK_EQ( sender.sequence_numbers_in_flight(), uint64_t( 0 ) );
  sender.tick( TEST_RTO );
  CHECK( not sender.maybe_send().has_value() );
}

HIANA_CASE( fully_acked_segment_removed_only_when_complete )
{
  ByteStream bs = mk_stream( 100 );
  TCPSender sender( TEST_RTO, Wrap32( 0 ) );
  sender.push( bs.reader() );
  (void)sender.maybe_send(); // SYN
  sender.receive( TCPReceiverMessage { .ackno = Wrap32( 1 ), .window_size = 100 } );
  bs.writer().push( "abcd" );
  sender.push( bs.reader() ); // one segment "abcd"
  (void)sender.maybe_send();
  CHECK_EQ( sender.sequence_numbers_in_flight(), uint64_t( 4 ) );
  sender.receive( TCPReceiverMessage { .ackno = Wrap32( 3 ), .window_size = 100 } ); // partial
  CHECK_EQ( sender.sequence_numbers_in_flight(), uint64_t( 4 ) ); // still fully outstanding
  sender.receive( TCPReceiverMessage { .ackno = Wrap32( 5 ), .window_size = 100 } );
  CHECK_EQ( sender.sequence_numbers_in_flight(), uint64_t( 0 ) );
}

HIANA_CASE( impossible_ack_ignored )
{
  ByteStream bs = mk_stream( 100 );
  TCPSender sender( TEST_RTO, Wrap32( 0 ) );
  sender.push( bs.reader() );
  (void)sender.maybe_send(); // SYN, next seqno is 1
  sender.receive( TCPReceiverMessage { .ackno = Wrap32( 1000 ), .window_size = 100 } );
  CHECK_EQ( sender.sequence_numbers_in_flight(), uint64_t( 1 ) ); // unchanged
  CHECK_EQ( sender.consecutive_retransmissions(), uint64_t( 0 ) );
}

HIANA_CASE( empty_message_not_tracked )
{
  ByteStream bs = mk_stream( 100 );
  TCPSender sender( TEST_RTO, Wrap32( 42 ) );
  sender.push( bs.reader() );
  (void)sender.maybe_send(); // SYN
  sender.receive( TCPReceiverMessage { .ackno = Wrap32( 43 ), .window_size = 100 } );
  auto empty = sender.send_empty_message();
  CHECK( empty.seqno == Wrap32( 43 ) );
  CHECK( empty.payload.empty() );
  CHECK( not empty.SYN );
  CHECK( not empty.FIN );
  CHECK_EQ( sender.sequence_numbers_in_flight(), uint64_t( 0 ) );
  sender.tick( TEST_RTO * 8 );
  CHECK( not sender.maybe_send().has_value() ); // never retransmitted
}

HIANA_CASE( fin_retransmitted_with_flag )
{
  ByteStream bs = mk_stream( 100 );
  TCPSender sender( TEST_RTO, Wrap32( 0 ) );
  sender.push( bs.reader() );
  (void)sender.maybe_send(); // SYN
  sender.receive( TCPReceiverMessage { .ackno = Wrap32( 1 ), .window_size = 100 } );
  bs.writer().push( "x" );
  bs.writer().close();
  sender.push( bs.reader() );
  auto m = sender.maybe_send();
  REQUIRE_SENT( m );
  CHECK( m->FIN );
  CHECK_EQ( sender.sequence_numbers_in_flight(), uint64_t( 2 ) );
  sender.tick( TEST_RTO );
  auto r = sender.maybe_send();
  REQUIRE_SENT( r );
  CHECK( r->FIN );
  CHECK_EQ( r->payload, string( "x" ) );
}

HIANA_CASE( timer_accumulates_across_ticks )
{
  ByteStream bs = mk_stream( 100 );
  TCPSender sender( TEST_RTO, Wrap32( 0 ) );
  sender.push( bs.reader() );
  (void)sender.maybe_send(); // SYN
  for ( int i = 0; i < 3; i++ ) {
    sender.tick( TEST_RTO / 4 );
    CHECK( not sender.maybe_send().has_value() );
  }
  sender.tick( TEST_RTO / 4 ); // total = RTO
  auto m = sender.maybe_send();
  REQUIRE_SENT( m );
  CHECK( m->SYN );
}

static const hiana::Case CASES[] = {
  { "first_push_sends_syn", case_first_push_sends_syn },
  { "short_writes_sequence", case_short_writes_sequence },
  { "window_is_respected", case_window_is_respected },
  { "zero_window_treated_as_one", case_zero_window_treated_as_one },
  { "max_payload_split", case_max_payload_split },
  { "fin_occupies_a_seqno", case_fin_occupies_a_seqno },
  { "retransmit_on_rto_expiry", case_retransmit_on_rto_expiry },
  { "new_ack_resets_rto", case_new_ack_resets_rto },
  { "earliest_outstanding_retransmitted", case_earliest_outstanding_retransmitted },
  { "fully_acked_segment_removed_only_when_complete", case_fully_acked_segment_removed_only_when_complete },
  { "impossible_ack_ignored", case_impossible_ack_ignored },
  { "empty_message_not_tracked", case_empty_message_not_tracked },
  { "fin_retransmitted_with_flag", case_fin_retransmitted_with_flag },
  { "timer_accumulates_across_ticks", case_timer_accumulates_across_ticks },
};

int main()
{
  hiana::run_all( CASES, sizeof( CASES ) / sizeof( CASES[0] ) );
  return 0;
}
