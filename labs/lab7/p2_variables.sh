#!/bin/bash
# Lab 7 - Task 2: Shell Variables (using our project dataset)
# Run from the repo root:  bash labs/lab7/p2_variables.sh

# --- normal variables (no spaces around =) ---
project="Dhaka Bus Route Finder"
city="Dhaka"
routes_file="dataset/processed/routes.csv"
stops_file="dataset/processed/stops.csv"

# --- constants (readonly) : BRTA fare rule, Sept 2026 gazette ---
readonly FARE_PER_KM=2.70
readonly MIN_FARE=10

# --- variables that store command output ---
today=$(date +%F)
total_lines=$(wc -l < "$routes_file")
total_routes=$((total_lines - 1))          # minus the header line
stop_lines=$(wc -l < "$stops_file")
total_stop_entries=$((stop_lines - 1))
unique_places=$(tail -n +2 "$stops_file" | cut -d, -f5 | sort -u | wc -l | tr -d " ")

echo "Project       : $project ($city)"
echo "Report date   : $today"
echo "Data file     : ${routes_file}"
echo "Backup name   : ${routes_file}_backup"   # braces separate the name from text
echo "Total routes  : $total_routes"
echo "Stop entries  : $total_stop_entries"
echo "Unique places : $unique_places"
echo "Fare rule     : Tk $FARE_PER_KM per km, minimum Tk $MIN_FARE"

# --- variable rules ---
# names: letters, numbers, underscore; must not start with a number
route_1="A-101"          # valid   (1route="A-101" would be invalid)
# names are case-sensitive: these are 3 different variables
stop="Farmgate"; Stop="Shahbag"; STOP="Gulistan"
echo "stop=$stop, Stop=$Stop, STOP=$STOP"
echo "Variable route_1 = $route_1"

# --- arithmetic expansion ---
count=$total_routes
count=$((count + 1))
echo "If one new route is added, total becomes: $count"

# --- export makes a variable visible to child commands ---
export COURSE="CSC 4162 Programming in Python"
bash -c 'echo "Child process can see COURSE = $COURSE"'

# --- unset removes a variable ---
unset city
echo "After unset, city = '$city'"
