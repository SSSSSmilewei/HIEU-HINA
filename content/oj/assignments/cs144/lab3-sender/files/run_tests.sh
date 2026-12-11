#!/bin/bash
# HIANA judge harness for CS144 lab3 (TCPSender)
set -u
cd /w
echo "Compiling byte_stream.cc byte_stream_helpers.cc reassembler.cc wrapping_integers.cc tcp_sender.cc tcp_sender_test.cc ..."
if ! /usr/bin/g++ -std=c++20 -O2 -Wall -Wextra -Wpedantic -o test_bin \
     byte_stream.cc byte_stream_helpers.cc reassembler.cc wrapping_integers.cc tcp_sender.cc \
     tcp_sender_test.cc 2> compile_err.txt; then
  echo "COMPILE_ERROR"
  cat compile_err.txt >&2
  exit 1
fi
./test_bin
