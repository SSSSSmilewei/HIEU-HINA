#pragma once

#include <cstdint>
#include <optional>
#include <string>
#include <utility>
#include <vector>

/*
 * Simplified from the official Minnow Checkpoint 5-6 router:
 * instead of a full NetworkInterface stack (ARP + Ethernet), this assignment
 * focuses on the routing table and the per-datagram forwarding decision.
 *
 * IPv4 addresses are plain uint32_t (big-endian numeric value).
 * A "dotted-quad" helper for tests: 10.0.0.1 == 0x0A000001.
 */

struct RouteRule
{
  uint32_t route_prefix {};  // numeric IPv4 prefix, e.g. 305070080 for 18.47.0.0
  uint8_t prefix_length {};  // 0..32 significant high-order bits
  // nullopt = the destination network is directly attached: next hop is the
  // datagram's destination address itself (official Address("0.0.0.0")).
  std::optional<uint32_t> next_hop {};
  size_t interface_num {};   // which of the router's interfaces to send out
};

struct Datagram
{
  uint32_t src {};
  uint32_t dst {};
  uint8_t ttl {};
  std::string payload {};
};

struct ForwardAction
{
  size_t interface_num {};
  std::optional<uint32_t> next_hop {}; // resolved next hop (dst if the route is direct)
  uint8_t new_ttl {};                   // TTL after decrement
};

// The routing table: supports adding routes and longest-prefix-match lookup.
class RouteMap
{
public:
  void add_route( uint32_t route_prefix, uint8_t prefix_length, std::optional<uint32_t> next_hop, size_t interface_num );

  /* Return the matching route with the biggest prefix_length, or nullopt if none matches. */
  std::optional<RouteRule> longest_prefix_match( uint32_t dst_addr ) const;
};

// The router's per-datagram forwarding decision (the heart of Router::route()).
class MiniRouter
{
public:
  void add_route( uint32_t route_prefix, uint8_t prefix_length, std::optional<uint32_t> next_hop, size_t interface_num );

  /*
   * Route one datagram. Semantics follow the official Checkpoint 6 document:
   *  - find the longest-prefix-match route; if none matches, drop (nullopt);
   *  - decrement the TTL; if the TTL was already zero, or hits zero after the
   *    decrement, drop (nullopt);
   *  - otherwise forward on the route's interface to the resolved next hop.
   */
  std::optional<ForwardAction> route_one( const Datagram& d );

private:
  RouteMap map_ {};
};
