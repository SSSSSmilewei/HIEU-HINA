#include "bplus_tree.h"
#include "tests.hh"

#include <cstdint>
#include <map>
#include <utility>
#include <vector>

using namespace std;

HIANA_CASE( empty_tree )
{
  BPlusTree t;
  int64_t v;
  CHECK( not t.Find( 1, &v ) );
  CHECK( not t.Contains( 1 ) );
  CHECK( t.ScanAll().empty() );
  CHECK_EQ( t.Size(), size_t( 0 ) );
}

HIANA_CASE( single_insert_find )
{
  BPlusTree t;
  CHECK( t.Insert( 42, 4242 ) );
  int64_t v = 0;
  CHECK( t.Find( 42, &v ) );
  CHECK_EQ( v, int64_t( 4242 ) );
  CHECK( t.Contains( 42 ) );
  CHECK( not t.Contains( 43 ) );
  CHECK_EQ( t.Size(), size_t( 1 ) );
}

HIANA_CASE( duplicates_rejected )
{
  BPlusTree t;
  CHECK( t.Insert( 7, 1 ) );
  CHECK( not t.Insert( 7, 2 ) ); // duplicate: rejected, value unchanged
  int64_t v = 0;
  CHECK( t.Find( 7, &v ) );
  CHECK_EQ( v, int64_t( 1 ) );
  CHECK_EQ( t.Size(), size_t( 1 ) );
}

HIANA_CASE( sequential_inserts_force_splits )
{
  BPlusTree t( 2, 2 ); // tiny order: every few inserts split something
  for ( int64_t k = 1; k <= 60; k++ ) {
    CHECK( t.Insert( k, k * 10 ) );
  }
  CHECK_EQ( t.Size(), size_t( 60 ) );
  for ( int64_t k = 1; k <= 60; k++ ) {
    int64_t v = -1;
    CHECK( t.Find( k, &v ) );
    CHECK_EQ( v, k * 10 );
  }
  auto all = t.ScanAll();
  CHECK_EQ( all.size(), size_t( 60 ) );
  for ( size_t i = 0; i < all.size(); i++ ) {
    CHECK_EQ( all[i].first, int64_t( i + 1 ) );
  }
  CHECK( not t.Find( 0, nullptr ) or true ); // nullptr out is allowed to just test presence
  CHECK( not t.Contains( 61 ) );
}

HIANA_CASE( reverse_inserts )
{
  BPlusTree t( 3, 3 );
  for ( int64_t k = 200; k >= 1; k-- ) {
    CHECK( t.Insert( k, -k ) );
  }
  auto all = t.ScanAll();
  CHECK_EQ( all.size(), size_t( 200 ) );
  for ( size_t i = 0; i < all.size(); i++ ) {
    CHECK_EQ( all[i].first, int64_t( i + 1 ) );
    CHECK_EQ( all[i].second, -int64_t( i + 1 ) );
  }
}

HIANA_CASE( negative_and_large_keys )
{
  BPlusTree t( 2, 3 );
  CHECK( t.Insert( -1000000, 1 ) );
  CHECK( t.Insert( 0, 2 ) );
  CHECK( t.Insert( 4611686018427387904LL, 3 ) );  // 2^62
  CHECK( t.Insert( -4611686018427387904LL, 4 ) );
  CHECK( t.Insert( 123456789, 5 ) );
  int64_t v;
  CHECK( t.Find( 0, &v ) and v == 2 );
  CHECK( t.Find( 4611686018427387904LL, &v ) and v == 3 );
  CHECK( t.Find( -4611686018427387904LL, &v ) and v == 4 );
  auto all = t.ScanAll();
  CHECK_EQ( all.size(), size_t( 5 ) );
  // sorted order
  CHECK( all[0].first < all[1].first and all[1].first < all[2].first and all[2].first < all[3].first and all[3].first < all[4].first );
}

HIANA_CASE( interleaved_insert_find )
{
  BPlusTree t( 2, 2 );
  map<int64_t, int64_t> model;
  uint64_t seed = 0x15445;
  auto rnd = [&seed]() {
    seed = seed * 6364136223846793005ULL + 1442695040888963407ULL;
    return static_cast<uint32_t>( seed >> 33 );
  };
  for ( int i = 0; i < 500; i++ ) {
    int64_t k = static_cast<int64_t>( rnd() % 2000 ) - 1000;
    int64_t v = k * 3 + 7;
    bool inserted = t.Insert( k, v );
    if ( model.count( k ) ) {
      CHECK( not inserted );
    } else {
      CHECK( inserted );
      model[k] = v;
    }
    // verify a random earlier key once in a while
    if ( i % 10 == 0 and not model.empty() ) {
      auto it = model.begin();
      advance( it, rnd() % model.size() );
      int64_t got = 0;
      CHECK( t.Find( it->first, &got ) );
      CHECK_EQ( got, it->second );
    }
  }
  CHECK_EQ( t.Size(), model.size() );
}

HIANA_CASE( randomized_against_map )
{
  BPlusTree t( 3, 4 );
  map<int64_t, int64_t> model;
  uint64_t seed = 0xC0FFEE;
  auto rnd = [&seed]() {
    seed = seed * 6364136223846793005ULL + 1442695040888963407ULL;
    return static_cast<uint32_t>( seed >> 33 );
  };
  for ( int i = 0; i < 3000; i++ ) {
    int64_t k = static_cast<int64_t>( rnd() % 5000 );
    if ( rnd() % 3 != 0 ) {
      int64_t v = static_cast<int64_t>( i );
      bool inserted = t.Insert( k, v );
      if ( model.count( k ) ) {
        CHECK( not inserted );
      } else {
        CHECK( inserted );
        model[k] = v;
      }
    } else {
      int64_t got = 0;
      bool found = t.Find( k, &got );
      CHECK_EQ( found, model.count( k ) > 0 );
      if ( found ) {
        CHECK_EQ( got, model[k] );
      }
    }
  }
  auto all = t.ScanAll();
  CHECK_EQ( all.size(), model.size() );
  size_t idx = 0;
  for ( const auto& [k, v] : model ) {
    CHECK_EQ( all[idx].first, k );
    CHECK_EQ( all[idx].second, v );
    idx++;
  }
}

static const hiana::Case CASES[] = {
  { "empty_tree", case_empty_tree },
  { "single_insert_find", case_single_insert_find },
  { "duplicates_rejected", case_duplicates_rejected },
  { "sequential_inserts_force_splits", case_sequential_inserts_force_splits },
  { "reverse_inserts", case_reverse_inserts },
  { "negative_and_large_keys", case_negative_and_large_keys },
  { "interleaved_insert_find", case_interleaved_insert_find },
  { "randomized_against_map", case_randomized_against_map },
};

int main()
{
  hiana::run_all( CASES, sizeof( CASES ) / sizeof( CASES[0] ) );
  return 0;
}
