#include "lru_k_replacer.h"
#include "tests.hh"

#include <cstdint>
#include <deque>
#include <optional>
#include <unordered_map>

using namespace std;

HIANA_CASE( empty_replacer_evicts_nothing )
{
  LRUKReplacer r( 10, 2 );
  CHECK( not r.Evict().has_value() );
  CHECK_EQ( r.Size(), size_t( 0 ) );
}

HIANA_CASE( k1_is_classic_lru )
{
  LRUKReplacer r( 10, 1 );
  r.RecordAccess( 1 );
  r.SetEvictable( 1, true );
  r.RecordAccess( 2 );
  r.SetEvictable( 2, true );
  r.RecordAccess( 3 );
  r.SetEvictable( 3, true );
  auto victim = r.Evict();
  CHECK( victim.has_value() );
  CHECK_EQ( *victim, frame_id_t( 1 ) );
}

HIANA_CASE( k1_recent_access_delays_eviction )
{
  LRUKReplacer r( 10, 1 );
  r.RecordAccess( 1 );
  r.RecordAccess( 2 );
  r.RecordAccess( 3 );
  r.RecordAccess( 1 ); // frame 1 touched again
  r.SetEvictable( 1, true );
  r.SetEvictable( 2, true );
  r.SetEvictable( 3, true );
  CHECK_EQ( *r.Evict(), frame_id_t( 2 ) );
  CHECK_EQ( *r.Evict(), frame_id_t( 3 ) );
  CHECK_EQ( *r.Evict(), frame_id_t( 1 ) );
  CHECK( not r.Evict().has_value() );
}

HIANA_CASE( k2_inf_beats_full_history )
{
  LRUKReplacer r( 10, 2 );
  r.RecordAccess( 1 );
  r.RecordAccess( 1 ); // frame 1 has 2 accesses (full history)
  r.RecordAccess( 2 ); // frame 2 has 1 access (+inf distance)
  r.SetEvictable( 1, true );
  r.SetEvictable( 2, true );
  CHECK_EQ( *r.Evict(), frame_id_t( 2 ) ); // +inf wins over frame 1's finite k-distance
}

HIANA_CASE( k2_full_histories_compared_by_kth_access )
{
  LRUKReplacer r( 10, 2 );
  r.RecordAccess( 1 );
  r.RecordAccess( 1 ); // t1,t2
  r.RecordAccess( 2 );
  r.RecordAccess( 2 );
  r.RecordAccess( 2 ); // t3,t4,t5
  r.SetEvictable( 1, true );
  r.SetEvictable( 2, true );
  // frame 1 kth access = t2, frame 2 kth access = t4 → frame 1's k-distance bigger
  CHECK_EQ( *r.Evict(), frame_id_t( 1 ) );
}

HIANA_CASE( inf_group_uses_classic_lru )
{
  LRUKReplacer r( 10, 3 );
  r.RecordAccess( 10 );
  r.RecordAccess( 20 );
  r.RecordAccess( 10 );
  r.RecordAccess( 30 ); // all three have <3 accesses
  r.SetEvictable( 10, true );
  r.SetEvictable( 20, true );
  r.SetEvictable( 30, true );
  CHECK_EQ( *r.Evict(), frame_id_t( 20 ) ); // earliest last access among +inf frames
  CHECK_EQ( *r.Evict(), frame_id_t( 10 ) );
  CHECK_EQ( *r.Evict(), frame_id_t( 30 ) );
}

HIANA_CASE( pinned_frames_not_evicted )
{
  LRUKReplacer r( 10, 2 );
  r.RecordAccess( 1 );
  r.RecordAccess( 2 );
  r.SetEvictable( 1, true );
  r.SetEvictable( 2, false ); // pinned
  CHECK_EQ( *r.Evict(), frame_id_t( 1 ) );
  CHECK( not r.Evict().has_value() );
  CHECK_EQ( r.Size(), size_t( 0 ) );
  // unpin and re-pin cycles
  r.SetEvictable( 2, true );
  CHECK_EQ( r.Size(), size_t( 1 ) );
  r.SetEvictable( 2, false );
  CHECK_EQ( r.Size(), size_t( 0 ) );
}

HIANA_CASE( evicted_frame_starts_fresh )
{
  LRUKReplacer r( 10, 2 );
  r.RecordAccess( 1 );
  r.RecordAccess( 1 );
  r.SetEvictable( 1, true );
  CHECK_EQ( *r.Evict(), frame_id_t( 1 ) );
  CHECK_EQ( r.Size(), size_t( 0 ) );
  // re-access: history must start over (no phantom timestamps)
  r.RecordAccess( 1 );
  r.RecordAccess( 2 );
  r.RecordAccess( 2 );
  r.SetEvictable( 1, true );
  r.SetEvictable( 2, true );
  CHECK_EQ( *r.Evict(), frame_id_t( 1 ) ); // still +inf with the earliest access
  CHECK_EQ( r.Size(), size_t( 1 ) );
}

HIANA_CASE( remove_excludes_frame )
{
  LRUKReplacer r( 10, 2 );
  r.RecordAccess( 1 );
  r.RecordAccess( 2 );
  r.SetEvictable( 1, true );
  r.SetEvictable( 2, true );
  r.Remove( 1 );
  CHECK_EQ( r.Size(), size_t( 1 ) );
  CHECK_EQ( *r.Evict(), frame_id_t( 2 ) );
  // removing an unknown frame is a silent no-op in this simplified version
  r.Remove( 999 );
  CHECK_EQ( r.Size(), size_t( 0 ) );
}

HIANA_CASE( record_access_extends_size_only_when_evictable )
{
  LRUKReplacer r( 10, 2 );
  r.RecordAccess( 1 );
  CHECK_EQ( r.Size(), size_t( 0 ) ); // not yet evictable
  r.SetEvictable( 1, true );
  CHECK_EQ( r.Size(), size_t( 1 ) );
}

HIANA_CASE( randomized_against_reference_model )
{
  // Deterministic simulation of the official LRU-k rule, checked step by step.
  struct Ref
  {
    deque<uint64_t> hist {}; // kept timestamps, oldest first, capped at k
    bool evictable { false };
  };
  const size_t K = 3;
  LRUKReplacer r( 100, K );
  unordered_map<frame_id_t, Ref> model;
  uint64_t now = 0;
  uint64_t seed = 0x15F445;
  auto rnd = [&seed]() {
    seed = seed * 6364136223846793005ULL + 1442695040888963407ULL;
    return static_cast<uint32_t>( seed >> 33 );
  };
  for ( int step = 0; step < 3000; step++ ) {
    int op = rnd() % 4;
    if ( op == 0 ) {
      frame_id_t fid = static_cast<frame_id_t>( rnd() % 20 );
      r.RecordAccess( fid );
      now += 1;
      auto& ref = model[fid];
      ref.hist.push_back( now );
      if ( ref.hist.size() > K ) {
        ref.hist.pop_front();
      }
    } else if ( op == 1 ) {
      frame_id_t fid = static_cast<frame_id_t>( rnd() % 20 );
      bool ev = rnd() % 2 == 0;
      if ( model.count( fid ) ) {
        r.SetEvictable( fid, ev );
        model[fid].evictable = ev;
      }
    } else if ( op == 2 ) {
      frame_id_t fid = static_cast<frame_id_t>( rnd() % 20 );
      r.Remove( fid );
      model.erase( fid );
    } else {
      // reference: what should be evicted?
      optional<frame_id_t> want;
      bool want_inf = false;
      uint64_t want_key = 0;
      uint64_t want_last = 0;
      for ( auto& [fid, ref] : model ) {
        if ( not ref.evictable ) {
          continue;
        }
        if ( ref.hist.size() < K ) {
          uint64_t last = ref.hist.back(); // classic LRU: most recent access
          if ( not want_inf or last < want_last ) {
            want = fid;
            want_inf = true;
            want_last = last;
          }
        } else {
          uint64_t kd = now + 1 - ref.hist.front();
          if ( not want_inf ) {
            if ( kd > want_key ) {
              want = fid;
              want_key = kd;
            }
          }
          // +inf group always wins: skip while an inf candidate exists
        }
      }
      auto got = r.Evict();
      if ( want.has_value() ) {
        CHECK( got.has_value() );
        if ( got.has_value() ) {
          CHECK_EQ( *got, *want );
        }
        model.erase( *want );
      } else {
        CHECK( not got.has_value() );
      }
    }
    // sizes must agree
    size_t model_size = 0;
    for ( auto& [fid, ref] : model ) {
      if ( ref.evictable ) {
        model_size += 1;
      }
    }
    CHECK_EQ( r.Size(), model_size );
  }
}

static const hiana::Case CASES[] = {
  { "empty_replacer_evicts_nothing", case_empty_replacer_evicts_nothing },
  { "k1_is_classic_lru", case_k1_is_classic_lru },
  { "k1_recent_access_delays_eviction", case_k1_recent_access_delays_eviction },
  { "k2_inf_beats_full_history", case_k2_inf_beats_full_history },
  { "k2_full_histories_compared_by_kth_access", case_k2_full_histories_compared_by_kth_access },
  { "inf_group_uses_classic_lru", case_inf_group_uses_classic_lru },
  { "pinned_frames_not_evicted", case_pinned_frames_not_evicted },
  { "evicted_frame_starts_fresh", case_evicted_frame_starts_fresh },
  { "remove_excludes_frame", case_remove_excludes_frame },
  { "record_access_extends_size_only_when_evictable", case_record_access_extends_size_only_when_evictable },
  { "randomized_against_reference_model", case_randomized_against_reference_model },
};

int main()
{
  hiana::run_all( CASES, sizeof( CASES ) / sizeof( CASES[0] ) );
  return 0;
}
