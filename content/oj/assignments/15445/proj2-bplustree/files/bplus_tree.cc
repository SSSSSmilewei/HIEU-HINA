#include "bplus_tree.h"

#include <cstdint>
#include <memory>
#include <utility>
#include <vector>

BPlusTree::BPlusTree( size_t leaf_max_keys, size_t internal_max_keys )
  : leaf_max_keys_( leaf_max_keys ), internal_max_keys_( internal_max_keys )
{
  // Your code here (design your own node structures in the header).
}

bool BPlusTree::Insert( int64_t key, int64_t value )
{
  (void)key; (void)value; // Your code here.
  return false;
}

bool BPlusTree::Find( int64_t key, int64_t* out_value ) const
{
  (void)key; (void)out_value; // Your code here.
  return false;
}

bool BPlusTree::Contains( int64_t key ) const
{
  (void)key; // Your code here.
  return false;
}

std::vector<std::pair<int64_t, int64_t>> BPlusTree::ScanAll() const
{
  (void)this; // Your code here.
  return {};
}

size_t BPlusTree::Size() const
{
  (void)this; // Your code here.
  return 0;
}
