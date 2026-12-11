#include "wrapping_integers.hh"

#include <cstdint>

Wrap32 Wrap32::wrap( uint64_t n, Wrap32 zero_point )
{
  (void)n; (void)zero_point; // Your code here.
  return Wrap32 { 0 };
}

uint64_t Wrap32::unwrap( Wrap32 zero_point, uint64_t checkpoint ) const
{
  (void)zero_point; (void)checkpoint; // Your code here.
  return {};
}
