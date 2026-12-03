#!/bin/bash
# Runs every Lab 7 and Lab 8 script with sample input and saves the
# output in labs/sample_output/.
# Run from the repo root:  bash labs/run_all.sh

out_dir="labs/sample_output"
[ ! -d "$out_dir" ] && mkdir -p "$out_dir"

# run SCRIPT "ARGS" INPUT1 INPUT2 ...
run() {
    script=$1; args=$2; shift 2
    lab=$(basename "$(dirname "$script")")
    name=$(basename "$script" .sh)
    [ -n "$args" ] && name="${name}_${args// /_}"
    file="$out_dir/${lab}_${name}.txt"
    {
        echo "\$ bash $script $args"
        [ $# -gt 0 ] && echo "(input: $*)"
        echo
        printf '%s\n' "$@" | bash "$script" $args 2>&1 | perl -pe "s/.\x08//g"   # removes cal highlight codes
    } > "$file"
    echo "saved $file"
}

# ---------- Lab 7 ----------
run labs/lab7/p1_hello.sh ""
run labs/lab7/p2_variables.sh ""
run labs/lab7/p3_comments_escape.sh ""
run labs/lab7/p4_read_input.sh "" Sadia a-101
run labs/lab7/p5_operators.sh "" A-101 A-102
run labs/lab7/p6_fare_calculator.sh "" 16.9 60
run labs/lab7/p7_exercises.sh ""
run labs/lab7/p8_read_options.sh "" Sadia "A-101 A-426 X-1" 10 admin123

# ---------- Lab 8 ----------
run labs/lab8/p1_if_elif_else.sh "" A-426
run labs/lab8/p2_loops.sh ""
run labs/lab8/p3_break_continue.sh "" A-101 Farmgate
run labs/lab8/p4_case_menu.sh "" 1 A-102 2 Shahbag 3 4 7.5 9 5
run labs/lab8/p5_case_patterns.sh "" A-426 2 "mirpur-10"
run labs/lab8/p6_logical_operators.sh "" 15 50 A-127
run labs/lab8/p7_exercises.sh "" A-101 A-102 A-426 10 A-101 5
run labs/lab8/p8_command_args.sh "route A-101"
run labs/lab8/p8_command_args.sh "hubs"
run labs/lab8/p8_command_args.sh "fare 12.5"
run labs/lab8/p8_command_args.sh "discount" 21 y
run labs/lab8/p8_command_args.sh "stop"
