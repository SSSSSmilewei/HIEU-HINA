#!/bin/bash
# HIANA judge harness for CS144 lab2 problem 2 (TCPReceiver) — also re-runs the Wrap32 tests
set -u
cd /w
echo "Compiling wrapping_integers.cc + wrapping_test.cc ..."
if ! /usr/bin/g++ -std=c++20 -O2 -Wall -Wextra -Wpedantic -o wrap_bin \
     wrapping_integers.cc wrapping_test.cc 2> compile_err.txt; then
  echo "COMPILE_ERROR"
  cat compile_err.txt >&2
  exit 1
fi
./wrap_bin || exit 1
echo "Compiling byte_stream.cc byte_stream_helpers.cc reassembler.cc wrapping_integers.cc tcp_receiver.cc tcp_receiver_test.cc ..."
if ! /usr/bin/g++ -std=c++20 -O2 -Wall -Wextra -Wpedantic -o recv_bin \
     byte_stream.cc byte_stream_helpers.cc reassembler.cc wrapping_integers.cc tcp_receiver.cc \
     tcp_receiver_test.cc 2> compile_err.txt; then
  echo "COMPILE_ERROR"
  cat compile_err.txt >&2
  exit 1
fi
./recv_bin || exit 1
