#include "router.hh"

#include <cstdint>
#include <optional>

using namespace std;

void RouteMap::add_route( uint32_t route_prefix, uint8_t prefix_length, std::optional<uint32_t> next_hop, size_t interface_num )
{
  (void)route_prefix; (void)prefix_length; (void)next_hop; (void)interface_num; // Your code here.
}

std::optional<RouteRule> RouteMap::longest_prefix_match( uint32_t dst_addr ) const
{
  (void)dst_addr; // Your code here.
  return std::nullopt;
}

void MiniRouter::add_route( uint32_t route_prefix, uint8_t prefix_length, std::optional<uint32_t> next_hop, size_t interface_num )
{
  (void)route_prefix; (void)prefix_length; (void)next_hop; (void)interface_num; // Your code here.
}

std::optional<ForwardAction> MiniRouter::route_one( const Datagram& d )
{
  (void)d; // Your code here.
  return std::nullopt;
}
