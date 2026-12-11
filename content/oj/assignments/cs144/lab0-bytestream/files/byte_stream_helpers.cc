#include "byte_stream.hh"

ByteStream::ByteStream( uint64_t capacity ) : capacity_( capacity ) {}

Reader& ByteStream::reader() { return static_cast<Reader&>( *this ); }
const Reader& ByteStream::reader() const { return static_cast<const Reader&>( *this ); }
Writer& ByteStream::writer() { return static_cast<Writer&>( *this ); }
const Writer& ByteStream::writer() const { return static_cast<const Writer&>( *this ); }

void read( Reader& reader, uint64_t len, std::string& out )
{
  out.clear();
  while ( len > 0 and reader.bytes_buffered() > 0 ) {
    auto view = reader.peek();
    uint64_t n = std::min( len, view.size() );
    out.append( view.substr( 0, n ) );
    reader.pop( n );
    len -= n;
  }
}
