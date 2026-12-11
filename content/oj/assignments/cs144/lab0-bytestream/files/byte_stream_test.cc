#include "byte_stream.hh"
#include "tests.hh"

#include <string>

using namespace std;

HIANA_CASE( initial_state )
{
  ByteStream bs( 10 );
  Writer& w = bs.writer();
  Reader& r = bs.reader();
  CHECK_EQ( w.available_capacity(), uint64_t( 10 ) );
  CHECK_EQ( w.bytes_pushed(), uint64_t( 0 ) );
  CHECK_EQ( r.bytes_buffered(), uint64_t( 0 ) );
  CHECK_EQ( r.bytes_popped(), uint64_t( 0 ) );
  CHECK( not w.is_closed() );
  CHECK( not r.is_finished() );
  CHECK( not r.has_error() );
  CHECK_EQ( r.peek().size(), uint64_t( 0 ) );
}

HIANA_CASE( push_within_capacity )
{
  ByteStream bs( 10 );
  Writer& w = bs.writer();
  Reader& r = bs.reader();
  w.push( "hello" );
  CHECK_EQ( w.bytes_pushed(), uint64_t( 5 ) );
  CHECK_EQ( w.available_capacity(), uint64_t( 5 ) );
  CHECK_EQ( r.bytes_buffered(), uint64_t( 5 ) );
  CHECK_EQ( r.peek(), string_view( "hello" ) );
  w.push( "world" );
  CHECK_EQ( w.bytes_pushed(), uint64_t( 10 ) );
  CHECK_EQ( w.available_capacity(), uint64_t( 0 ) );
  CHECK_EQ( r.peek(), string_view( "helloworld" ) );
  CHECK( not r.is_finished() );
}

HIANA_CASE( push_over_capacity_trims )
{
  ByteStream bs( 5 );
  Writer& w = bs.writer();
  Reader& r = bs.reader();
  w.push( "hello world!" ); // 13 bytes into capacity 5
  CHECK_EQ( w.bytes_pushed(), uint64_t( 5 ) );
  CHECK_EQ( w.available_capacity(), uint64_t( 0 ) );
  CHECK_EQ( r.bytes_buffered(), uint64_t( 5 ) );
  CHECK_EQ( r.peek(), string_view( "hello" ) );
  CHECK( not r.has_error() );
}

HIANA_CASE( push_empty_is_noop )
{
  ByteStream bs( 5 );
  Writer& w = bs.writer();
  Reader& r = bs.reader();
  w.push( "" );
  CHECK_EQ( w.bytes_pushed(), uint64_t( 0 ) );
  CHECK_EQ( w.available_capacity(), uint64_t( 5 ) );
  CHECK_EQ( r.bytes_buffered(), uint64_t( 0 ) );
}

HIANA_CASE( pop_and_peek )
{
  ByteStream bs( 100 );
  Writer& w = bs.writer();
  Reader& r = bs.reader();
  w.push( "abcdefg" );
  r.pop( 3 );
  CHECK_EQ( r.peek(), string_view( "defg" ) );
  CHECK_EQ( r.bytes_popped(), uint64_t( 3 ) );
  CHECK_EQ( r.bytes_buffered(), uint64_t( 4 ) );
  CHECK_EQ( w.available_capacity(), uint64_t( 96 ) );
  w.push( "h" );
  CHECK_EQ( r.peek(), string_view( "defgh" ) );
}

HIANA_CASE( pop_more_than_buffered )
{
  ByteStream bs( 100 );
  Writer& w = bs.writer();
  Reader& r = bs.reader();
  w.push( "abc" );
  r.pop( 1000 );
  CHECK_EQ( r.bytes_popped(), uint64_t( 3 ) );
  CHECK_EQ( r.bytes_buffered(), uint64_t( 0 ) );
  CHECK_EQ( r.peek().size(), uint64_t( 0 ) );
  CHECK_EQ( w.available_capacity(), uint64_t( 100 ) );
}

HIANA_CASE( close_and_finish )
{
  ByteStream bs( 100 );
  Writer& w = bs.writer();
  Reader& r = bs.reader();
  w.push( "abc" );
  w.close();
  CHECK( w.is_closed() );
  CHECK( not r.is_finished() ); // still buffered
  r.pop( 3 );
  CHECK( r.is_finished() );
  CHECK( not w.is_closed() == false );
}

HIANA_CASE( push_after_close_ignored )
{
  ByteStream bs( 100 );
  Writer& w = bs.writer();
  Reader& r = bs.reader();
  w.push( "abc" );
  w.close();
  w.push( "def" );
  CHECK_EQ( w.bytes_pushed(), uint64_t( 3 ) );
  CHECK_EQ( r.bytes_buffered(), uint64_t( 3 ) );
  CHECK_EQ( r.peek(), string_view( "abc" ) );
}

HIANA_CASE( error_state )
{
  ByteStream bs( 100 );
  Writer& w = bs.writer();
  Reader& r = bs.reader();
  w.set_error();
  CHECK( r.has_error() );
  CHECK( not r.is_finished() );
}

HIANA_CASE( capacity_one_long_stream )
{
  ByteStream bs( 1 );
  Writer& w = bs.writer();
  Reader& r = bs.reader();
  string expected;
  for ( int i = 0; i < 1000; i++ ) {
    string ch = "a";
    ch[0] = static_cast<char>( 'a' + ( i % 26 ) );
    w.push( ch );
    CHECK_EQ( r.peek(), string_view( ch ) );
    expected += ch;
    r.pop( 1 );
  }
  CHECK_EQ( w.bytes_pushed(), uint64_t( 1000 ) );
  CHECK_EQ( r.bytes_popped(), uint64_t( 1000 ) );
  CHECK_EQ( w.available_capacity(), uint64_t( 1 ) );
}

HIANA_CASE( closed_empty_stream_is_finished )
{
  ByteStream bs( 10 );
  Writer& w = bs.writer();
  Reader& r = bs.reader();
  w.close();
  CHECK( w.is_closed() );
  CHECK( r.is_finished() );
}

HIANA_CASE( interleaved_push_pop )
{
  ByteStream bs( 3 );
  Writer& w = bs.writer();
  Reader& r = bs.reader();
  w.push( "xy" );
  r.pop( 1 );
  w.push( "zw" );
  CHECK_EQ( r.peek(), string_view( "yzw" ) );
  CHECK_EQ( r.bytes_popped(), uint64_t( 1 ) );
  CHECK_EQ( w.bytes_pushed(), uint64_t( 4 ) );
  r.pop( 3 );
  CHECK_EQ( r.bytes_popped(), uint64_t( 4 ) );
  CHECK_EQ( w.available_capacity(), uint64_t( 3 ) );
}

HIANA_CASE( read_helper )
{
  ByteStream bs( 100 );
  Writer& w = bs.writer();
  Reader& r = bs.reader();
  w.push( "hello world" );
  w.close();
  string out;
  read( r, 5, out );
  CHECK_EQ( out, string( "hello" ) );
  read( r, 100, out );
  CHECK_EQ( out, string( " world" ) );
  CHECK( r.is_finished() );
  read( r, 10, out );
  CHECK_EQ( out, string() );
}

HIANA_CASE( counters_stay_consistent )
{
  ByteStream bs( 7 );
  Writer& w = bs.writer();
  Reader& r = bs.reader();
  w.push( "0123456789" ); // trimmed to 7
  CHECK_EQ( w.bytes_pushed(), uint64_t( 7 ) );
  r.pop( 2 );
  w.push( "89abcdef" ); // only 2 more fit
  CHECK_EQ( w.bytes_pushed(), uint64_t( 9 ) );
  CHECK_EQ( r.bytes_buffered(), uint64_t( 7 ) );
  CHECK_EQ( w.available_capacity(), uint64_t( 0 ) );
  string all( r.peek() );
  r.pop( 7 );
  CHECK_EQ( all, string( "2345689" ) );
}

static const hiana::Case CASES[] = {
  { "initial_state", case_initial_state },       { "push_within_capacity", case_push_within_capacity },
  { "push_over_capacity_trims", case_push_over_capacity_trims },                    { "push_empty_is_noop", case_push_empty_is_noop },
  { "pop_and_peek", case_pop_and_peek },         { "pop_more_than_buffered", case_pop_more_than_buffered },
  { "close_and_finish", case_close_and_finish },  { "push_after_close_ignored", case_push_after_close_ignored },
  { "error_state", case_error_state },            { "capacity_one_long_stream", case_capacity_one_long_stream },
  { "closed_empty_stream_is_finished", case_closed_empty_stream_is_finished },    { "interleaved_push_pop", case_interleaved_push_pop },
  { "read_helper", case_read_helper },            { "counters_stay_consistent", case_counters_stay_consistent },
};

int main()
{
  hiana::run_all( CASES, sizeof( CASES ) / sizeof( CASES[0] ) );
  return 0;
}
