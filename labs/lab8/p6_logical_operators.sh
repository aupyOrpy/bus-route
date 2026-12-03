#!/bin/bash
# Lab 8 - Task 6: Logical operators (&&, ||, !)
# Run from the repo root:  bash labs/lab8/p6_logical_operators.sh

routes_file="dataset/processed/routes.csv"
out_dir="outputs/lab8"

# between commands
[ -f "$routes_file" ] && echo "routes.csv exists" || echo "routes.csv missing"
cd /nonexistent_folder 2>/dev/null || echo "cd failed (as expected)"

# ! (not): create the output folder only if it does not exist
if [ ! -d "$out_dir" ]; then
    mkdir -p "$out_dir"
    echo "Created $out_dir"
fi

read -r -p "Minimum number of stops: " min_stops
read -r -p "Maximum fare (Tk): " max_fare

if ! [[ "$min_stops" =~ ^[0-9]+$ && "$max_fare" =~ ^[0-9]+$ ]]; then
    echo "Error: please enter whole numbers."
    exit 1
fi

result="$out_dir/filtered_routes.csv"
echo "route_code,route_name,num_stops,full_fare_tk" > "$result"

count=0
while IFS=',' read -r code name stops length start end gap fare; do
    # AND inside [ ] style: two separate brackets
    if [ "$stops" -ge "$min_stops" ] && [ "$fare" -le "$max_fare" ]; then
        echo "$code,$name,$stops,$fare" >> "$result"
        ((count++))
    fi
done < <(tail -n +2 "$routes_file")

echo "Routes with >= $min_stops stops AND fare <= Tk $max_fare : $count"
echo "Saved to $result"
head -6 "$result"

# OR inside [[ ]]
read -r -p "Enter a route code to check: " c
c=$(echo "$c" | tr 'a-z' 'A-Z')
km=$(grep "^$c No\.," "$routes_file" | cut -d, -f4)
km=${km%.*}
if [[ -z "$km" ]]; then
    echo "Route not found"
elif [[ $km -lt 13 || $km -gt 50 ]]; then
    echo "$c is a special case: very short or very long route ($km km)"
else
    echo "$c is a normal length route ($km km)"
fi
