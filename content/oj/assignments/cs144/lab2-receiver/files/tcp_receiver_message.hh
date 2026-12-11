#pragma once

#include "wrapping_integers.hh"

#include <cstdint>
#include <optional>

// A message from our receiver back to the peer's sender.
struct TCPReceiverMessage
{
  // The sequence number of the first byte of the stream that the receiver
  // hasn't received yet (nullopt if no SYN has been received).
  std::optional<Wrap32> ackno {};
  // How many more bytes the receiver is willing to accept, capped to 16 bits.
  uint16_t window_size {};
  bool RST {};
};
