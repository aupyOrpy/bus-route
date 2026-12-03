# Lab 7 & Lab 8 – Shell Scripting on the Bus Route Dataset

Course: CSC 4162 Programming in Python (Fall 2026–27)

All scripts use our project data in `dataset/processed/routes.csv` (112 BRTA routes)
and `dataset/processed/stops.csv` (1311 stop entries).

**Run every script from the repo root**, for example:

```bash
bash labs/lab7/p1_hello.sh
# or
chmod +x labs/lab7/p1_hello.sh
./labs/lab7/p1_hello.sh
```

## Lab 7 – Shell basics

| Script | Topic | What it does with our data |
|---|---|---|
| `p1_hello.sh` | First shell program, shebang, `echo $0` | Welcome message, lists shells |
| `p2_variables.sh` | Variables, `readonly`, `$(...)`, `${}`, `export`, `unset` | Counts routes, stop entries and unique places |
| `p3_comments_escape.sh` | Comments, escape characters, quoting | Prints route/fare with `'`, `"`, `\$`, `printf` |
| `p4_read_input.sh` | `read -r -p`, `IFS` | User enters a route code, script shows its details |
| `p5_operators.sh` | Arithmetic, comparison, logical operators | Compares stops and fares of two routes |
| `p6_fare_calculator.sh` | Floating point with `bc` | BRTA fare (Tk 2.70/km, min Tk 10) + overcharge check |
| `p7_exercises.sh` | Lecture exercises | Word/line count, year/month, file exists, sort, print only route name |

## Lab 8 – Control flow

| Script | Topic | What it does with our data |
|---|---|---|
| `p1_if_elif_else.sh` | `if / elif / else` | Classifies a route as Short / Medium / Long |
| `p2_loops.sh` | `for`, `while`, `until`, C-style `for` | Counts routes per category, hub stops, fare table |
| `p3_break_continue.sh` | `break`, `continue` | Prints stops of a route until the destination |
| `p4_case_menu.sh` | `case` menu inside a loop | Search route / routes via a stop / top hubs / fare |
| `p5_case_patterns.sh` | `case` with patterns | Route series from code, rating to text |
| `p6_logical_operators.sh` | `&&`, `\|\|`, `!` | Filters routes by stops AND fare, saves a CSV |
| `p7_exercises.sh` | Lecture exercises | Longest of three routes, array max fare, divisible by 3, factorial |

## Sample output

`labs/sample_output/` has the output of every script with the input used.
