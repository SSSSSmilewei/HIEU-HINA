#!/bin/bash
# HIANA judge harness for CS144 lab2 problem 1 (Wrap32)
set -u
cd /w
echo "Compiling wrapping_integers.cc + wrapping_test.cc ..."
if ! /usr/bin/g++ -std=c++20 -O2 -Wall -Wextra -Wpedantic -o wrap_bin \
     wrapping_integers.cc wrapping_test.cc 2> compile_err.txt; then
  echo "COMPILE_ERROR"
  cat compile_err.txt >&2
  exit 1
fi
./wrap_bin
