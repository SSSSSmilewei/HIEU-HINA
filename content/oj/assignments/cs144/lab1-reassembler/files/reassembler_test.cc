#include "reassembler.hh"
#include "tests.hh"

#include <numeric>
#include <string>

using namespace std;

static Writer& mk( ByteStream& bs ) { return bs.writer(); }

HIANA_CASE( empty_insert_is_noop )
{
  ByteStream bs( 100 );
  Reassembler reas;
  reas.insert( 0, "", false, mk( bs ) );
  CHECK_EQ( bs.reader().bytes_buffered(), uint64_t( 0 ) );
  CHECK_EQ( reas.bytes_pending(), uint64_t( 0 ) );
  CHECK( not bs.reader().is_finished() );
}

HIANA_CASE( in_order_writes_through )
{
  ByteStream bs( 100 );
  Reassembler reas;
  reas.insert( 0, "hello", false, mk( bs ) );
  CHECK_EQ( bs.writer().bytes_pushed(), uint64_t( 5 ) );
  CHECK_EQ( bs.reader().peek(), string_view( "hello" ) );
  CHECK_EQ( reas.bytes_pending(), uint64_t( 0 ) );
}

HIANA_CASE( out_of_order_is_buffered_then_released )
{
  ByteStream bs( 100 );
  Reassembler reas;
  reas.insert( 5, "world", false, mk( bs ) );
  CHECK_EQ( reas.bytes_pending(), uint64_t( 5 ) );
  CHECK_EQ( bs.writer().bytes_pushed(), uint64_t( 0 ) );
  reas.insert( 0, "hello", false, mk( bs ) );
  CHECK_EQ( bs.writer().bytes_pushed(), uint64_t( 10 ) );
  CHECK_EQ( bs.reader().peek(), string_view( "helloworld" ) );
  CHECK_EQ( reas.bytes_pending(), uint64_t( 0 ) );
}

HIANA_CASE( overlapping_pieces )
{
  ByteStream bs( 100 );
  Reassembler reas;
  reas.insert( 3, "lo wor", false, mk( bs ) );
  CHECK_EQ( reas.bytes_pending(), uint64_t( 6 ) );
  reas.insert( 0, "hello ", false, mk( bs ) );
  CHECK_EQ( bs.writer().bytes_pushed(), uint64_t( 9 ) );
  CHECK_EQ( bs.reader().peek(), string_view( "hello wor" ) );
  CHECK_EQ( reas.bytes_pending(), uint64_t( 0 ) ); // everything overlapped into the stream
  reas.insert( 9, "ld", false, mk( bs ) );
  CHECK_EQ( bs.writer().bytes_pushed(), uint64_t( 11 ) );
  CHECK_EQ( bs.reader().peek(), string_view( "hello world" ) );
  CHECK_EQ( reas.bytes_pending(), uint64_t( 0 ) );
}

HIANA_CASE( fully_contained_substring_discarded )
{
  ByteStream bs( 100 );
  Reassembler reas;
  reas.insert( 2, "cdef", false, mk( bs ) );
  reas.insert( 0, "abcdef", false, mk( bs ) );
  CHECK_EQ( bs.writer().bytes_pushed(), uint64_t( 6 ) );
  CHECK_EQ( reas.bytes_pending(), uint64_t( 0 ) );
}

HIANA_CASE( beyond_capacity_discarded )
{
  ByteStream bs( 4 );
  Reassembler reas;
  reas.insert( 0, "abcd", false, mk( bs ) );
  reas.insert( 4, "efgh", false, mk( bs ) );
  CHECK_EQ( reas.bytes_pending(), uint64_t( 0 ) );
  CHECK_EQ( bs.writer().bytes_pushed(), uint64_t( 4 ) );
  // Pop 2 bytes, freeing capacity — bytes inserted before were discarded for good.
  bs.reader().pop( 2 );
  reas.insert( 5, "f", false, mk( bs ) );
  CHECK_EQ( reas.bytes_pending(), uint64_t( 1 ) );
  reas.insert( 4, "e", false, mk( bs ) );
  CHECK_EQ( reas.bytes_pending(), uint64_t( 0 ) );
  CHECK_EQ( bs.writer().bytes_pushed(), uint64_t( 6 ) );
  CHECK_EQ( bs.reader().peek(), string_view( "cdef" ) );
}

HIANA_CASE( eof_in_order )
{
  ByteStream bs( 100 );
  Reassembler reas;
  reas.insert( 0, "hi", true, mk( bs ) );
  CHECK( bs.writer().is_closed() );
  CHECK_EQ( bs.writer().bytes_pushed(), uint64_t( 2 ) );
  string out;
  read( bs.reader(), 2, out );
  CHECK( bs.reader().is_finished() );
  CHECK_EQ( out, string( "hi" ) );
}

HIANA_CASE( eof_out_of_order )
{
  ByteStream bs( 100 );
  Reassembler reas;
  reas.insert( 2, "", true, mk( bs ) );
  CHECK( not bs.writer().is_closed() );
  reas.insert( 0, "hi", false, mk( bs ) );
  CHECK_EQ( bs.writer().bytes_pushed(), uint64_t( 2 ) );
  CHECK( bs.writer().is_closed() );
}

HIANA_CASE( eof_segment_out_of_order )
{
  ByteStream bs( 100 );
  Reassembler reas;
  reas.insert( 3, "d", true, mk( bs ) );
  CHECK( not bs.writer().is_closed() );
  reas.insert( 0, "abc", false, mk( bs ) );
  CHECK( bs.writer().is_closed() );
  CHECK_EQ( bs.reader().peek(), string_view( "abcd" ) );
}

HIANA_CASE( eof_beyond_capacity_not_finished )
{
  ByteStream bs( 2 );
  Reassembler reas;
  reas.insert( 0, "ab", false, mk( bs ) );
  reas.insert( 2, "cd", true, mk( bs ) ); // beyond capacity: discarded, EOF not reached
  CHECK( not bs.writer().is_closed() );
  bs.reader().pop( 2 );
  reas.insert( 2, "cd", true, mk( bs ) );
  CHECK( bs.writer().is_closed() );
}

HIANA_CASE( many_pieces_shuffled )
{
  ByteStream bs( 1000 );
  Reassembler reas;
  string expected( 400, 0 );
  for ( int i = 0; i < 400; i++ ) {
    expected[i] = 'a' + ( i % 26 );
  }
  // pieces of 4 bytes, inserted in a shuffled order
  vector<int> order( 100 );
  iota( order.begin(), order.end(), 0 );
  // deterministic shuffle
  uint64_t seed = 12345;
  for ( int i = 99; i > 0; i-- ) {
    seed = seed * 6364136223846793005ULL + 1442695040888963407ULL;
    int j = static_cast<int>( seed % static_cast<uint64_t>( i + 1 ) );
    swap( order[i], order[j] );
  }
  for ( int idx : order ) {
    reas.insert( idx * 4, expected.substr( idx * 4, 4 ), idx == 99, mk( bs ) );
  }
  CHECK_EQ( bs.writer().bytes_pushed(), uint64_t( 400 ) );
  CHECK_EQ( reas.bytes_pending(), uint64_t( 0 ) );
  CHECK( bs.writer().is_closed() );
  string got;
  read( bs.reader(), 400, got );
  CHECK_EQ( got, expected );
}

HIANA_CASE( duplicate_and_overlap_chaos )
{
  ByteStream bs( 64 );
  Reassembler reas;
  reas.insert( 0, "aaaa", false, mk( bs ) );
  reas.insert( 2, "bbbb", false, mk( bs ) ); // tail "bb" falls inside the window and is written
  CHECK_EQ( bs.writer().bytes_pushed(), uint64_t( 6 ) );
  CHECK_EQ( reas.bytes_pending(), uint64_t( 0 ) );
  reas.insert( 4, "cc", false, mk( bs ) ); // fully stale duplicate, no effect
  CHECK_EQ( bs.writer().bytes_pushed(), uint64_t( 6 ) );
  reas.insert( 6, "cc", false, mk( bs ) );
  CHECK_EQ( bs.writer().bytes_pushed(), uint64_t( 8 ) );
  CHECK_EQ( bs.reader().peek(), string_view( "aaaabbcc" ) );
}

static const hiana::Case CASES[] = {
  { "empty_insert_is_noop", case_empty_insert_is_noop },
  { "in_order_writes_through", case_in_order_writes_through },
  { "out_of_order_is_buffered_then_released", case_out_of_order_is_buffered_then_released },
  { "overlapping_pieces", case_overlapping_pieces },
  { "fully_contained_substring_discarded", case_fully_contained_substring_discarded },
  { "beyond_capacity_discarded", case_beyond_capacity_discarded },
  { "eof_in_order", case_eof_in_order },
  { "eof_out_of_order", case_eof_out_of_order },
  { "eof_segment_out_of_order", case_eof_segment_out_of_order },
  { "eof_beyond_capacity_not_finished", case_eof_beyond_capacity_not_finished },
  { "many_pieces_shuffled", case_many_pieces_shuffled },
  { "duplicate_and_overlap_chaos", case_duplicate_and_overlap_chaos },
};

int main()
{
  hiana::run_all( CASES, sizeof( CASES ) / sizeof( CASES[0] ) );
  return 0;
}
