#!/bin/bash
# Lab 8 - Task 4: case statement - a small menu for the Bus Route app
# Run from the repo root:  bash labs/lab8/p4_case_menu.sh

routes_file="dataset/processed/routes.csv"
stops_file="dataset/processed/stops.csv"

while true; do
    echo
    echo "===== Dhaka Bus Route Finder ====="
    echo "1) Search a route by code"
    echo "2) Find routes that pass a stop"
    echo "3) Top 5 hub stops"
    echo "4) Fare for a distance"
    echo "5) Exit"
    read -r -p "Choose an option (1-5): " choice

    case $choice in
        1)
            read -r -p "Route code: " code
            code=$(echo "$code" | tr 'a-z' 'A-Z')
            grep "^$code No\.," "$routes_file" | cut -d, -f1,2,3,4,8 \
                || echo "Route not found"
            ;;
        2)
            read -r -p "Stop name: " stop
            grep -i ",$stop," "$stops_file" | cut -d, -f2,3 | sort -u \
                || echo "No route passes $stop"
            ;;
        3)
            tail -n +2 "$stops_file" | cut -d, -f2,5 | sort -u | cut -d, -f2 \
                | sort | uniq -c | sort -rn | head -5
            ;;
        4)
            read -r -p "Distance (km): " km
            fare=$(printf "%.0f" "$(echo "$km * 2.70" | bc -l)")
            [ "$fare" -lt 10 ] && fare=10
            echo "BRTA fare: Tk $fare"
            ;;
        5|q|Q)
            echo "Goodbye!"
            break
            ;;
        *)
            echo "Invalid option, try again."
            ;;
    esac
done
