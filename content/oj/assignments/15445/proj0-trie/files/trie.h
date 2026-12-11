#pragma once

#include <map>
#include <memory>
#include <string>
#include <string_view>
#include <utility>

/*
 * Copy-on-Write Trie (simplified from the BusTub Project 0 starter, fall 2023 shape).
 *
 * The whole tree is immutable: Put/Remove return a NEW Trie and leave *this
 * untouched. Nodes are shared through shared_ptr<const TrieNode>; only the
 * nodes along the modified path are cloned (copy-on-write).
 */

class TrieNode
{
public:
  explicit TrieNode( char key_char );
  TrieNode( const TrieNode& other ); // copy: children still shared
  virtual ~TrieNode() = default;

  bool HasChild( char key_char ) const;
  bool HasChildren() const;
  bool IsEndNode() const;
  char GetKeyChar() const;
  const std::map<char, std::shared_ptr<const TrieNode>>& GetChildren() const;

protected:
  // Same-type copy of this node (children pointers shared).
  virtual std::shared_ptr<TrieNode> Clone() const;

  char key_char_;
  bool is_value_node_ { false };
  std::map<char, std::shared_ptr<const TrieNode>> children_;

  template <typename U>
  friend class Trie;
};

template <typename T>
class TrieNodeWithValue : public TrieNode
{
public:
  TrieNodeWithValue( char key_char, T value );
  const T& GetValue() const;

protected:
  std::shared_ptr<TrieNode> Clone() const override;

private:
  T value_;
};

template <typename T>
class Trie
{
public:
  const T* Get( std::string_view key ) const;
  Trie<T> Put( std::string_view key, T value ) const;
  Trie<T> Remove( std::string_view key ) const;

  // For tests: is the tree an empty tree?
  bool IsEmpty() const { return !root_; }

private:
  // The root node of the tree, or nullptr for the empty tree.
  std::shared_ptr<const TrieNode> root_ {};

  template <typename U>
  friend class Trie;
};
