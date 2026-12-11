#include "lru_k_replacer.h"

#include <cstddef>
#include <optional>
#include <unordered_map>

LRUKReplacer::LRUKReplacer( size_t num_frames, size_t k )
  : num_frames_( num_frames ), k_( k )
{
  // Your code here (members to add are in the header).
}

auto LRUKReplacer::Evict() -> std::optional<frame_id_t>
{
  (void)this; // Your code here.
  return std::nullopt;
}

void LRUKReplacer::RecordAccess( frame_id_t frame_id )
{
  (void)frame_id; // Your code here.
}

void LRUKReplacer::SetEvictable( frame_id_t frame_id, bool set_evictable )
{
  (void)frame_id; (void)set_evictable; // Your code here.
}

void LRUKReplacer::Remove( frame_id_t frame_id )
{
  (void)frame_id; // Your code here.
}

auto LRUKReplacer::Size() -> size_t
{
  (void)this; // Your code here.
  return 0;
}
