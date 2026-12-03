#!/bin/bash
# Lab 8 - Task 2: for, while and until loops on the dataset
# Run from the repo root:  bash labs/lab8/p2_loops.sh

routes_file="dataset/processed/routes.csv"

echo "== for loop over files =="
for file in dataset/processed/*.csv; do
    echo "$file has $(wc -l < "$file" | tr -d " ") lines"
done

echo
echo "== for loop over a list of hub stops =="
for stop in Farmgate Shahbag Gulistan Mohakhali; do
    n=$(grep -c ",$stop$" <(cut -d, -f2,5 dataset/processed/stops.csv | sort -u))
    echo "$stop is served by $n routes"
done

echo
echo "== while loop: count Short / Medium / Long routes =="
short=0; medium=0; long=0
while IFS=',' read -r code name stops length rest; do
    [ "$code" = "route_code" ] && continue
    km=${length%.*}
    if [ "$km" -ge 30 ]; then
        ((long++))
    elif [ "$km" -ge 15 ]; then
        ((medium++))
    else
        ((short++))
    fi
done < <(tail -n +2 "$routes_file")
echo "Short (<15 km)   : $short"
echo "Medium (15-30 km): $medium"
echo "Long (>=30 km)   : $long"

echo
echo "== C-style for loop: fare table for 1 to 10 km =="
for ((km=1; km<=10; km++)); do
    fare=$(echo "scale=2; $km * 2.70" | bc -l)
    if [ "$(echo "$fare < 10" | bc -l)" -eq 1 ]; then fare=10; fi
    printf "%2d km -> Tk %.0f\n" "$km" "$fare"
done

echo
echo "== until loop: how many km until the fare passes Tk 50? =="
km=0
fare=0
until [ "$fare" -gt 50 ]; do
    ((km++))
    fare=$(printf "%.0f" "$(echo "$km * 2.70" | bc -l)")
done
echo "At $km km the fare becomes Tk $fare"
