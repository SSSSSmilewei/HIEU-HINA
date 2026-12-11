#include "byte_stream.hh"

#include <algorithm>
#include <stdexcept>

using namespace std;

// You will need to add private member variables to the ByteStream class in byte_stream.hh.
// Remember: capacity limits only the bytes written-but-not-yet-read,
// not the total length of the stream.

void Writer::push( std::string data )
{
  (void)data; // Your code here.
}

void Writer::close()
{
  // Your code here.
}

void Writer::set_error()
{
  // Your code here.
}

bool Writer::is_closed() const
{
  return false; // Your code here.
}

uint64_t Writer::available_capacity() const
{
  return {}; // Your code here.
}

uint64_t Writer::bytes_pushed() const
{
  return {}; // Your code here.
}

string_view Reader::peek() const
{
  return {}; // Your code here.
}

void Reader::pop( uint64_t len )
{
  (void)len; // Your code here.
}

bool Reader::is_finished() const
{
  return false; // Your code here.
}

bool Reader::has_error() const
{
  return false; // Your code here.
}

uint64_t Reader::bytes_buffered() const
{
  return {}; // Your code here.
}

uint64_t Reader::bytes_popped() const
{
  return {}; // Your code here.
}
