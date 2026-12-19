# manager.py
# BusManager: data load/save (json), route CRUD, search ar feedback.
# Final Part 3: password hash (hashlib), password change, aro validation.

import hashlib
import json
import os
from datetime import date, datetime

from models import BusRoute, Feedback, BUS_TYPES, RATING_RANGE
from i18n import t

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
BUS_FILE = os.path.join(DATA_DIR, "buses.json")
FEEDBACK_FILE = os.path.join(DATA_DIR, "feedback.json")
ADMIN_FILE = os.path.join(DATA_DIR, "admin.json")
SETTINGS_FILE = os.path.join(DATA_DIR, "settings.json")
HISTORY_FILE = os.path.join(DATA_DIR, "history.json")


def read_json(path, default):
    """File na thakle ba nosto hole crash na kore default return kore."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        print("File not found:", path, "-> starting with empty data")
        return default
    except json.JSONDecodeError:
        print("File is corrupted:", path, "-> starting with empty data")
        return default


def write_json(path, data):
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def read_json_list(path):
    """read_json-er moto, kintu file-e list na thakle khali list dey."""
    data = read_json(path, [])
    if not isinstance(data, list):
        print("Wrong format (list expected):", path, "-> starting with empty data")
        return []
    return data


def hash_password(password):
    """Password-ke SHA-256 hash-e bodlay. File-e ashol password rakha hoy na."""
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


class BusManager:
    def __init__(self):
        self.routes = {}        # dictionary: {code: BusRoute}
        self.feedbacks = []     # list of Feedback
        self.all_stops = set()  # set: shob unique stop naam
        self.bn_to_en = {}      # dictionary: {bangla naam: english naam}
        self.history = []       # list: search history (dict)
        self.load_data()

    # ---------- File handling ----------
    def load_data(self):
        for d in read_json_list(BUS_FILE):
            try:
                route = BusRoute.from_dict(d)
            except (KeyError, TypeError, AttributeError):
                print("Skipping a broken route entry:", d)   # ekta kharap entry-r jonno crash na
                continue
            self.routes[route.code] = route
        for d in read_json_list(FEEDBACK_FILE):
            try:
                self.feedbacks.append(Feedback.from_dict(d))
            except (KeyError, TypeError, AttributeError):
                print("Skipping a broken feedback entry:", d)
        self.history = read_json_list(HISTORY_FILE)   # file-e list na thakle khali list
        self.refresh_stops()

    def save_data(self):
        write_json(BUS_FILE, [r.to_dict() for r in self.routes.values()])
        write_json(FEEDBACK_FILE, [f.to_dict() for f in self.feedbacks])

    def refresh_stops(self):
        self.all_stops = set()
        self.bn_to_en = {}
        self.stop_route_count = {}   # {stop: koyta bus ei stop diye jay} (hub)
        for route in self.routes.values():
            for name in set(route.stop_names()):
                self.stop_route_count[name] = self.stop_route_count.get(name, 0) + 1
            for s in route.stops:
                self.all_stops.add(s["name"])
                # Bangla naam thakle dictionary-te rakhi (Bangla diye search korar jonno)
                if s.get("name_bn", "") != "":
                    self.bn_to_en[s["name_bn"]] = s["name"]

    # ---------- Admin login + password (Final Part 3) ----------
    def read_admin(self):
        default = {"username": "admin", "password_hash": hash_password("admin123")}
        admin = read_json(ADMIN_FILE, default)
        if not isinstance(admin, dict):
            return default
        return admin

    def check_login(self, username, password):
        """Login thik kina. Password-er hash mile kina dekhe."""
        admin = self.read_admin()
        if username != admin.get("username"):
            return False
        if "password_hash" in admin:
            return hash_password(password) == admin["password_hash"]
        # purono file-e plain password thakle: mile gele hash kore save kori
        if password == admin.get("password"):
            write_json(ADMIN_FILE, {"username": username, "password_hash": hash_password(password)})
            return True
        return False

    def change_password(self, username, old, new, confirm):
        """Admin password bodlay. Vul hole ValueError."""
        if old == "" or new == "" or confirm == "":
            raise ValueError(t("err_empty"))
        if not self.check_login(username, old):
            raise ValueError(t("err_old_password"))
        if len(new) < 6:
            raise ValueError(t("err_short_password"))
        if new != confirm:
            raise ValueError(t("err_password_match"))
        if new == old:
            raise ValueError(t("err_same_password"))
        write_json(ADMIN_FILE, {"username": username, "password_hash": hash_password(new)})

    # ---------- Route CRUD ----------
    def validate_route(self, code, route_name, bus_type, stops):
        if code == "" or route_name == "":
            raise ValueError(t("err_empty"))
        if bus_type not in BUS_TYPES:
            raise ValueError(t("err_bus_type", types=", ".join(BUS_TYPES)))
        if len(stops) < 2:
            raise ValueError(t("err_min_stops"))
        # Final Part 3: stop list check (ek-i stop duibar na, km negative na, km kombe na)
        names = set()
        last_km = -1
        for s in stops:
            if s["name"] == "":
                raise ValueError(t("err_empty"))
            if s["name"] in names:
                raise ValueError(t("err_dup_stop", name=s["name"]))
            names.add(s["name"])
            if s["km"] < 0:
                raise ValueError(t("err_negative_km", name=s["name"]))
            if s["km"] < last_km:
                raise ValueError(t("err_km_order", name=s["name"]))
            last_km = s["km"]

    def add_route(self, code, route_name, operator, bus_type, stops):
        self.validate_route(code, route_name, bus_type, stops)
        if code in set(self.routes.keys()):
            raise ValueError(t("err_route_exists", code=code))
        self.routes[code] = BusRoute(code, route_name, operator, bus_type, stops)
        self.refresh_stops()
        self.save_data()

    def update_route(self, code, route_name, operator, bus_type, stops):
        if code not in self.routes:
            raise ValueError(t("err_no_bus_code", code=code))
        self.validate_route(code, route_name, bus_type, stops)
        old_group = self.routes[code].cluster        # update-e K-Means group hariye na jay
        self.routes[code] = BusRoute(code, route_name, operator, bus_type, stops, old_group)
        self.refresh_stops()
        self.save_data()

    def delete_route(self, code):
        if code not in self.routes:
            raise ValueError(t("err_no_bus_code", code=code))
        del self.routes[code]
        self.refresh_stops()
        self.save_data()

    # ---------- Smart stop search ----------
    def clean_name(self, text):
        """Choto haater kore, space ar "-" baad dey: "Mirpur-10" -> "mirpur10"."""
        return text.lower().replace(" ", "").replace("-", "")

    def find_stop(self, text):
        """User ja likheche (English / Bangla / ordhek) take ashol stop naam-e bodlay."""
        text = text.strip()
        if text == "":
            raise ValueError(t("err_empty"))

        # a) English naam hubohu mile gele
        if text in self.all_stops:
            return text

        # b) Bangla naam hubohu mile gele
        if text in self.bn_to_en:
            return self.bn_to_en[text]

        # c) space, "-" ar boro/choto haat baad diye mile kina
        typed = self.clean_name(text)
        for name in sorted(self.all_stops):
            if self.clean_name(name) == typed:
                return name

        # d) ordhek naam: likha text stop naam-er bhitore ache kina
        matches = []
        for name in sorted(self.all_stops):
            if typed in self.clean_name(name):
                matches.append(name)
        for bn, en in self.bn_to_en.items():
            if text in bn and en not in matches:
                matches.append(en)

        if len(matches) == 1:
            return matches[0]
        elif len(matches) > 1:
            # onek gula mile gele prothom 5 ta suggestion dekhai
            raise ValueError(t("err_many_stops", text=text, names=", ".join(matches[:5])))
        else:
            raise ValueError(t("err_unknown_stop"))

    # ---------- Search ----------
    def search_route(self, frm, to, student=False):
        if frm.strip() == "" or to.strip() == "":
            raise ValueError(t("err_empty"))
        frm = self.find_stop(frm)
        to = self.find_stop(to)
        if frm == to:
            raise ValueError(t("err_same_stop"))
        results = []
        for route in self.routes.values():
            if route.has_stop(frm) and route.has_stop(to):
                results.append({
                    "type": "direct",
                    "code": route.code,
                    "route_name": route.route_name,
                    "operator": route.operator,
                    "stops": route.count_stops(frm, to),
                    "distance": route.distance(frm, to),
                    "fare": route.calculate_fare(frm, to, student),
                    "change_at": "-",
                    "legs": [(route.code, frm, to)],   # ekta bus-ei puro jatra
                })
        results.sort(key=lambda r: r["fare"])   # default: kom bhara age
        return results

    def search_transfer(self, frm, to, student=False):
        """Direct bus na thakle ekbar bus change kore jaoar upay khuje."""
        frm = self.find_stop(frm)
        to = self.find_stop(to)
        best = {}   # dictionary: {(A code, B code): shobcheye kom bhara-r option}
        for a in self.routes.values():
            if not a.has_stop(frm):
                continue
            for b in self.routes.values():
                if b.code == a.code or not b.has_stop(to):
                    continue
                # A ar B duitatei ache emon stop (set intersection)
                common = set(a.stop_names()) & set(b.stop_names())
                common.discard(frm)
                common.discard(to)
                for x in common:
                    fare = a.calculate_fare(frm, x, student) + b.calculate_fare(x, to, student)
                    key = (a.code, b.code)   # tuple key
                    # ei (A, B) jora-r jonno age kom bhara-r option na thakle rakhi
                    if key not in best or fare < best[key]["fare"]:
                        best[key] = {
                            "type": "transfer",
                            "code": a.code + " → " + b.code,
                            "codes": key,
                            "route_name": self.legs_text([(a.code, frm, x), (b.code, x, to)]),
                            "legs": [(a.code, frm, x), (b.code, x, to)],
                            "change_at": x,
                            "stops": a.count_stops(frm, x) + b.count_stops(x, to),
                            "distance": round(a.distance(frm, x) + b.distance(x, to), 2),
                            "fare": fare,
                        }
        results = list(best.values())
        results.sort(key=lambda r: r["fare"])   # kom bhara age
        return results[:10]                     # shudhu prothom 10 ta

    def search_two_transfers(self, frm, to, student=False):
        """Ekbar bodle-o na gele, duibar bus change kore jaoar upay (A -> B -> C)."""
        frm = self.find_stop(frm)
        to = self.find_stop(to)
        best = {}   # {(A, B, C): shobcheye kom bhara-r option}
        for a in self.routes.values():
            if not a.has_stop(frm):
                continue
            for c in self.routes.values():
                if c.code == a.code or not c.has_stop(to):
                    continue
                for b in self.routes.values():
                    if b.code == a.code or b.code == c.code:
                        continue
                    # A-B-r common stop (x) ar B-C-r common stop (y)
                    first = set(a.stop_names()) & set(b.stop_names())
                    second = set(b.stop_names()) & set(c.stop_names())
                    for x in first:
                        for y in second:
                            if x == y or x in (frm, to) or y in (frm, to):
                                continue
                            fare = (a.calculate_fare(frm, x, student) + b.calculate_fare(x, y, student)
                                    + c.calculate_fare(y, to, student))
                            key = (a.code, b.code, c.code)
                            if key not in best or fare < best[key]["fare"]:
                                legs = [(a.code, frm, x), (b.code, x, y), (c.code, y, to)]
                                best[key] = {
                                    "type": "transfer2",
                                    "code": a.code + " → " + b.code + " → " + c.code,
                                    "codes": key,
                                    "route_name": self.legs_text(legs),
                                    "legs": legs,
                                    "change_at": x + ", " + y,
                                    "stops": (a.count_stops(frm, x) + b.count_stops(x, y)
                                              + c.count_stops(y, to)),
                                    "distance": round(a.distance(frm, x) + b.distance(x, y)
                                                      + c.distance(y, to), 2),
                                    "fare": fare,
                                }
        results = list(best.values())
        results.sort(key=lambda r: r["fare"])
        return results[:10]

    def legs_text(self, legs):
        """[(code, from, to), ...] theke shohoj lekha, jemon:
        A-458: Mirpur-10 → Shahbag, then A-309: Shahbag → Sadarghat"""
        parts = []
        for code, a, b in legs:
            parts.append(code + ": " + a + " → " + b)
        return (", " + t("then") + " ").join(parts)

    def journey_stops(self, result):
        """Ekta search result-er puro jatrar stop list, chobi akar jonno.
        Return: [(stop, kind), ...]  kind = start / stop / change / end"""
        journey = []
        legs = result.get("legs", [])
        for i, (code, a, b) in enumerate(legs):
            route = self.routes.get(code)
            if route is None or not route.has_stop(a) or not route.has_stop(b):
                return []
            names = route.stops_between(a, b)
            if i > 0:
                names = names[1:]          # change stop duibar na dekhai
            for name in names:
                journey.append([name, "stop"])
        if len(journey) == 0:
            return []
        journey[0][1] = "start"
        journey[-1][1] = "end"
        for code, a, b in legs[1:]:        # protita notun leg-er shuru = change stop
            for item in journey:
                if item[0] == a and item[1] == "stop":
                    item[1] = "change"
        result_list = []
        for name, kind in journey:
            result_list.append((name, kind))
        return result_list

    # ---------- Search history ----------
    def save_history_entry(self, frm, to, result_count, kind):
        """Protita search history.json-e save kore. kind: direct / transfer / none."""
        entry = {
            "from": frm,
            "to": to,
            "date": date.today().isoformat(),
            "time": datetime.now().strftime("%H:%M"),
            "results": result_count,
            "kind": kind,
        }
        self.history.append(entry)
        write_json(HISTORY_FILE, self.history)

    def clear_history(self):
        self.history = []
        write_json(HISTORY_FILE, self.history)

    # ---------- Feedback ----------
    def add_feedback(self, route_code, fare_r, driver_r, clean_r, frm, to, paid):
        """Validation kore feedback save kore. Return: (official fare, overcharge)."""
        if route_code not in self.routes:
            raise ValueError(t("err_no_bus"))
        if frm == "" or to == "":
            raise ValueError(t("err_empty"))
        if frm == to:
            raise ValueError(t("err_same_stop"))
        route = self.routes[route_code]
        if not route.has_stop(frm) or not route.has_stop(to):
            raise ValueError(t("err_stop_not_on_route"))   # Final Part 3: crash bondho

        low, high = RATING_RANGE
        try:
            ratings = [int(fare_r), int(driver_r), int(clean_r)]
        except ValueError:
            raise ValueError(t("err_rating", low=low, high=high))
        for r in ratings:
            if r < low or r > high:
                raise ValueError(t("err_rating", low=low, high=high))

        try:
            paid = float(paid)
        except ValueError:
            raise ValueError(t("err_amount"))
        # 0 theke 1000 taka-r moddhe na hole vul (nan / inf / negative o dhore)
        if not (0 < paid <= 1000):
            raise ValueError(t("err_amount"))

        official = route.calculate_fare(frm, to)
        fb = Feedback(route_code, ratings[0], ratings[1], ratings[2],
                      frm, to, paid, date.today().isoformat())
        self.feedbacks.append(fb)
        self.save_data()
        return official, fb.overcharge(official)
