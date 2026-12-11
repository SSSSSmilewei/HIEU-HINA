#pragma once

#include "wrapping_integers.hh"

#include <cstdint>
#include <string>

// A message from the peer's sender to our receiver.
// Simplified (no serialization) from the official Minnow checkpoint 2-3 message types.
struct TCPSenderMessage
{
  Wrap32 seqno {};        // sequence number of the first byte of the payload (or of the SYN/FIN flag)
  bool SYN {};            // occupies one sequence number
  std::string payload {}; // up to 1452 bytes (excluding SYN/FIN flags)
  bool FIN {};            // occupies one sequence number
  bool RST {};            // error signal

  // Total number of sequence numbers occupied by this segment, including SYN/FIN flags.
  uint64_t sequence_length() const
  {
    return static_cast<uint64_t>( SYN ) + payload.size() + static_cast<uint64_t>( FIN );
  }
};
