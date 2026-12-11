#pragma once

#include <cstdint>
#include <memory>
#include <utility>
#include <vector>

/*
 * B+ Tree — simplified, standalone version of the BusTub Project 2 core:
 * search and insertion with node splits. Keys and values are int64_t.
 *
 * A B+ tree stores values only in leaves; internal nodes carry separator
 * keys. Leaves are chained left-to-right, which is what makes range scans
 * and full traversals fast. In this assignment the tree is single-threaded
 * (no latches needed) and supports Insert / Find / Contains / ScanAll.
 */

class BPlusTree
{
public:
  /**
   * @param leaf_max_keys     maximum number of keys in a leaf node
   * @param internal_max_keys maximum number of keys in an internal node
   */
  explicit BPlusTree( size_t leaf_max_keys = 3, size_t internal_max_keys = 3 );

  /** Insert a key-value pair. Returns false if the key already exists. */
  bool Insert( int64_t key, int64_t value );

  /** Find the value for a key. Returns false if the key is absent. */
  bool Find( int64_t key, int64_t* out_value ) const;

  bool Contains( int64_t key ) const;

  /** All key-value pairs in key order (walks the leaf chain). */
  std::vector<std::pair<int64_t, int64_t>> ScanAll() const;

  /** Number of stored keys. */
  size_t Size() const;
};
