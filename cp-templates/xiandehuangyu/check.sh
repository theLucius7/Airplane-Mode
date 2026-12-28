#!/usr/bin/env bash
set -e

g++ -O2 -std=c++20 a.cpp -o a
g++ -O2 -std=c++20 brute.cpp -o brute
g++ -O2 -std=c++20 gen.cpp -o gen

for ((i = 1; i <= 10000; i++)); do
    ./gen > in.txt
    ./a < in.txt > out.txt
    ./brute < in.txt > ans.txt
    if ! diff -w out.txt ans.txt > /dev/null; then
        echo "WA on #$i"
        cp in.txt fail_in.txt
        echo "--- in ---"; cat in.txt
        echo "--- out ---"; cat out.txt
        echo "--- ans ---"; cat ans.txt
        exit 1
    fi
    (( i % 500 == 0 )) && echo "OK $i"
done
echo "PASS ALL"

