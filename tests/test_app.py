# tests/test_app.py  (Final Part 3: edge case testing)
# Chalano:  python -m unittest discover tests -v
# Protita test ashol data-r ekta copy (temporary folder) use kore,
# tai test chalale data/ folder-er file bodlay na.

import json
import os
import shutil
import sys
import tempfile
import unittest

PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT)

import manager
import exporter
from manager import BusManager, hash_password
from analyzer import Analyzer


class BaseTest(unittest.TestCase):
    def setUp(self):
        # data folder copy kore manager-ke shei copy dekhai
        self.tmp = tempfile.mkdtemp()
        data = os.path.join(self.tmp, "data")
        shutil.copytree(os.path.join(PROJECT, "data"), data)
        self.old = (manager.DATA_DIR, manager.BUS_FILE, manager.FEEDBACK_FILE,
                    manager.ADMIN_FILE, manager.HISTORY_FILE, exporter.EXPORT_DIR)
        manager.DATA_DIR = data
        manager.BUS_FILE = os.path.join(data, "buses.json")
        manager.FEEDBACK_FILE = os.path.join(data, "feedback.json")
        manager.ADMIN_FILE = os.path.join(data, "admin.json")
        manager.HISTORY_FILE = os.path.join(data, "history.json")
        exporter.EXPORT_DIR = os.path.join(self.tmp, "exports")
        self.m = BusManager()
        self.a = Analyzer(self.m)

    def tearDown(self):
        (manager.DATA_DIR, manager.BUS_FILE, manager.FEEDBACK_FILE,
         manager.ADMIN_FILE, manager.HISTORY_FILE, exporter.EXPORT_DIR) = self.old
        shutil.rmtree(self.tmp)


class TestStopSearch(BaseTest):
    def test_exact_english(self):
        self.assertEqual(self.m.find_stop("Farmgate"), "Farmgate")

    def test_spaces_and_case(self):
        self.assertEqual(self.m.find_stop("mirpur 10"), "Mirpur-10")
        self.assertEqual(self.m.find_stop("  MIRPUR10 "), "Mirpur-10")

    def test_cleaned_names(self):
        # Checkpoint 2-er cleaning-er por purono banan-o kaj kore, ar direct bus pawa jay
        self.assertEqual(self.m.find_stop("Babubazar Bridge"), "Babu Bazar Bridge")
        self.assertTrue(len(self.m.search_route("Abdullahpur", "Babu Bazar Bridge")) > 0)

    def test_bangla(self):
        self.assertEqual(self.m.find_stop("মিরপুর-১২"), "Mirpur-12")

    def test_partial_one_match(self):
        self.assertEqual(self.m.find_stop("farm"), "Farmgate")

    def test_many_matches_error(self):
        with self.assertRaises(ValueError):
            self.m.find_stop("mirpur")

    def test_unknown_and_empty(self):
        with self.assertRaises(ValueError):
            self.m.find_stop("xyz123")
        with self.assertRaises(ValueError):
            self.m.find_stop("   ")

    def test_same_stop(self):
        with self.assertRaises(ValueError):
            self.m.search_route("Farmgate", "farmgate")


class TestRouteSearch(BaseTest):
    def test_direct_sorted_by_fare(self):
        res = self.m.search_route("Mirpur-10", "Farmgate")
        self.assertTrue(len(res) > 0)
        fares = [r["fare"] for r in res]
        self.assertEqual(fares, sorted(fares))

    def test_minimum_fare_and_student(self):
        route = list(self.m.routes.values())[0]
        a, b = route.stop_names()[0], route.stop_names()[1]
        self.assertGreaterEqual(route.calculate_fare(a, b), 10)       # minimum 10 taka
        self.assertGreaterEqual(route.calculate_fare(a, b, True), 10)

    def test_transfer(self):
        self.assertEqual(self.m.search_route("Mirpur-10", "Sadarghat"), [])
        res = self.m.search_transfer("Mirpur-10", "Sadarghat")
        self.assertTrue(0 < len(res) <= 10)
        for r in res:
            self.assertNotIn(r["change_at"], ("Mirpur-10", "Sadarghat"))
        fares = [r["fare"] for r in res]
        self.assertEqual(fares, sorted(fares))

    def test_recommend_transfer_penalty(self):
        direct = {"type": "direct", "code": "NO-RATING", "fare": 20, "stops": 4}
        transfer = {"type": "transfer", "codes": ("X1", "X2"), "code": "X1 → X2",
                    "fare": 20, "stops": 4}
        self.assertEqual(self.a.recommend_score(direct), 30.0)     # 20 + 4 + 6
        self.assertEqual(self.a.recommend_score(transfer), 40.0)   # + 10 bus change


class TestExtraFeatures(BaseTest):
    def test_two_bus_changes(self):
        # Uttara -> Sadarghat: direct-o nai, ekbar bodle-o nai, duibar bodle ache
        self.assertEqual(self.m.search_route("Uttara", "Sadarghat"), [])
        self.assertEqual(self.m.search_transfer("Uttara", "Sadarghat"), [])
        res = self.m.search_two_transfers("Uttara", "Sadarghat")
        self.assertTrue(0 < len(res) <= 10)
        self.assertEqual(len(res[0]["legs"]), 3)
        self.assertEqual(res[0]["legs"][0][1], "Uttara")
        self.assertEqual(res[0]["legs"][-1][2], "Sadarghat")
        fares = [r["fare"] for r in res]
        self.assertEqual(fares, sorted(fares))

    def test_leg_text(self):
        res = self.m.search_transfer("Mirpur-10", "Sadarghat")[0]
        self.assertIn("Mirpur-10 → " + res["change_at"], res["route_name"])
        self.assertIn(res["change_at"] + " → Sadarghat", res["route_name"])

    def test_journey_stops(self):
        direct = self.m.search_route("Mirpur-10", "Farmgate")[0]
        journey = self.m.journey_stops(direct)
        self.assertEqual(journey[0], ("Mirpur-10", "start"))
        self.assertEqual(journey[-1], ("Farmgate", "end"))
        transfer = self.m.search_transfer("Mirpur-10", "Sadarghat")[0]
        kinds = [k for name, k in self.m.journey_stops(transfer)]
        self.assertEqual(kinds.count("change"), 1)

    def test_stops_between_reverse(self):
        route = list(self.m.routes.values())[0]
        names = route.stop_names()
        self.assertEqual(route.stops_between(names[2], names[0]), [names[2], names[1], names[0]])

    def test_hub_count_and_groups(self):
        self.assertEqual(self.m.stop_route_count["Farmgate"], 32)
        groups = [r.cluster for r in self.m.routes.values()]
        self.assertEqual(groups.count(""), 0)                  # shob route-er group ache
        self.assertEqual(groups.count("dense"), 4)

    def test_update_keeps_group(self):
        route = list(self.m.routes.values())[0]
        old = route.cluster
        self.m.update_route(route.code, route.route_name, route.operator, route.bus_type, route.stops)
        self.assertEqual(self.m.routes[route.code].cluster, old)


class TestRouteCRUD(BaseTest):
    def stops(self, *pairs):
        return [{"name": n, "name_bn": "", "km": k} for n, k in pairs]

    def test_add_update_delete(self):
        self.m.add_route("T-1", "Test route", "", "Local", self.stops(("AA", 0), ("BB", 3)))
        self.assertIn("T-1", self.m.routes)
        self.m.update_route("T-1", "Test route 2", "", "AC", self.stops(("AA", 0), ("CC", 5)))
        self.assertEqual(self.m.routes["T-1"].bus_type, "AC")
        self.m.delete_route("T-1")
        self.assertNotIn("T-1", self.m.routes)

    def test_bad_routes(self):
        good = self.stops(("AA", 0), ("BB", 3))
        with self.assertRaises(ValueError):
            self.m.add_route("", "x", "", "Local", good)                  # code khali
        with self.assertRaises(ValueError):
            self.m.add_route("T-2", "x", "", "Rocket", good)              # vul bus type
        with self.assertRaises(ValueError):
            self.m.add_route("T-2", "x", "", "Local", good[:1])           # 1 ta stop
        with self.assertRaises(ValueError):
            self.m.add_route("T-2", "x", "", "Local", self.stops(("AA", 0), ("AA", 3)))   # duplicate
        with self.assertRaises(ValueError):
            self.m.add_route("T-2", "x", "", "Local", self.stops(("AA", -1), ("BB", 3)))  # negative km
        with self.assertRaises(ValueError):
            self.m.add_route("T-2", "x", "", "Local", self.stops(("AA", 5), ("BB", 3)))   # km kome
        code = list(self.m.routes)[0]
        with self.assertRaises(ValueError):
            self.m.add_route(code, "x", "", "Local", good)                # age theke ache
        with self.assertRaises(ValueError):
            self.m.update_route("NOPE", "x", "", "Local", good)
        with self.assertRaises(ValueError):
            self.m.delete_route("NOPE")


class TestFeedback(BaseTest):
    def route_and_stops(self):
        route = list(self.m.routes.values())[0]
        return route.code, route.stop_names()[0], route.stop_names()[-1]

    def test_overcharge(self):
        code, a, b = self.route_and_stops()
        official, over = self.m.add_feedback(code, 4, 4, 4, a, b, 500)
        self.assertEqual(over, 500 - official)

    def test_bad_feedback(self):
        code, a, b = self.route_and_stops()
        bad = [(code, 9, 4, 4, a, b, 30),          # rating 1-5 er baire
               (code, "x", 4, 4, a, b, 30),        # rating number na
               (code, 4, 4, 4, a, b, "abc"),       # taka number na
               (code, 4, 4, 4, a, b, -5),          # negative taka
               (code, 4, 4, 4, a, b, "nan"),       # nan
               (code, 4, 4, 4, a, b, 5000),        # 1000-er beshi
               (code, 4, 4, 4, a, a, 30),          # same stop
               (code, 4, 4, 4, a, "Not A Stop", 30),   # route-e nai (age crash korto)
               ("NOPE", 4, 4, 4, a, b, 30)]        # route nai
        for args in bad:
            with self.assertRaises(ValueError, msg=str(args)):
                self.m.add_feedback(*args)


class TestFilesAndHistory(BaseTest):
    def test_history_save_and_clear(self):
        before = len(self.m.history)
        self.m.save_history_entry("Farmgate", "Gabtoli", 3, "direct")
        self.assertEqual(len(BusManager().history), before + 1)   # file-e save hoyeche
        self.m.clear_history()
        self.assertEqual(BusManager().history, [])

    def test_corrupted_and_wrong_files(self):
        with open(manager.HISTORY_FILE, "w") as f:
            f.write("{ this is broken json")
        with open(manager.FEEDBACK_FILE, "w") as f:
            json.dump({"not": "a list"}, f)
        m = BusManager()                     # crash korbe na
        self.assertEqual(m.history, [])
        self.assertEqual(m.feedbacks, [])

    def test_missing_files(self):
        os.remove(manager.HISTORY_FILE)
        os.remove(manager.BUS_FILE)
        m = BusManager()
        self.assertEqual(m.routes, {})
        self.assertEqual(m.history, [])


class TestPassword(BaseTest):
    def test_login_hash(self):
        self.assertTrue(self.m.check_login("admin", "admin123"))
        self.assertFalse(self.m.check_login("admin", "wrong"))
        self.assertFalse(self.m.check_login("boss", "admin123"))
        with open(manager.ADMIN_FILE) as f:
            self.assertNotIn("admin123", f.read())   # ashol password file-e nai

    def test_old_plain_file_is_upgraded(self):
        with open(manager.ADMIN_FILE, "w") as f:
            json.dump({"username": "admin", "password": "admin123"}, f)
        self.assertTrue(self.m.check_login("admin", "admin123"))
        with open(manager.ADMIN_FILE) as f:
            data = json.load(f)
        self.assertEqual(data["password_hash"], hash_password("admin123"))
        self.assertNotIn("password", data)

    def test_change_password(self):
        bad = [("wrong", "newpass1", "newpass1"),       # purono password vul
               ("admin123", "abc", "abc"),              # 6-er kom
               ("admin123", "newpass1", "newpass2"),    # confirm mile na
               ("admin123", "admin123", "admin123"),    # ek-i password
               ("", "newpass1", "newpass1")]            # khali
        for old, new, confirm in bad:
            with self.assertRaises(ValueError):
                self.m.change_password("admin", old, new, confirm)
        self.m.change_password("admin", "admin123", "newpass1", "newpass1")
        self.assertTrue(self.m.check_login("admin", "newpass1"))
        self.assertFalse(self.m.check_login("admin", "admin123"))


class TestAnalysis(BaseTest):
    def test_full_stats(self):
        s = self.a.full_stats([2, 4, 4, 4, 5, 5, 7, 9])
        self.assertEqual(s["mean"], 5.0)
        self.assertEqual(s["std"], 2.0)
        self.assertEqual(s["var"], 4.0)
        self.assertIsNone(self.a.full_stats([]))

    def test_correlation(self):
        self.assertEqual(self.a.correlation([1, 2, 3], [2, 4, 6]), 1.0)
        self.assertEqual(self.a.correlation([1, 2, 3], [6, 4, 2]), -1.0)
        self.assertIsNone(self.a.correlation([1], [1]))           # 2-er kom data
        self.assertIsNone(self.a.correlation([1, 2], [3, 3]))     # std = 0

    def test_empty_data_does_not_crash(self):
        self.m.feedbacks = []
        self.m.history = []
        self.assertIsNone(self.a.overcharge_stats())
        self.assertEqual(self.a.overcharge_trend(), [])
        self.assertIsNone(self.a.trend_direction()[0])
        self.assertEqual(self.a.demand_gap(), [])
        self.assertIn("=====", self.a.advanced_report_text())

    def test_demand_gap(self):
        self.m.history = [
            {"from": "A", "to": "B", "kind": "none"},
            {"from": "A", "to": "B", "kind": "none"},
            {"from": "C", "to": "D", "kind": "transfer"},
            {"from": "E", "to": "F", "kind": "direct"},    # direct, tai gap na
        ]
        gaps = self.a.demand_gap()
        self.assertEqual(gaps[0], ("A", "B", 2, "none"))
        self.assertEqual(len(gaps), 2)
        self.assertEqual(self.a.top_searched_stops(1), [("A", 2)])


class TestExport(BaseTest):
    def test_export_all(self):
        paths = exporter.export_all(self.m, self.a)
        for p in paths:
            self.assertTrue(os.path.exists(p), p)
        with open(os.path.join(exporter.EXPORT_DIR, "routes.csv"), encoding="utf-8-sig") as f:
            lines = f.read().splitlines()
        self.assertEqual(lines[0].split(",")[0], "Code")
        self.assertEqual(len(lines), len(self.m.routes) + 1)      # header + protita route


if __name__ == "__main__":
    unittest.main()
