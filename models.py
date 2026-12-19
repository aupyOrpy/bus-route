# models.py
# BusRoute ar Feedback class. Shob constant (tuple) ekhane ek jaygay,
# tai teacher "minimum fare 15 koro" bolle shudhu ekhane change korlei hobe.

BUS_TYPES = ("Local", "Sitting", "AC")          # tuple
FARE_PER_KM, MIN_FARE = (2.70, 10)               # tuple unpacking
RATING_RANGE = (1, 5)                            # tuple (min, max)


class BusRoute:
    """Ekta bus route: code, naam, operator, type ar stop list."""

    def __init__(self, code, route_name, operator="", bus_type="Local", stops=None, cluster=""):
        self.code = code
        self.route_name = route_name
        self.operator = operator
        self.bus_type = bus_type
        # stops = list of dict: {"name": .., "name_bn": .., "km": ..}
        self.stops = stops if stops is not None else []
        # Checkpoint 3-er K-Means group: "regular" / "long" / "dense" (na thakle "")
        self.cluster = cluster

    def stop_names(self):
        return [s["name"] for s in self.stops]

    def has_stop(self, name):
        return name in self.stop_names()

    def get_km(self, name):
        for s in self.stops:
            if s["name"] == name:
                return float(s["km"])
        return None

    def stops_between(self, frm, to):
        """frm theke to porjonto stop-er naam, jei dike bus jabe shei kromey."""
        names = self.stop_names()
        i = names.index(frm)
        j = names.index(to)
        if i <= j:
            return names[i:j + 1]
        part = names[j:i + 1]
        part.reverse()           # ulta dike gele list ulte dei
        return part

    def count_stops(self, frm, to):
        names = self.stop_names()
        return abs(names.index(to) - names.index(frm))

    def distance(self, frm, to):
        return round(abs(self.get_km(to) - self.get_km(frm)), 2)

    def calculate_fare(self, frm, to, student=False):
        fare = max(MIN_FARE, round(self.distance(frm, to) * FARE_PER_KM))
        if student:
            fare = max(MIN_FARE, round(fare / 2))
        return fare

    def to_dict(self):
        return {
            "code": self.code,
            "route_name": self.route_name,
            "operator": self.operator,
            "bus_type": self.bus_type,
            "stops": self.stops,
            "cluster": self.cluster,
        }

    @staticmethod
    def from_dict(d):
        return BusRoute(d["code"], d["route_name"], d.get("operator", ""),
                        d.get("bus_type", "Local"), d.get("stops", []), d.get("cluster", ""))


class Feedback:
    """Passenger-er dewa ekta feedback."""

    def __init__(self, route_code, fare_rating, driver_rating, clean_rating,
                 frm, to, paid_fare, date):
        self.route_code = route_code
        self.fare_rating = fare_rating
        self.driver_rating = driver_rating
        self.clean_rating = clean_rating
        self.frm = frm
        self.to = to
        self.paid_fare = paid_fare
        self.date = date

    def average_rating(self):
        return round((self.fare_rating + self.driver_rating + self.clean_rating) / 3, 2)

    def overcharge(self, official):
        # 0 er beshi hole conductor beshi niyeche
        return self.paid_fare - official

    def to_dict(self):
        return {
            "route_code": self.route_code,
            "fare_rating": self.fare_rating,
            "driver_rating": self.driver_rating,
            "clean_rating": self.clean_rating,
            "from": self.frm,
            "to": self.to,
            "paid_fare": self.paid_fare,
            "date": self.date,
        }

    @staticmethod
    def from_dict(d):
        return Feedback(d["route_code"], d["fare_rating"], d["driver_rating"],
                        d["clean_rating"], d["from"], d["to"], d["paid_fare"], d["date"])
