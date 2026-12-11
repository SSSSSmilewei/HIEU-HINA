#include "wrapping_integers.hh"
#include "tests.hh"

#include <cstdint>

using namespace std;

static constexpr uint64_t POW32 = 1ULL << 32;
static constexpr uint64_t POW31 = 1ULL << 31;

HIANA_CASE( zero_point_zero_basic )
{
  Wrap32 zp( 0 );
  CHECK( Wrap32( 0 ) == Wrap32::wrap( 0, zp ) );
  CHECK( Wrap32( 1234 ) == Wrap32::wrap( 1234, zp ) );
  CHECK( Wrap32( 0xFFFFFFFF ) == Wrap32::wrap( POW32 - 1, zp ) );
  CHECK( Wrap32( 0 ) == Wrap32::wrap( POW32, zp ) );
  CHECK( Wrap32( 5 ) == Wrap32::wrap( POW32 + 5, zp ) );
}

HIANA_CASE( nonzero_zero_point )
{
  Wrap32 zp( 123456 );
  CHECK( Wrap32( 123456 ) == Wrap32::wrap( 0, zp ) );
  CHECK( Wrap32( 123463 ) == Wrap32::wrap( 7, zp ) );
  CHECK( Wrap32( 0 ) == Wrap32::wrap( POW32 - 123456, zp ) );
  CHECK( Wrap32( 123456 ) == Wrap32::wrap( POW32, zp ) );
}

HIANA_CASE( unwrap_identity_near_checkpoint )
{
  Wrap32 zp( 4000 );
  static const uint64_t ns[] = { 0, 1, 100, 4000, POW32 - 4000, POW32, POW32 + 12345, 2 * POW32 };
  for ( uint64_t n : ns ) {
    CHECK_EQ( Wrap32::wrap( n, zp ).unwrap( zp, n ), n );
  }
}

HIANA_CASE( unwrap_picks_nearest )
{
  Wrap32 zp( 0 );
  // The raw value 0 maps to absolute 0, 2^32, 2^64 ... — checkpoint UINT32_MAX is 1 away from 2^32.
  CHECK_EQ( Wrap32( 0 ).unwrap( zp, 0xFFFFFFFF ), POW32 );
  // And checkpoint 2^32+1 is 1 away from 2^32 (not from 0).
  CHECK_EQ( Wrap32( 0 ).unwrap( zp, POW32 + 1 ), POW32 );
  CHECK_EQ( Wrap32( 0 ).unwrap( zp, POW32 - 1 ), POW32 );
  CHECK_EQ( Wrap32( 0 ).unwrap( zp, 3 ), 0 );
  // Ties go to the smaller absolute number (distance exactly 2^31).
  CHECK_EQ( Wrap32( 0 ).unwrap( zp, POW31 ), 0 );
  CHECK_EQ( Wrap32( 0 ).unwrap( zp, POW31 + 1 ), POW32 );
}

HIANA_CASE( unwrap_large_checkpoint )
{
  Wrap32 zp( 1 << 31 | 1 );
  // absolute seqnos around 2^62
  const uint64_t base = 1ULL << 62;
  static const uint64_t offs[] = { 0, 1, 100, 123456789, POW31 - 1, POW31 + 5 };
  for ( uint64_t off : offs ) {
    const uint64_t n = base + off;
    CHECK_EQ( Wrap32::wrap( n, zp ).unwrap( zp, n ), n );
    CHECK_EQ( Wrap32::wrap( n, zp ).unwrap( zp, n + ( POW31 - 1 ) ), n );
    CHECK_EQ( Wrap32::wrap( n, zp ).unwrap( zp, n - ( POW31 - 1 ) ), n );
  }
}

HIANA_CASE( roundtrip_everywhere )
{
  // For every (seqno, isn) pair, unwrap of a nearby checkpoint reconstructs exactly.
  Wrap32 zp( 0xDEADBEEF );
  const uint64_t n = 0x123456789ABCDEF0ULL & ( ( 1ULL << 63 ) - 1 );
  Wrap32 w = Wrap32::wrap( n, zp );
  static const uint64_t ds[] = { 0, 1, 42, 1000, 123456789, POW31 - 2 };
  for ( uint64_t d : ds ) {
    CHECK_EQ( w.unwrap( zp, n + d ), n );
    CHECK_EQ( w.unwrap( zp, n - d ), n );
  }
}

HIANA_CASE( off_by_one_boundaries )
{
  Wrap32 zp( 0 );
  CHECK_EQ( Wrap32( 0xFFFFFFFF ).unwrap( zp, 0 ), 0xFFFFFFFF );
  CHECK_EQ( Wrap32( 0xFFFFFFFF ).unwrap( zp, POW32 ), 0xFFFFFFFF ); // distance 1
  CHECK_EQ( Wrap32( 1 ).unwrap( zp, 0 ), 1 );
  CHECK_EQ( Wrap32( 1 ).unwrap( zp, 2 * POW32 ), 2 * POW32 + 1 );
  // zero_point exactly at raw: everything relative
  Wrap32 zp2( 27 );
  CHECK_EQ( Wrap32( 27 ).unwrap( zp2, 0 ), 0 );
  CHECK_EQ( Wrap32( 27 ).unwrap( zp2, 27 ), 0 );
  CHECK_EQ( Wrap32( 26 ).unwrap( zp2, 27 ), 0xFFFFFFFFULL ); // one below zero_point: nearest legal abs seqno is 2^32-1
}

static const hiana::Case CASES[] = {
  { "zero_point_zero_basic", case_zero_point_zero_basic },
  { "nonzero_zero_point", case_nonzero_zero_point },
  { "unwrap_identity_near_checkpoint", case_unwrap_identity_near_checkpoint },
  { "unwrap_picks_nearest", case_unwrap_picks_nearest },
  { "unwrap_large_checkpoint", case_unwrap_large_checkpoint },
  { "roundtrip_everywhere", case_roundtrip_everywhere },
  { "off_by_one_boundaries", case_off_by_one_boundaries },
};

int main()
{
  hiana::run_all( CASES, sizeof( CASES ) / sizeof( CASES[0] ) );
  return 0;
}
