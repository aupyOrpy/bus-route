# Lab 7 & Lab 8 – Shell Scripting on the Bus Route Dataset

Course: CSC 4162 Programming in Python (Fall 2026–27)
Project: Dhaka Bus Route Finder & Fare Feedback System

Every script uses our project data:

- `dataset/processed/routes.csv`: 112 BRTA routes (code, name, stops, length, fare)
- `dataset/processed/stops.csv`: 1311 stop entries (route, stop name, distance)
- `dataset/app_data/feedback.json`: passenger feedback from our app

## How to run

Run from the **repo root**:

```bash
bash labs/lab7/p1_hello.sh          # run with bash
chmod +x labs/lab7/p1_hello.sh      # or make it executable
./labs/lab7/p1_hello.sh             # and run it directly

bash labs/run_all.sh                # run every script and save outputs
```

The output of every script, with the input used, is in `labs/sample_output/`.

---

## Lab 7: Shell Basics (`labs/lab7/`)

| # | Script | Lecture topic | What it does with our data |
|---|---|---|---|
| 1 | `p1_hello.sh` | First shell program, shebang, `echo $0`, `/etc/shells` | Welcome message for the project |
| 2 | `p2_variables.sh` | Variables, variable rules, `readonly`, `$(...)`, `${}`, `export`, `unset` | Counts routes (112), stop entries (1311), unique places (387) |
| 3 | `p3_comments_escape.sh` | Comments, escape characters, single/double quotes, `printf` | Prints route and fare in different quoting styles |
| 4 | `p4_read_input.sh` | `read -r -p`, splitting a CSV line with `IFS` | User types a route code and sees its details |
| 5 | `p5_operators.sh` | Arithmetic, comparison (`(( ))`, `[[ ]]`), logical operators | Compares stops and fares of two routes |
| 6 | `p6_fare_calculator.sh` | Floating point calculation with `bc`, input validation | BRTA fare (Tk 2.70/km, min Tk 10) and overcharge check |
| 7 | `p7_exercises.sh` | All Lab 7 exercises from the slides | See the list below |
| 8 | `p8_read_options.sh` | `read`, `read -a`, `read -t`, `read -s` | Fares of many routes, timed quiz, password for feedback count |

**Lab 7 exercises (in `p7_exercises.sh`):**

1. Word count of a file using shell variables: `routes.csv`
2. Line count of a file: `stops.csv`
3. Current year and current month name
4. Check whether a file exists: `feedback.json`
5. Show all contents, including hidden files, of a folder (`ls -a`)
6. Sort file contents: route lengths
7. Read a CSV line by line and print one column (the `employees.csv` exercise): route names
8. Sum of series 5 + 55 + 555 + 5555
9. Show all contents of the home directory (`ls -a "$HOME"`)
10. Print the calendar using shell variables (`cal`)
11. to 13. The "write the output" loop questions (`{1..15..3}`, `{1..10..3}`)

> Note: `{1..15..3}` (a step inside braces) needs bash 4 or newer. macOS ships
> bash 3.2, so these loops are written C-style (`for ((i=1; i<=15; i+=3))`).
> The output is the same.

---

## Lab 8: Control Flow (`labs/lab8/`)

| # | Script | Lecture topic | What it does with our data |
|---|---|---|---|
| 1 | `p1_if_elif_else.sh` | `if / elif / else` | Classifies a route as Short / Medium / Long |
| 2 | `p2_loops.sh` | `for` (list, files, C-style), `while`, `until` | Routes per category, routes per hub stop, fare table |
| 3 | `p3_break_continue.sh` | `break`, `continue` | Prints the stops of a route up to the destination, with fare |
| 4 | `p4_case_menu.sh` | `case` menu inside a loop | Search a route, routes through a stop, top hubs, fare |
| 5 | `p5_case_patterns.sh` | `case` with patterns (`A-1[0-9][0-9]`, `[a-z]`, `[A-Z]`, `[0-9]`) | Route series, rating to text, first character of a stop name |
| 6 | `p6_logical_operators.sh` | `&&`, `\|\|`, `!` between commands and in conditions | Filters routes by stops AND fare, saves a CSV |
| 7 | `p7_exercises.sh` | All Lab 8 exercises from the slides | See the list below |
| 8 | `p8_command_args.sh` | `case "$1"` (start/stop style) and the combined example | `route CODE`, `hubs`, `fare KM`, `discount` |

**Lab 8 exercises (in `p7_exercises.sh`):**

1. Largest of three numbers (if-elif-else): longest of three routes
2. Largest element of an array of six integers: highest fare among six routes
3. Numbers 1..N divisible by 3, with a total count: routes whose stop count is divisible by 3
4. Divisible by both 3 and 5, only one, or none: a route's fare
5. Factorial of a number: the number of orders in which you can visit k stops
