#pragma once

#include <cstdio>
#include <cstdlib>
#include <sstream>
#include <string>

namespace hiana {

inline void fail( const char* file, int line, const std::string& msg )
{
  std::fprintf( stderr, "\n[FAILED] %s:%d\n  %s\n", file, line, msg.c_str() );
  std::exit( 1 );
}

template <typename T>
inline std::string repr( const T& v )
{
  std::ostringstream os;
  os << v;
  return os.str();
}

struct Case {
  const char* name;
  void ( *fn )();
};

inline void run_all( const Case* cases, int n )
{
  for ( int i = 0; i < n; i++ ) {
    cases[i].fn();
    std::printf( "test_%s ... passed\n", cases[i].name );
  }
  std::printf( "\nALL %d TESTS PASSED\n", n );
}

template <typename A, typename B>
inline void check_eq_impl( const char* file, int line, const char* expr, const A& a, const B& b )
{
  if ( !( a == b ) ) {
    std::ostringstream os;
    os << expr << "\n  left  = " << repr( a ) << "\n  right = " << repr( b );
    fail( file, line, os.str() );
  }
}

} // namespace hiana

#define CHECK( cond ) \
  do { if ( !( cond ) ) hiana::fail( __FILE__, __LINE__, #cond ); } while ( 0 )
#define CHECK_EQ( a, b ) hiana::check_eq_impl( __FILE__, __LINE__, #a " == " #b, ( a ), ( b ) )
#define HIANA_CASE( name ) static void case_##name(); static void case_##name()

#define REQUIRE_ROUTE( opt, e ) \
  do { \
    if ( !( opt ).has_value() ) { hiana::fail( __FILE__, __LINE__, "expected a matching route, got none" ); } \
    if ( ( opt )->route_prefix != ( e ).prefix || ( opt )->prefix_length != ( e ).len \
         || ( opt )->interface_num != ( e ).iface ) { hiana::fail( __FILE__, __LINE__, "route mismatch against brute force" ); } \
    if ( ( e ).direct != ( ( opt )->next_hop.has_value() == false ) ) { hiana::fail( __FILE__, __LINE__, "next-hop directness mismatch" ); } \
  } while ( 0 )
