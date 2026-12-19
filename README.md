# Dhaka Bus Route Finder & Fare Feedback System

CSC 4162 Programming in Python, Fall 2026–27 · AIUB · Section B · Course teacher: MD. KAMRUL ISLAM

| Name | Student ID |
|---|---|
| Sadia Ahmed | 23-55053-3 |
| Orpyta Karmokar Aupy | 23-55051-3 |
| Samiul Hasan | 23-55331-3 |

A Tkinter desktop app that finds Dhaka bus routes, shows the official BRTA fare, detects overcharging and
collects passenger feedback (mid-term), extended in the final term with a **Data Science workflow**
(data understanding, cleaning, EDA, clustering, findings) whose results are used inside the app.

## How to run

```bash
pip install -r requirements.txt      # Anaconda already has all of these
python main.py                       # the app  (admin login: admin / admin123)
jupyter notebook                     # open the 3 notebooks in order
python -m unittest discover tests    # 33 automatic tests (use a copy of the data)
```

## Data Science workflow (notebooks, run in this order)

| Notebook | Steps from the project requirements |
|---|---|
| `Checkpoint1_Data_Understanding.ipynb` | Problem definition + 5 analytical questions, data collection (sources), data understanding (structure, types, statistics, missing values, duplicates), first EDA |
| `Checkpoint2_Data_Preprocessing.ipynb` | Data cleaning (duplicates, route codes, 11 stop-name spelling variants, types, invalid values, outliers), feature preparation, scaling without leakage, **5 clustering models** compared with silhouette score |
| `Checkpoint3_EDA_Findings.ipynb` | EDA of routes, feedback and search history, K-Means cluster interpretation, demand gap, **answers to the 5 questions**, how the findings are used in the app, limitations |

Each notebook also has an `.html` copy with all outputs. Figures are saved in `outputs/`.

## Dataset

| Folder / file | Content | Source |
|---|---|---|
| `dataset/brta_pdf/` | Official BRTA Dhaka Metro Area bus fare list (PDF) | https://brta.gov.bd/pages/static-pages/6922de89933eb65569e1b600 |
| `dataset/raw/dhaka_metro_area_bus_fare_list.json` | Digitised fare list (PDF → OCR → JSON), 112 routes | https://github.com/imamhossain94/dhaka-metro-area-bus-fare-list |
| `dataset/app_data/` | Data produced by our app: feedback, search history | Our application (sample data for the demo) |
| `dataset/processed/` | Tidy and cleaned tables made by the notebooks (`routes_clean.csv`, `stops_clean.csv`, `feedback_clean.csv`, train/test sets) | Checkpoint 1 and 2 |

Fare rate: Government gazette, September 2026: **Tk 2.70 per km, minimum Tk 10**.

> Note: the passenger feedback (20 rows) and search history (48 rows) are sample data made for the demo,
> not real passengers. The BRTA route data is real.

## App features

| Feature | Where in the app |
|---|---|
| Route search with English, Bangla or partial stop names | Passenger → Route Search |
| One or two bus changes when there is no direct bus, with clear trip text | Passenger → Route Search |
| ⭐ Recommended route (fare + stops + rating) | Passenger → Route Search |
| Journey line: stops drawn on a line, start/end and bus-change stops marked | Passenger → Route Search (below the table) |
| Stop list with Bangla names, km, "buses here" (hub count) and route group | Passenger → Stop List |
| Feedback with overcharge check | Passenger → Give Feedback |
| Search history, search again, clear | Passenger → History |
| Route add / update / delete, all routes with K-Means group | Admin → Manage Routes, All Routes |
| Statistics, correlation, trend, 5 charts | Admin → Statistics & Charts |
| Demand gap (searched but no direct bus) | Admin → Demand Gap |
| CSV / TXT / PNG export, SHA-256 password, change password | Admin → Export & Security |

## Connection between the app and the analysis

`prepare_app_data.py` copies the cleaned stop names from `dataset/processed/stops_clean.csv` into the app
data (`data/buses.json`, 376 places instead of 387), and the K-Means route group of every route from `dataset/processed/route_clusters.csv` (saved by Checkpoint 3). Example: before cleaning, Abdullahpur → Babu Bazar Bridge
had no direct bus because the same place was spelled two ways; now the app finds 2 direct buses.
The app's admin panel shows the same statistics, trend and demand gap live from new feedback and searches.

## App files

| File | Purpose |
|---|---|
| `main.py` | Starts the app |
| `models.py` | `BusRoute`, `Feedback` classes, constants |
| `manager.py` | JSON load/save, route CRUD, smart stop search, direct + bus-change search, feedback, history, password hash |
| `analyzer.py` | NumPy statistics, correlation, trend, demand gap, recommendation score |
| `charts.py` | 5 matplotlib charts for the admin panel |
| `exporter.py` | CSV / TXT / PNG export to `exports/` |
| `gui.py` | Tkinter windows: Home, Passenger (4 tabs), Admin (6 tabs) |
| `i18n.py` | English and Bangla text |
| `prepare_app_data.py` | Puts the cleaned data into the app |
| `tests/test_app.py` | 33 `unittest` tests |
| `data/` | The app's live data (routes, feedback, search history, admin password hash) |

## Lab work

`labs/lab7`, `labs/lab8`: lab exercises (shell scripts) done with the bus route dataset, kept in this repository
as asked by the course teacher. They are separate from the final project and are not needed to run it.

## Team contribution

The work was shared equally between the three members. Each member completed part of every lab, one
notebook or data task, one app part, one extra app feature, three report sections, four slides and one
part of the demo, and each member was responsible for one major task.

### Lab 7 and Lab 8 (16 programs)

| Member | Programs | Total |
|---|---|---|
| Sadia Ahmed | Lab 7: p1 hello, p4 read input, p6 fare calculator · Lab 8: p1 if-elif-else, p4 case menu, p8 command args | 6 |
| Orpyta Karmokar Aupy | Lab 7: p2 variables, p5 operators · Lab 8: p2 loops, p5 case patterns, p7 exercises | 5 |
| Samiul Hasan | Lab 7: p3 comments/escape, p7 exercises, p8 read options · Lab 8: p3 break/continue, p6 logical operators | 5 |

Lab 7 is in `labs/lab7` and Lab 8 is in `labs/lab8`.

### Lab 9 (`Checkpoint2_Data_Preprocessing.ipynb`)

| Member | Sections |
|---|---|
| Sadia Ahmed | Problem 1: Data Cleaning (1.1 missing values, 1.2 duplicates, 1.3 inconsistent values, 1.4 data types, 1.5 invalid values) and the Preprocessing Decision Log |
| Orpyta Karmokar Aupy | Problem 2: Outlier Treatment and Problem 3: Feature Preparation (new features, log transform, encoding, overcharge feature) |
| Samiul Hasan | Problem 4: Split, Scaling and Export, and the ML Models (5 clustering models, preprocessing experiment, test check, cluster interpretation) |

### Final-term project

| Work | Sadia Ahmed | Orpyta Karmokar Aupy | Samiul Hasan |
|---|---|---|---|
| Notebook / data | Checkpoint 3: EDA and Findings | Checkpoint 1: Data Collection and Understanding | `prepare_app_data.py` (cleaned data into the app) and README |
| App part | Part 3: Export, password hashing, 33 tests | Part 1: Smart Search, bus change, recommendation, search history | Part 2: Statistics, charts, demand gap |
| Report sections | 4. Cleaning, 5. EDA, 8. Findings | 2. Data Collection, 3. Data Understanding, 7. App Extension | 1. Problem, 6. Modeling, 9. Limitations |
| Slides | 1 Title, 5 Cleaning, 7 Overcharge, 12 Key findings | 3 Problem, 4 Dataset, 6 EDA routes, 10 App | 2 Mid-term to final, 8 Model, 9 Clusters, 11 Demand gap |
| Demo (slide 14) | Export and running the tests | Passenger search and bus change | Admin statistics and demand gap |

### Additional app features

| Member | Feature | Where in the app |
|---|---|---|
| Sadia Ahmed | Journey line: the stops of the trip are drawn on a line, with the start and end stops in green and bus-change stops in yellow | Passenger → Route Search (below the table) |
| Orpyta Karmokar Aupy | Search with two bus changes, and a clear trip description (for example "A-458: Mirpur-10 → Shahbag, then A-309: Shahbag → Sadarghat") | Passenger → Route Search |
| Samiul Hasan | K-Means route group for every route, and the number of buses that pass each stop (hub count) | Passenger → Stop List, Admin → All Routes |

### Summary

| Member | Lab 7 + 8 | Lab 9 | Notebook / data | App part | Report | Slides | Major task |
|---|---|---|---|---|---|---|---|
| Sadia Ahmed | 6 programs | Problem 1 + Decision Log | Checkpoint 3 | Part 3 | 3 sections | 4 | Part 3 |
| Orpyta Karmokar Aupy | 5 programs | Problems 2 + 3 | Checkpoint 1 | Part 1 | 3 sections | 4 | Part 1 |
| Samiul Hasan | 5 programs | Problem 4 + ML Models | `prepare_app_data.py` + README | Part 2 | 3 sections | 4 | ML Models |

## Report and presentation

- `report/Final_Term_Report.pdf`: final report (7 pages)
- `report/Final_Presentation.pptx`: presentation slides
- `report/mid_term/Mid_Term_Report.pdf`: mid-term report
- `screenshots/`: app screenshots
