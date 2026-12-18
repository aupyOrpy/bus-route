# exporter.py  (Final Part 3)
# Data-ke CSV file-e export kore (Excel-e khola jay). Shob file "exports" folder-e jay.
# csv module Python-er standard library, alada install lage na.

import csv
import os

EXPORT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "exports")


def write_csv(filename, header, rows):
    """Ekta CSV file lekhe, file-er full path return kore.
    utf-8-sig dile Excel-e Bangla lekha thik dekhay."""
    os.makedirs(EXPORT_DIR, exist_ok=True)
    path = os.path.join(EXPORT_DIR, filename)
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        for row in rows:
            writer.writerow(row)
    return path


def export_routes(manager):
    """Shob route: code, naam, operator, type, stop shonkha, prothom/shesh stop, mot km."""
    rows = []
    for r in manager.routes.values():
        first = r.stops[0]["name"] if len(r.stops) > 0 else ""
        last = r.stops[-1]["name"] if len(r.stops) > 0 else ""
        total_km = r.stops[-1]["km"] if len(r.stops) > 0 else 0
        rows.append([r.code, r.route_name, r.operator, r.bus_type, len(r.stops),
                     first, last, total_km])
    header = ["Code", "Route Name", "Operator", "Bus Type", "Total Stops",
              "First Stop", "Last Stop", "Total Km"]
    return write_csv("routes.csv", header, rows)


def export_feedback(manager):
    """Shob feedback, official bhara ar overcharge shoho."""
    rows = []
    for f in manager.feedbacks:
        route = manager.routes.get(f.route_code)
        if route and route.has_stop(f.frm) and route.has_stop(f.to):
            official = route.calculate_fare(f.frm, f.to)
            over = f.overcharge(official)
        else:
            official = ""      # route delete hoye gele official bhara jana nai
            over = ""
        rows.append([f.date, f.route_code, f.frm, f.to, f.fare_rating, f.driver_rating,
                     f.clean_rating, f.average_rating(), f.paid_fare, official, over])
    header = ["Date", "Route", "From", "To", "Fare Rating", "Driver Rating",
              "Cleanliness Rating", "Average Rating", "Paid (Tk)", "Official (Tk)",
              "Overcharge (Tk)"]
    return write_csv("feedback.csv", header, rows)


def export_history(manager):
    """Search history."""
    rows = []
    for h in manager.history:
        rows.append([h.get("date", ""), h.get("time", ""), h.get("from", ""),
                     h.get("to", ""), h.get("results", 0), h.get("kind", "")])
    header = ["Date", "Time", "From", "To", "Results", "Kind"]
    return write_csv("search_history.csv", header, rows)


def export_statistics(analyzer):
    """Main statistics ekta table-e: Metric, Value."""
    rows = [["Total routes", len(analyzer.manager.routes)],
            ["Total stops", len(analyzer.manager.all_stops)],
            ["Total feedback", len(analyzer.manager.feedbacks)],
            ["Total searches", len(analyzer.manager.history)]]

    oc = analyzer.overcharge_stats()
    if oc:
        for key in ("mean", "median", "std", "var", "min", "max"):
            rows.append(["Overcharge " + key + " (Tk)", oc[key]])
        rows.append(["Overcharged trips (%)", oc["percent"]])

    rs = analyzer.rating_stats()
    for cat in ("fare", "driver", "clean"):
        if rs[cat]:
            rows.append([cat.capitalize() + " rating mean", rs[cat]["mean"]])
            rows.append([cat.capitalize() + " rating std", rs[cat]["std"]])

    c = analyzer.correlations()
    rows.append(["Correlation: fare rating vs overcharge", c["fare_vs_over"]])
    rows.append(["Correlation: driver vs cleanliness rating", c["driver_vs_clean"]])
    slope, label = analyzer.trend_direction()
    rows.append(["Overcharge trend (Tk per day)", slope])
    return write_csv("statistics.csv", ["Metric", "Value"], rows)


def export_report_text(analyzer):
    """Mid-er report + Final-er advanced report ekta .txt file-e."""
    os.makedirs(EXPORT_DIR, exist_ok=True)
    path = os.path.join(EXPORT_DIR, "analysis_report.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write(analyzer.report_text())
        f.write("\n\n")
        f.write(analyzer.advanced_report_text())
    return path


def export_charts(analyzer):
    """Shob chart PNG file hishebe save kore. matplotlib na thakle khali list."""
    try:
        import charts
    except ImportError:
        return []
    os.makedirs(EXPORT_DIR, exist_ok=True)
    paths = []
    for name in charts.CHART_NAMES:
        path = os.path.join(EXPORT_DIR, "chart_" + name + ".png")
        charts.make_chart(name, analyzer).savefig(path)
        paths.append(path)
    return paths


def export_all(manager, analyzer):
    """Ek click-e shob export. Return: toiri hoa file-er list."""
    paths = [export_routes(manager), export_feedback(manager), export_history(manager),
             export_statistics(analyzer), export_report_text(analyzer)]
    for p in export_charts(analyzer):
        paths.append(p)
    return paths
