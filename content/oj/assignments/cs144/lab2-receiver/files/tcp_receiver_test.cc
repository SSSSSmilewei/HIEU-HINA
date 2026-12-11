#include "tcp_receiver.hh"
#include "tests.hh"

#include <optional>
#include <string>

using namespace std;

HIANA_CASE( before_syn_no_ackno )
{
  ByteStream bs( 40000 );
  Reassembler reas;
  TCPReceiver rcv;
  auto msg = rcv.send( bs.writer() );
  CHECK( not msg.ackno.has_value() );
  CHECK_EQ( msg.window_size, uint16_t( 40000 ) );
  CHECK( not msg.RST );
}

HIANA_CASE( syn_only )
{
  ByteStream bs( 40000 );
  Reassembler reas;
  TCPReceiver rcv;
  rcv.receive( TCPSenderMessage { .seqno = Wrap32( 1234 ), .SYN = true }, reas, bs.writer() );
  auto msg = rcv.send( bs.writer() );
  CHECK( msg.ackno.has_value() );
  CHECK( *msg.ackno == Wrap32( 1235 ) );
  CHECK_EQ( bs.writer().bytes_pushed(), uint64_t( 0 ) );
}

HIANA_CASE( syn_with_payload )
{
  ByteStream bs( 40000 );
  Reassembler reas;
  TCPReceiver rcv;
  rcv.receive( TCPSenderMessage { .seqno = Wrap32( 500 ), .SYN = true, .payload = "hello" }, reas, bs.writer() );
  CHECK_EQ( bs.writer().bytes_pushed(), uint64_t( 5 ) );
  auto msg = rcv.send( bs.writer() );
  CHECK( *msg.ackno == Wrap32( 500 + 1 + 5 ) );
}

HIANA_CASE( out_of_order_held_back )
{
  ByteStream bs( 40000 );
  Reassembler reas;
  TCPReceiver rcv;
  rcv.receive( TCPSenderMessage { .seqno = Wrap32( 0 ), .SYN = true }, reas, bs.writer() );
  rcv.receive( TCPSenderMessage { .seqno = Wrap32( 0 + 1 + 5 ) /* bytes 5..10 */ , .payload = "world" }, reas, bs.writer() );
  CHECK_EQ( bs.writer().bytes_pushed(), uint64_t( 0 ) );
  auto msg = rcv.send( bs.writer() );
  CHECK( *msg.ackno == Wrap32( 1 ) ); // nothing contiguous received yet
  rcv.receive( TCPSenderMessage { .seqno = Wrap32( 1 ), .payload = "hello" }, reas, bs.writer() );
  CHECK_EQ( bs.writer().bytes_pushed(), uint64_t( 10 ) );
  CHECK( *rcv.send( bs.writer() ).ackno == Wrap32( 11 ) );
}

HIANA_CASE( fin_acked_when_complete )
{
  ByteStream bs( 40000 );
  Reassembler reas;
  TCPReceiver rcv;
  rcv.receive( TCPSenderMessage { .seqno = Wrap32( 9 ), .SYN = true, .payload = "hi" }, reas, bs.writer() );
  auto m1 = rcv.send( bs.writer() );
  CHECK( *m1.ackno == Wrap32( 9 + 3 ) );
  CHECK( not bs.writer().is_closed() );
  rcv.receive( TCPSenderMessage { .seqno = Wrap32( 9 + 3 ), .FIN = true }, reas, bs.writer() );
  CHECK( bs.writer().is_closed() );
  auto m2 = rcv.send( bs.writer() );
  CHECK( *m2.ackno == Wrap32( 9 + 3 + 1 ) ); // FIN occupies one seqno
}

HIANA_CASE( fin_out_of_order )
{
  ByteStream bs( 40000 );
  Reassembler reas;
  TCPReceiver rcv;
  rcv.receive( TCPSenderMessage { .seqno = Wrap32( 100 ), .SYN = true }, reas, bs.writer() );
  // FIN arrives before the last payload segment
  rcv.receive( TCPSenderMessage { .seqno = Wrap32( 100 + 4 ), .FIN = true }, reas, bs.writer() );
  CHECK( not bs.writer().is_closed() );
  CHECK( *rcv.send( bs.writer() ).ackno == Wrap32( 101 ) );
  rcv.receive( TCPSenderMessage { .seqno = Wrap32( 101 ), .payload = "abc" }, reas, bs.writer() );
  CHECK( bs.writer().is_closed() );
  CHECK_EQ( bs.writer().bytes_pushed(), uint64_t( 3 ) );
  CHECK( *rcv.send( bs.writer() ).ackno == Wrap32( 105 ) );
}

HIANA_CASE( window_size_caps_at_16_bits )
{
  ByteStream bs( 100000 );
  Reassembler reas;
  TCPReceiver rcv;
  CHECK_EQ( rcv.send( bs.writer() ).window_size, uint16_t( 0xFFFF ) );
  rcv.receive( TCPSenderMessage { .seqno = Wrap32( 0 ), .SYN = true, .payload = string( 30000, 'x' ) }, reas, bs.writer() );
  CHECK_EQ( rcv.send( bs.writer() ).window_size, uint16_t( 0xFFFF ) );
  rcv.receive( TCPSenderMessage { .seqno = Wrap32( 30001 ), .payload = string( 30000, 'y' ) }, reas, bs.writer() );
  CHECK_EQ( rcv.send( bs.writer() ).window_size, uint16_t( 40000 ) ); // 100000 - 60000, below the cap now
}

HIANA_CASE( duplicate_syn_ignored )
{
  ByteStream bs( 40000 );
  Reassembler reas;
  TCPReceiver rcv;
  rcv.receive( TCPSenderMessage { .seqno = Wrap32( 555 ), .SYN = true }, reas, bs.writer() );
  CHECK( *rcv.send( bs.writer() ).ackno == Wrap32( 556 ) );
  // retransmitted SYN with payload: payload is real, ISN not re-registered
  rcv.receive( TCPSenderMessage { .seqno = Wrap32( 555 ), .SYN = true, .payload = "ab" }, reas, bs.writer() );
  CHECK( *rcv.send( bs.writer() ).ackno == Wrap32( 558 ) );
  CHECK_EQ( bs.writer().bytes_pushed(), uint64_t( 2 ) );
}

HIANA_CASE( rst_marks_error )
{
  ByteStream bs( 40000 );
  Reassembler reas;
  TCPReceiver rcv;
  rcv.receive( TCPSenderMessage { .seqno = Wrap32( 1 ), .SYN = true }, reas, bs.writer() );
  rcv.receive( TCPSenderMessage { .seqno = Wrap32( 2 ), .RST = true }, reas, bs.writer() );
  CHECK( bs.reader().has_error() );
  CHECK( rcv.send( bs.writer() ).RST );
}

HIANA_CASE( full_stream_reassembly )
{
  ByteStream bs( 100 );
  Reassembler reas;
  TCPReceiver rcv;
  rcv.receive( TCPSenderMessage { .seqno = Wrap32( 777 ), .SYN = true }, reas, bs.writer() );
  rcv.receive( TCPSenderMessage { .seqno = Wrap32( 777 + 4 ), .payload = "def", .FIN = true }, reas, bs.writer() );
  CHECK( *rcv.send( bs.writer() ).ackno == Wrap32( 778 ) );
  rcv.receive( TCPSenderMessage { .seqno = Wrap32( 778 ), .payload = "abc" }, reas, bs.writer() );
  CHECK( bs.writer().is_closed() );
  CHECK_EQ( bs.writer().bytes_pushed(), uint64_t( 6 ) );
  CHECK( *rcv.send( bs.writer() ).ackno == Wrap32( 777 + 8 ) );
  string got;
  read( bs.reader(), 6, got );
  CHECK_EQ( got, string( "abcdef" ) );
  CHECK( bs.reader().is_finished() );
}

static const hiana::Case CASES[] = {
  { "before_syn_no_ackno", case_before_syn_no_ackno },
  { "syn_only", case_syn_only },
  { "syn_with_payload", case_syn_with_payload },
  { "out_of_order_held_back", case_out_of_order_held_back },
  { "fin_acked_when_complete", case_fin_acked_when_complete },
  { "fin_out_of_order", case_fin_out_of_order },
  { "window_size_caps_at_16_bits", case_window_size_caps_at_16_bits },
  { "duplicate_syn_ignored", case_duplicate_syn_ignored },
  { "rst_marks_error", case_rst_marks_error },
  { "full_stream_reassembly", case_full_stream_reassembly },
};

int main()
{
  hiana::run_all( CASES, sizeof( CASES ) / sizeof( CASES[0] ) );
  return 0;
}
