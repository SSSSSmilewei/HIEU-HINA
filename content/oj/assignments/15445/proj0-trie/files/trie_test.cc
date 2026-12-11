#include "trie.h"
#include "tests.hh"

#include <cstdint>
#include <string>
#include <string_view>

using namespace std;

HIANA_CASE( empty_trie_gets_null )
{
  Trie<int> t;
  CHECK( t.Get( "" ) == nullptr );
  CHECK( t.Get( "abc" ) == nullptr );
  CHECK( t.IsEmpty() );
}

HIANA_CASE( put_then_get )
{
  Trie<int> t0;
  auto t1 = t0.Put( "abc", 7 );
  CHECK( t1.Get( "abc" ) != nullptr );
  CHECK_EQ( *t1.Get( "abc" ), 7 );
  CHECK( t1.Get( "ab" ) == nullptr );
  CHECK( t1.Get( "abcd" ) == nullptr );
}

HIANA_CASE( nested_prefixes )
{
  Trie<int> t;
  t = t.Put( "a", 1 ).Put( "ab", 2 ).Put( "abc", 3 );
  CHECK( t.Get( "a" ) != nullptr && *t.Get( "a" ) == 1 );
  CHECK( t.Get( "ab" ) != nullptr && *t.Get( "ab" ) == 2 );
  CHECK( t.Get( "abc" ) != nullptr && *t.Get( "abc" ) == 3 );
  CHECK( t.Get( "b" ) == nullptr );
}

HIANA_CASE( put_overwrites_value )
{
  Trie<int> t;
  t = t.Put( "key", 10 );
  CHECK_EQ( *t.Get( "key" ), 10 );
  t = t.Put( "key", 20 );
  CHECK( t.Get( "key" ) != nullptr );
  CHECK_EQ( *t.Get( "key" ), 20 );
}

HIANA_CASE( cow_old_tree_untouched )
{
  Trie<int> base;
  base = base.Put( "hello", 1 );
  auto next = base.Put( "world", 2 );
  // the old tree does not contain the new key
  CHECK( base.Get( "world" ) == nullptr );
  CHECK( base.Get( "hello" ) != nullptr );
  // the new tree contains both
  CHECK_EQ( *next.Get( "hello" ), 1 );
  CHECK_EQ( *next.Get( "world" ), 2 );
}

HIANA_CASE( cow_chain_versions )
{
  Trie<int> v0;
  auto v1 = v0.Put( "a", 1 );
  auto v2 = v1.Put( "b", 2 );
  auto v3 = v2.Put( "c", 3 );
  CHECK( v0.Get( "a" ) == nullptr and v0.Get( "b" ) == nullptr and v0.Get( "c" ) == nullptr );
  CHECK_EQ( *v1.Get( "a" ), 1 );
  CHECK( v1.Get( "b" ) == nullptr );
  CHECK_EQ( *v2.Get( "a" ), 1 );
  CHECK_EQ( *v2.Get( "b" ), 2 );
  CHECK( v2.Get( "c" ) == nullptr );
  CHECK_EQ( *v3.Get( "a" ), 1 );
  CHECK_EQ( *v3.Get( "b" ), 2 );
  CHECK_EQ( *v3.Get( "c" ), 3 );
}

HIANA_CASE( remove_leaf_key )
{
  Trie<int> t;
  t = t.Put( "abc", 1 ).Put( "abd", 2 );
  auto t2 = t.Remove( "abd" );
  CHECK( t2.Get( "abd" ) == nullptr );
  CHECK_EQ( *t2.Get( "abc" ), 1 );
  // old tree still has it (copy-on-write)
  CHECK_EQ( *t.Get( "abd" ), 2 );
}

HIANA_CASE( remove_keeps_descendants )
{
  Trie<int> t;
  t = t.Put( "a", 1 ).Put( "ab", 2 ).Put( "abc", 3 );
  auto t2 = t.Remove( "a" );
  CHECK( t2.Get( "a" ) == nullptr );
  CHECK_EQ( *t2.Get( "ab" ), 2 );
  CHECK_EQ( *t2.Get( "abc" ), 3 );
}

HIANA_CASE( remove_nonexistent_is_noop )
{
  Trie<int> t;
  t = t.Put( "x", 9 );
  auto t2 = t.Remove( "nope" );
  CHECK_EQ( *t2.Get( "x" ), 9 );
  auto t3 = t2.Remove( "" );
  CHECK_EQ( *t3.Get( "x" ), 9 );
}

HIANA_CASE( string_values )
{
  Trie<std::string> t;
  t = t.Put( "cn", "中国" ).Put( "us", "美国" );
  CHECK_EQ( *t.Get( "cn" ), string( "中国" ) );
  CHECK_EQ( *t.Get( "us" ), string( "美国" ) );
  auto t2 = t.Remove( "us" );
  CHECK( t2.Get( "us" ) == nullptr );
  CHECK_EQ( *t2.Get( "cn" ), string( "中国" ) );
}

HIANA_CASE( empty_key )
{
  Trie<int> t;
  t = t.Put( "", 42 );
  CHECK( t.Get( "" ) != nullptr );
  CHECK_EQ( *t.Get( "" ), 42 );
  auto t2 = t.Remove( "" );
  CHECK( t2.Get( "" ) == nullptr );
}

HIANA_CASE( randomized_put_remove_stress )
{
  // deterministic pseudo-random stress: 600 keys, remove half, verify everything
  uint64_t seed = 0x15445;
  auto next_rand = [&seed]() {
    seed = seed * 6364136223846793005ULL + 1442695040888963407ULL;
    return static_cast<uint32_t>( seed >> 33 );
  };
  Trie<int> t;
  string keys[600];
  for ( int i = 0; i < 600; i++ ) {
    // unique by construction: random letter + the loop index
    keys[i] = string( 1, static_cast<char>( 'a' + ( next_rand() % 26 ) ) ) + to_string( i );
  }
  for ( int i = 0; i < 600; i++ ) {
    t = t.Put( keys[i], i );
  }
  for ( int i = 0; i < 600; i += 2 ) {
    t = t.Remove( keys[i] );
  }
  for ( int i = 0; i < 600; i++ ) {
    const int* got = t.Get( keys[i] );
    if ( i % 2 == 0 ) {
      CHECK( got == nullptr );
    } else {
      CHECK( got != nullptr );
      if ( got ) {
        CHECK_EQ( *got, i );
      }
    }
  }
  // duplicates collapse: same key string put twice keeps the later version
  Trie<int> d;
  d = d.Put( "zz", 1 ).Put( "zz", 2 );
  CHECK_EQ( *d.Get( "zz" ), 2 );
}

static const hiana::Case CASES[] = {
  { "empty_trie_gets_null", case_empty_trie_gets_null },
  { "put_then_get", case_put_then_get },
  { "nested_prefixes", case_nested_prefixes },
  { "put_overwrites_value", case_put_overwrites_value },
  { "cow_old_tree_untouched", case_cow_old_tree_untouched },
  { "cow_chain_versions", case_cow_chain_versions },
  { "remove_leaf_key", case_remove_leaf_key },
  { "remove_keeps_descendants", case_remove_keeps_descendants },
  { "remove_nonexistent_is_noop", case_remove_nonexistent_is_noop },
  { "string_values", case_string_values },
  { "empty_key", case_empty_key },
  { "randomized_put_remove_stress", case_randomized_put_remove_stress },
};

int main()
{
  hiana::run_all( CASES, sizeof( CASES ) / sizeof( CASES[0] ) );
  return 0;
}
