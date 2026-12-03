#!/bin/bash
# Lab 8 - Task 1: if / elif / else
# Classify a route as Short / Medium / Long by its length.
# Run from the repo root:  bash labs/lab8/p1_if_elif_else.sh

routes_file="dataset/processed/routes.csv"

read -r -p "Enter a route code (example A-101): " code
code=$(echo "$code" | tr 'a-z' 'A-Z')

line=$(grep "^$code No\.," "$routes_file")
if [ -z "$line" ]; then
    echo "Route $code not found."
    exit 1
fi

name=$(echo "$line" | cut -d, -f2)
length=$(echo "$line" | cut -d, -f4)
km=${length%.*}          # integer part only, because [ ] works with integers

echo "Route  : $code ($name)"
echo "Length : $length km"

if [ "$km" -ge 30 ]; then
    echo "Category: Long route"
elif [ "$km" -ge 15 ]; then
    echo "Category: Medium route"
else
    echo "Category: Short route"
fi
