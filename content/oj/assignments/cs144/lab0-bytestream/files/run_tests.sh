#!/bin/bash
# HIANA judge harness for CS144 lab0 (ByteStream)
set -u
cd /w
echo "Compiling byte_stream.cc + byte_stream_helpers.cc + byte_stream_test.cc ..."
if ! /usr/bin/g++ -std=c++20 -O2 -Wall -Wextra -Wpedantic -o test_bin \
     byte_stream.cc byte_stream_helpers.cc byte_stream_test.cc 2> compile_err.txt; then
  echo "COMPILE_ERROR"
  cat compile_err.txt >&2
  exit 1
fi
./test_bin
