#include "router.hh"
#include "tests.hh"

#include <cstdint>
#include <optional>
#include <string>

using namespace std;

static constexpr uint32_t ip( uint8_t a, uint8_t b, uint8_t c, uint8_t d )
{
  return ( uint32_t( a ) << 24 ) | ( uint32_t( b ) << 16 ) | ( uint32_t( c ) << 8 ) | uint32_t( d );
}

HIANA_CASE( exact_match )
{
  RouteMap m;
  m.add_route( ip( 10, 0, 0, 0 ), 8, ip( 10, 0, 0, 2 ), 0 );
  auto r = m.longest_prefix_match( ip( 10, 1, 2, 3 ) );
  CHECK( r.has_value() );
  CHECK_EQ( r->prefix_length, uint8_t( 8 ) );
  CHECK_EQ( r->interface_num, size_t( 0 ) );
  CHECK( r->next_hop.has_value() );
  CHECK_EQ( *r->next_hop, ip( 10, 0, 0, 2 ) );
}

HIANA_CASE( no_match_without_default )
{
  RouteMap m;
  m.add_route( ip( 10, 0, 0, 0 ), 8, nullopt, 0 );
  CHECK( not m.longest_prefix_match( ip( 11, 0, 0, 1 ) ).has_value() );
}

HIANA_CASE( default_route_matches_everything )
{
  RouteMap m;
  m.add_route( 0, 0, ip( 171, 67, 76, 1 ), 1 ); // 0.0.0.0/0
  auto r = m.longest_prefix_match( ip( 200, 3, 4, 5 ) );
  CHECK( r.has_value() );
  CHECK_EQ( r->prefix_length, uint8_t( 0 ) );
  CHECK_EQ( r->interface_num, size_t( 1 ) );
}

HIANA_CASE( longest_prefix_wins )
{
  RouteMap m;
  m.add_route( ip( 143, 195, 0, 0 ), 16, ip( 143, 195, 0, 1 ), 2 );
  m.add_route( ip( 143, 195, 128, 0 ), 18, ip( 143, 195, 0, 1 ), 2 );
  m.add_route( ip( 143, 195, 192, 0 ), 19, ip( 143, 195, 0, 1 ), 2 );
  m.add_route( 0, 0, ip( 171, 67, 76, 1 ), 1 );
  // 143.195.200.7 matches /0, /16 and /19 — /19 wins
  auto r = m.longest_prefix_match( ip( 143, 195, 200, 7 ) );
  CHECK( r.has_value() );
  CHECK_EQ( r->prefix_length, uint8_t( 19 ) );
  // 143.195.100.7 matches /0 and /16 only
  auto r2 = m.longest_prefix_match( ip( 143, 195, 100, 7 ) );
  CHECK( r2.has_value() );
  CHECK_EQ( r2->prefix_length, uint8_t( 16 ) );
  // 8.8.8.8 falls back to the default route
  auto r3 = m.longest_prefix_match( ip( 8, 8, 8, 8 ) );
  CHECK( r3.has_value() );
  CHECK_EQ( r3->prefix_length, uint8_t( 0 ) );
}

HIANA_CASE( host_route_32 )
{
  RouteMap m;
  m.add_route( ip( 192, 168, 0, 42 ), 32, nullopt, 3 );
  m.add_route( ip( 192, 168, 0, 0 ), 24, nullopt, 4 );
  auto r = m.longest_prefix_match( ip( 192, 168, 0, 42 ) );
  CHECK( r.has_value() );
  CHECK_EQ( r->prefix_length, uint8_t( 32 ) );
  CHECK_EQ( r->interface_num, size_t( 3 ) );
  auto r2 = m.longest_prefix_match( ip( 192, 168, 0, 43 ) );
  CHECK( r2.has_value() );
  CHECK_EQ( r2->prefix_length, uint8_t( 24 ) );
}

HIANA_CASE( router_drops_unmatched )
{
  MiniRouter r;
  r.add_route( ip( 10, 0, 0, 0 ), 8, nullopt, 0 );
  CHECK( not r.route_one( Datagram { .src = ip( 1, 1, 1, 1 ), .dst = ip( 11, 2, 3, 4 ), .ttl = 64 } ).has_value() );
}

HIANA_CASE( router_ttl_rules )
{
  MiniRouter r;
  r.add_route( ip( 10, 0, 0, 0 ), 8, ip( 10, 0, 0, 2 ), 0 );
  // TTL zero on arrival: dropped
  CHECK( not r.route_one( Datagram { .dst = ip( 10, 9, 9, 9 ), .ttl = 0 } ).has_value() );
  // TTL one on arrival: decrement would hit zero: dropped
  CHECK( not r.route_one( Datagram { .dst = ip( 10, 9, 9, 9 ), .ttl = 1 } ).has_value() );
  // TTL two: forwarded with TTL 1
  auto a = r.route_one( Datagram { .dst = ip( 10, 9, 9, 9 ), .ttl = 2 } );
  CHECK( a.has_value() );
  CHECK_EQ( a->new_ttl, uint8_t( 1 ) );
}

HIANA_CASE( router_direct_route_uses_dst )
{
  MiniRouter r;
  r.add_route( ip( 192, 168, 0, 0 ), 24, nullopt, 2 ); // directly attached
  auto a = r.route_one( Datagram { .dst = ip( 192, 168, 0, 77 ), .ttl = 64 } );
  CHECK( a.has_value() );
  CHECK_EQ( a->interface_num, size_t( 2 ) );
  CHECK( a->next_hop.has_value() );
  CHECK_EQ( *a->next_hop, ip( 192, 168, 0, 77 ) ); // next hop = destination
  CHECK_EQ( a->new_ttl, uint8_t( 63 ) );
}

HIANA_CASE( router_indirect_route_uses_next_hop )
{
  MiniRouter r;
  r.add_route( ip( 172, 16, 0, 0 ), 16, ip( 172, 16, 0, 9 ), 1 );
  auto a = r.route_one( Datagram { .dst = ip( 172, 16, 5, 5 ), .ttl = 9 } );
  CHECK( a.has_value() );
  CHECK_EQ( a->interface_num, size_t( 1 ) );
  CHECK_EQ( *a->next_hop, ip( 172, 16, 0, 9 ) );
  CHECK_EQ( a->new_ttl, uint8_t( 8 ) );
}

HIANA_CASE( official_test_network )
{
  // The routing table of the router in the official Checkpoint 6 test network.
  MiniRouter r;
  r.add_route( 0, 0, ip( 171, 67, 76, 1 ), 0 );            // "default" iface
  r.add_route( ip( 10, 0, 0, 0 ), 8, nullopt, 1 );          // "eth0" direct
  r.add_route( ip( 172, 16, 0, 0 ), 16, nullopt, 2 );       // "eth1" direct
  r.add_route( ip( 192, 168, 0, 0 ), 24, nullopt, 3 );      // "eth2" direct
  r.add_route( ip( 198, 178, 229, 0 ), 24, nullopt, 4 );     // "uun3" direct
  r.add_route( ip( 143, 195, 128, 0 ), 18, ip( 143, 195, 0, 1 ), 5 ); // "hs4" via hs_router
  r.add_route( ip( 143, 195, 192, 0 ), 19, ip( 143, 195, 0, 1 ), 5 ); // "hs4" via hs_router
  r.add_route( ip( 128, 30, 0, 0 ), 16, ip( 128, 30, 0, 1 ), 6 );     // "mit5" via next router

  auto a = r.route_one( Datagram { .dst = ip( 10, 0, 0, 2 ), .ttl = 64 } );
  CHECK( a.has_value() );
  CHECK_EQ( a->interface_num, size_t( 1 ) );
  CHECK_EQ( *a->next_hop, ip( 10, 0, 0, 2 ) );

  auto b = r.route_one( Datagram { .dst = ip( 143, 195, 150, 1 ), .ttl = 5 } );
  CHECK( b.has_value() );
  CHECK_EQ( b->interface_num, size_t( 5 ) );
  CHECK_EQ( *b->next_hop, ip( 143, 195, 0, 1 ) );

  auto c = r.route_one( Datagram { .dst = ip( 143, 195, 220, 8 ), .ttl = 5 } );
  CHECK( c.has_value() );
  CHECK_EQ( c->interface_num, size_t( 5 ) );

  auto e = r.route_one( Datagram { .dst = ip( 6, 6, 6, 6 ), .ttl = 10 } );
  CHECK( e.has_value() );
  CHECK_EQ( e->interface_num, size_t( 0 ) );
  CHECK_EQ( *e->next_hop, ip( 171, 67, 76, 1 ) );

  auto f = r.route_one( Datagram { .dst = ip( 198, 178, 229, 42 ), .ttl = 1 } );
  CHECK( not f.has_value() );
}

HIANA_CASE( randomized_against_bruteforce )
{
  // Deterministic pseudo-random table; the reference answer is a linear scan.
  uint64_t seed = 0xC0FFEE;
  auto next_rand = [&seed]() {
    seed = seed * 6364136223846793005ULL + 1442695040888963407ULL;
    return static_cast<uint32_t>( seed >> 33 );
  };
  struct Entry {
    uint32_t prefix;
    uint8_t len;
    uint32_t next_hop;
    bool direct;
    size_t iface;
  };
  Entry table[400];
  RouteMap m;
  for ( int i = 0; i < 400; i++ ) {
    uint32_t prefix = next_rand();
    uint8_t len = static_cast<uint8_t>( next_rand() % 33 );
    bool direct = ( next_rand() & 1 ) == 0;
    uint32_t nh = direct ? 0 : next_rand();
    size_t iface = next_rand() % 7;
    m.add_route( prefix, len, direct ? std::optional<uint32_t> {} : nh, iface );
    table[i] = { prefix, len, nh, direct, iface };
  }
  auto mask = []( uint8_t len ) -> uint32_t {
    return len == 0 ? 0 : ( len >= 32 ? 0xFFFFFFFFu : ( ( 1u << len ) - 1 ) << ( 32 - len ) );
  };
  for ( int q = 0; q < 2000; q++ ) {
    uint32_t dst = next_rand();
    // brute-force best
    int best = -1;
    for ( int i = 0; i < 400; i++ ) {
      if ( ( dst & mask( table[i].len ) ) == ( table[i].prefix & mask( table[i].len ) ) ) {
        if ( best == -1 || table[i].len >= table[best].len ) { // >= : later duplicate keys overwrite (map semantics)
          best = i;
        }
      }
    }
    auto got = m.longest_prefix_match( dst );
    if ( best == -1 ) {
      CHECK( not got.has_value() );
    } else {
      REQUIRE_ROUTE( got, table[best] );
    }
  }
}

static const hiana::Case CASES[] = {
  { "exact_match", case_exact_match },
  { "no_match_without_default", case_no_match_without_default },
  { "default_route_matches_everything", case_default_route_matches_everything },
  { "longest_prefix_wins", case_longest_prefix_wins },
  { "host_route_32", case_host_route_32 },
  { "router_drops_unmatched", case_router_drops_unmatched },
  { "router_ttl_rules", case_router_ttl_rules },
  { "router_direct_route_uses_dst", case_router_direct_route_uses_dst },
  { "router_indirect_route_uses_next_hop", case_router_indirect_route_uses_next_hop },
  { "official_test_network", case_official_test_network },
  { "randomized_against_bruteforce", case_randomized_against_bruteforce },
};

int main()
{
  hiana::run_all( CASES, sizeof( CASES ) / sizeof( CASES[0] ) );
  return 0;
}
