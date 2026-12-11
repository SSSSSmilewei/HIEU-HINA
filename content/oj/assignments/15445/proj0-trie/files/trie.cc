#include "trie.h"

#include <map>
#include <memory>
#include <string>
#include <string_view>
#include <utility>

using namespace std;

// === TrieNode ===

TrieNode::TrieNode( char key_char ) : key_char_( key_char ) {}

TrieNode::TrieNode( const TrieNode& other )
  : key_char_( other.key_char_ ), is_value_node_( other.is_value_node_ ), children_( other.children_ )
{
}

bool TrieNode::HasChild( char key_char ) const
{
  (void)key_char; // Your code here.
  return false;
}

bool TrieNode::HasChildren() const
{
  (void)this; // Your code here.
  return false;
}

bool TrieNode::IsEndNode() const
{
  (void)this; // Your code here.
  return false;
}

char TrieNode::GetKeyChar() const
{
  (void)this; // Your code here.
  return '\0';
}

const std::map<char, std::shared_ptr<const TrieNode>>& TrieNode::GetChildren() const
{
  // Your code here (return children_).
  static const std::map<char, std::shared_ptr<const TrieNode>> empty;
  return empty;
}

std::shared_ptr<TrieNode> TrieNode::Clone() const
{
  (void)this; // Your code here: return make_shared<TrieNode>(*this);
  return nullptr;
}

// === TrieNodeWithValue<T> ===

template <typename T>
TrieNodeWithValue<T>::TrieNodeWithValue( char key_char, T value ) : TrieNode( key_char ), value_( std::move( value ) )
{
  is_value_node_ = true;
}

template <typename T>
const T& TrieNodeWithValue<T>::GetValue() const
{
  (void)this; // Your code here.
  static T dummy {};
  return dummy;
}

template <typename T>
std::shared_ptr<TrieNode> TrieNodeWithValue<T>::Clone() const
{
  (void)this; // Your code here: return make_shared<TrieNodeWithValue<T>>(*this);
  return nullptr;
}

// === Trie<T> ===

template <typename T>
const T* Trie<T>::Get( std::string_view key ) const
{
  (void)key; // Your code here.
  return nullptr;
}

template <typename T>
Trie<T> Trie<T>::Put( std::string_view key, T value ) const
{
  (void)key; (void)value; // Your code here.
  return *this;
}

template <typename T>
Trie<T> Trie<T>::Remove( std::string_view key ) const
{
  (void)key; // Your code here.
  return *this;
}

// explicit instantiations used by the tests
template class TrieNodeWithValue<int>;
template class TrieNodeWithValue<std::string>;
template class Trie<int>;
template class Trie<std::string>;
