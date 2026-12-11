#pragma once

#include <cstddef>
#include <cstdint>
#include <optional>
#include <unordered_map>

/*
 * LRU-K Replacer — simplified (single-threaded) from the BusTub Project 1
 * starter interface (fall 2024 shape).
 *
 * The LRU-k algorithm evicts a frame whose backward k-distance is maximum
 * of all frames. Backward k-distance is computed as the difference in time
 * between the current timestamp and the timestamp of the kth previous access.
 * A frame with fewer than k historical accesses is given +inf as its backward
 * k-distance; among several +inf frames, classical LRU (earliest access
 * first) chooses the victim.
 */

/** A handle for a frame a buffer pool manages. */
using frame_id_t = int32_t;

class LRUKReplacer
{
public:
  /**
   * @param num_frames the total number of frames the replacer may track
   * @param k the "k" of LRU-k (how many accesses are remembered)
   */
  explicit LRUKReplacer( size_t num_frames, size_t k );

  /** @return the id of the frame to evict, or nullopt if nothing is evictable. */
  auto Evict() -> std::optional<frame_id_t>;

  /** Record that the given frame has been accessed at the next logical timestamp. */
  void RecordAccess( frame_id_t frame_id );

  /** Control whether a frame is allowed to be evicted (pin / unpin). */
  void SetEvictable( frame_id_t frame_id, bool set_evictable );

  /** Delete a frame from the replacer entirely (no error if already gone in this simplified version). */
  void Remove( frame_id_t frame_id );

  /** @return the number of frames that are currently evictable. */
  auto Size() -> size_t;

private:
  // Add your own member variables here (feel free to change this section).
  uint64_t current_timestamp_ { 0 };
  size_t num_frames_ { 0 };
  size_t k_ { 0 };
};
