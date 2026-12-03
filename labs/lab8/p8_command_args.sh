#!/bin/bash
# Lab 8 - Task 8: case on a command-line argument ($1) + combined example
# Same idea as the start/stop/restart script in the lecture.
# Run from the repo root, for example:
#   bash labs/lab8/p8_command_args.sh route A-101
#   bash labs/lab8/p8_command_args.sh hubs
#   bash labs/lab8/p8_command_args.sh fare 12.5
#   bash labs/lab8/p8_command_args.sh discount

routes_file="dataset/processed/routes.csv"
stops_file="dataset/processed/stops.csv"

case "$1" in
    route)
        code=$(echo "$2" | tr 'a-z' 'A-Z')
        grep "^$code No\.," "$routes_file" || echo "Route '$2' not found"
        ;;
    hubs)
        echo "Top 5 hub stops (number of routes):"
        tail -n +2 "$stops_file" | cut -d, -f2,5 | sort -u | cut -d, -f2 \
            | sort | uniq -c | sort -rn | head -5
        ;;
    fare)
        fare=$(printf "%.0f" "$(echo "$2 * 2.70" | bc -l)")
        [ "$fare" -lt 10 ] && fare=10
        echo "BRTA fare for $2 km: Tk $fare"
        ;;
    discount)
        # combined example: if with && and || inside a case (practice rule, not BRTA policy)
        read -r -p "Enter your age: " age
        read -r -p "Are you a student with ID card? (y/n): " id
        if [[ $age -le 25 && $id == "y" ]]; then
            echo "Student half fare: you pay 50%"
        elif [[ $age -ge 65 || $age -le 5 ]]; then
            echo "Special category: please ask the conductor"
        else
            echo "Full fare"
        fi
        ;;
    *)
        echo "Usage: $0 {route CODE|hubs|fare KM|discount}"
        ;;
esac
