#!/bin/bash
# Lab 7 - Task 7: Lecture exercises solved on our project dataset
# Run from the repo root:  bash labs/lab7/p7_exercises.sh

routes_file="dataset/processed/routes.csv"
stops_file="dataset/processed/stops.csv"
log_file="dataset/app_data/feedback.json"

echo "1) Word count of routes.csv using shell variables"
count=$(wc -w < "$routes_file" | tr -d " ")   # tr removes extra spaces
echo "   Word count: $count"

echo "2) Line count of stops.csv"
lines=$(wc -l < "$stops_file" | tr -d " ")
echo "   Line count of $stops_file: $lines"

echo "3) Current year and month (when this report is made)"
year=$(date +%Y)
month=$(date +%B)
echo "   Current year: $year, current month: $month"

echo "4) Check if the feedback file exists"
if [ -f "$log_file" ]; then
    echo "   $log_file exists."
else
    echo "   $log_file does not exist."
fi

echo "5) Show all files (including hidden) of the dataset folder"
ls -a dataset

echo "6) Sort the route lengths (first 5, shortest first)"
tail -n +2 "$routes_file" | cut -d, -f4 | sort -n | head -5

echo "7) Read routes.csv line by line, print only the route name (first 10)"
#    (same idea as the employees.csv exercise)
n=0
while IFS=',' read -r code name stops length start end gap fare; do
    n=$((n + 1))
    [ $n -eq 1 ] && continue          # skip header
    echo "   $name"
    [ $n -eq 11 ] && break
done < "$routes_file"

echo "8) Sum of series 5 + 55 + 555 ... (first 4 terms)"
term=5
sum=0
for ((i=1; i<=4; i++)); do
    sum=$((sum + term))
    term=$((term * 10 + 5))
done
echo "   Sum = $sum"

echo "9) Show all contents (including hidden) of the user's home directory"
#    full command is:  ls -a "$HOME"   (here only the first 5 are shown)
echo "   Home directory: $HOME"
ls -a "$HOME" | head -5

echo "10) Print the calendar of the current month using shell variables"
month_num=$(date +%m)
year=$(date +%Y)
cal "$month_num" "$year"

# 11-13) "Write the output" questions from the slides.
# The slides use {start..end..step}. Step in braces needs bash 4+,
# so here the same loop is written C-style, which works on every bash.

echo "11) Output of: for i in {1..15..3}; do echo \$((i+1)); done"
for ((i=1; i<=15; i+=3)); do echo "   $((i+1))"; done

echo "12) Output of: for i in {1..10..3}; do echo \$i; done"
for ((i=1; i<=10; i+=3)); do echo "   $i"; done

echo "13) Output of: for n in {1..15..3}; do echo \$n; done"
for ((n=1; n<=15; n+=3)); do echo "   $n"; done
