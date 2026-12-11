#include "tcp_sender.hh"

#include <cstdint>
#include <optional>

using namespace std;

// Tips: the maximum payload length of one segment (officially TCPConfig::MAX_PAYLOAD_SIZE).
static constexpr uint64_t MAX_PAYLOAD_SIZE = 1452;

TCPSender::TCPSender( uint64_t initial_RTO_ms, std::optional<Wrap32> fixed_isn )
{
  (void)initial_RTO_ms; (void)fixed_isn; // Your code here: save both as member variables.
}

void TCPSender::push( Reader& outbound_stream )
{
  (void)outbound_stream; // Your code here.
}

std::optional<TCPSenderMessage> TCPSender::maybe_send()
{
  return {}; // Your code here.
}

TCPSenderMessage TCPSender::send_empty_message() const
{
  return TCPSenderMessage {}; // Your code here.
}

void TCPSender::receive( const TCPReceiverMessage& msg )
{
  (void)msg; // Your code here.
}

void TCPSender::tick( uint64_t ms_since_last_tick )
{
  (void)ms_since_last_tick; // Your code here.
}

uint64_t TCPSender::sequence_numbers_in_flight() const
{
  return {}; // Your code here.
}

uint64_t TCPSender::consecutive_retransmissions() const
{
  return {}; // Your code here.
}
