# analyzer.py
# NumPy diye feedback-er statistics (average rating, overcharge, top route).

import numpy as np

from i18n import t


class Analyzer:
    def __init__(self, manager):
        self.manager = manager

    def route_avg_rating(self, code):
        """Ekta route-er protita category-r average. Feedback na thakle None."""
        fbs = [f for f in self.manager.feedbacks if f.route_code == code]
        if len(fbs) == 0:
            return None
        fare = np.array([f.fare_rating for f in fbs])
        driver = np.array([f.driver_rating for f in fbs])
        clean = np.array([f.clean_rating for f in fbs])
        return {
            "fare": float(np.round(np.mean(fare), 2)),
            "driver": float(np.round(np.mean(driver), 2)),
            "clean": float(np.round(np.mean(clean), 2)),
            "overall": float(np.round(np.mean([fare, driver, clean]), 2)),
            "count": len(fbs),
        }

    def rating_label(self, rating):
        """Rating number theke shohoj kotha (if / elif / else)."""
        if rating >= 4:
            return t("rating_good")
        elif rating >= 3:
            return t("rating_average")
        else:
            return t("rating_poor")

    def recommend_score(self, result):
        """Search result-er score. Score jot kom, route toto bhalo."""
        # transfer hole duita route-er code, direct hole ekta
        if result.get("type") in ("transfer", "transfer2"):
            codes = result["codes"]
        else:
            codes = (result["code"],)

        ratings = []
        for code in codes:
            avg = self.route_avg_rating(code)
            if avg:
                ratings.append(avg["overall"])

        if len(ratings) > 0:
            rating_penalty = (5 - np.mean(ratings)) * 3   # rating kom hole penalty beshi
        else:
            rating_penalty = 6                            # feedback nai: majhamajhi

        score = result["fare"] + result["stops"] * 1 + rating_penalty
        if result.get("type") == "transfer":
            score = score + 10                            # bus change korar jhamela
        elif result.get("type") == "transfer2":
            score = score + 20                            # duibar bus change
        return round(float(score), 2)

    def overcharge_list(self):
        """Protita feedback-er overcharge (paid - official) list."""
        values = []
        for f in self.manager.feedbacks:
            route = self.manager.routes.get(f.route_code)
            if route and route.has_stop(f.frm) and route.has_stop(f.to):
                values.append(f.overcharge(route.calculate_fare(f.frm, f.to)))
        return values

    def overcharge_summary(self):
        values = np.array(self.overcharge_list())
        if len(values) == 0:
            return None
        return {
            "avg": float(np.round(np.mean(values), 2)),
            "median": float(np.median(values)),
            "max": float(np.max(values)),
            "min": float(np.min(values)),
            "overcharged": int(np.sum(values > 0)),
            "total": len(values),
        }

    def top_routes(self, n=5):
        """Overall rating onujayi best n ta route: [(code, rating), ...]"""
        rated = []
        for code in set(f.route_code for f in self.manager.feedbacks):
            avg = self.route_avg_rating(code)
            if avg:
                rated.append((code, avg["overall"]))
        rated.sort(key=lambda x: x[1], reverse=True)
        return rated[:n]

    def report_text(self):
        lines = [t("rep_title"), ""]
        lines.append(t("rep_routes", n=len(self.manager.routes)))
        lines.append(t("rep_stops", n=len(self.manager.all_stops)))
        lines.append(t("rep_feedback", n=len(self.manager.feedbacks)))
        lines.append("")

        oc = self.overcharge_summary()
        lines.append(t("rep_oc_head"))
        if oc:
            lines.append(t("rep_oc_avg", v=oc["avg"]))
            lines.append(t("rep_oc_median", v=oc["median"]))
            lines.append(t("rep_oc_max", v=oc["max"]))
            lines.append(t("rep_oc_count", n=oc["overcharged"], total=oc["total"]))
        else:
            lines.append(t("rep_no_feedback"))
        lines.append("")

        top = self.top_routes(5)
        lines.append(t("rep_top_head"))
        for i, (code, rating) in enumerate(top, 1):
            name = self.manager.routes[code].route_name if code in self.manager.routes else ""
            lines.append(f"{i}. {code}  {rating}/5 ({self.rating_label(rating)})  {name}")
        if top:
            ratings = np.array([r for _, r in top])
            worst = self.top_routes(len(self.manager.routes))[-1]
            lines.append("")
            lines.append(t("rep_best", code=top[0][0], v=np.max(ratings)))
            lines.append(t("rep_worst", code=worst[0], v=worst[1]))
        lines.append("")

        lines.append(t("rep_avg_head"))
        for code in sorted(set(f.route_code for f in self.manager.feedbacks)):
            a = self.route_avg_rating(code)
            lines.append(t("rep_avg_row", code=code, fare=a["fare"], driver=a["driver"],
                                  clean=a["clean"], n=a["count"]))
        return "\n".join(lines)

    # ==================== Final Part 2: Advanced Analysis ====================
    def full_stats(self, values):
        """Ekta number list-er shob statistics (NumPy). Khali hole None."""
        if len(values) == 0:
            return None
        arr = np.array(values, dtype=float)
        return {
            "count": len(arr),
            "mean": round(float(np.mean(arr)), 2),
            "median": round(float(np.median(arr)), 2),
            "std": round(float(np.std(arr)), 2),     # standard deviation (choriye thaka)
            "var": round(float(np.var(arr)), 2),     # variance = std * std
            "min": round(float(np.min(arr)), 2),
            "max": round(float(np.max(arr)), 2),
        }

    def rating_stats(self):
        """3 ta category-r (fare / driver / clean) alada statistics."""
        fare, driver, clean = [], [], []
        for f in self.manager.feedbacks:
            fare.append(f.fare_rating)
            driver.append(f.driver_rating)
            clean.append(f.clean_rating)
        return {
            "fare": self.full_stats(fare),
            "driver": self.full_stats(driver),
            "clean": self.full_stats(clean),
        }

    def overcharge_stats(self):
        """Overcharge-er full statistics + koto percent trip-e beshi neya hoyeche."""
        values = self.overcharge_list()
        stats = self.full_stats(values)
        if stats is None:
            return None
        over = 0
        for v in values:
            if v > 0:
                over = over + 1
        stats["overcharged"] = over
        stats["percent"] = round(over * 100 / len(values), 1)
        return stats

    def correlation(self, x, y):
        """Duita list-er correlation (-1 theke +1). Hishab na gele None."""
        if len(x) < 2 or len(x) != len(y):
            return None
        # shob value same hole (std = 0) correlation ber kora jay na
        if np.std(x) == 0 or np.std(y) == 0:
            return None
        r = np.corrcoef(x, y)[0][1]
        return round(float(r), 2)

    def correlation_label(self, r):
        """Correlation number theke shohoj kotha (if / elif / else)."""
        if r is None:
            return t("corr_none")
        elif r <= -0.5:
            return t("corr_strong_neg")
        elif r <= -0.2:
            return t("corr_weak_neg")
        elif r < 0.2:
            return t("corr_no")
        elif r < 0.5:
            return t("corr_weak_pos")
        else:
            return t("corr_strong_pos")

    def correlations(self):
        """Fare rating vs overcharge, ar driver rating vs cleanliness rating."""
        fare_r, over, driver_r, clean_r = [], [], [], []
        for f in self.manager.feedbacks:
            driver_r.append(f.driver_rating)
            clean_r.append(f.clean_rating)
            route = self.manager.routes.get(f.route_code)
            if route and route.has_stop(f.frm) and route.has_stop(f.to):
                fare_r.append(f.fare_rating)
                over.append(f.overcharge(route.calculate_fare(f.frm, f.to)))
        return {
            "fare_vs_over": self.correlation(fare_r, over),
            "driver_vs_clean": self.correlation(driver_r, clean_r),
        }

    def overcharge_trend(self):
        """Tarikh onujayi average overcharge: [(date, avg, koyta feedback), ...]"""
        by_date = {}   # dictionary: {date: [overcharge, ...]}
        for f in self.manager.feedbacks:
            route = self.manager.routes.get(f.route_code)
            if route and route.has_stop(f.frm) and route.has_stop(f.to):
                over = f.overcharge(route.calculate_fare(f.frm, f.to))
                if f.date not in by_date:
                    by_date[f.date] = []
                by_date[f.date].append(over)
        trend = []
        for d in sorted(by_date):
            trend.append((d, round(float(np.mean(by_date[d])), 2), len(by_date[d])))
        return trend

    def trend_direction(self):
        """Best-fit line (np.polyfit)-er dhal dekhe: bartese / kome jacche / ek-i."""
        trend = self.overcharge_trend()
        if len(trend) < 2:
            return None, t("trend_not_enough")
        x = np.arange(len(trend))              # 0, 1, 2, ... (din-er number)
        y = np.array([avg for _, avg, _ in trend])
        slope = float(np.polyfit(x, y, 1)[0])  # protidin koto taka bare/kome
        if slope > 0.1:
            label = t("trend_up")
        elif slope < -0.1:
            label = t("trend_down")
        else:
            label = t("trend_flat")
        return round(slope, 2), label

    def history_summary(self):
        """History-te mot koyta search, koyta direct / transfer / pawa jayni."""
        summary = {"total": 0, "direct": 0, "transfer": 0, "none": 0}
        for h in self.manager.history:
            summary["total"] = summary["total"] + 1
            kind = h.get("kind", "none")
            if kind in summary:
                summary[kind] = summary[kind] + 1
        return summary

    def top_searched_stops(self, n=5):
        """Shobcheye beshi search kora stop: [(stop, koybar), ...]"""
        count = {}
        for h in self.manager.history:
            for stop in (h.get("from", ""), h.get("to", "")):
                if stop != "":
                    count[stop] = count.get(stop, 0) + 1
        items = list(count.items())
        items.sort(key=lambda x: x[1], reverse=True)
        return items[:n]

    def demand_gap(self, n=10):
        """Jei From -> To jora manush khoje kintu direct bus nai.
        Return: [(from, to, koybar khujeche, shesh result kind), ...]"""
        count = {}       # {(from, to): koybar}
        last_kind = {}   # {(from, to): "transfer" / "none"}
        for h in self.manager.history:
            kind = h.get("kind", "none")
            if kind == "direct":
                continue                    # direct bus ache, gap na
            key = (h.get("from", ""), h.get("to", ""))   # tuple key
            count[key] = count.get(key, 0) + 1
            last_kind[key] = kind
        gaps = []
        for key in count:
            gaps.append((key[0], key[1], count[key], last_kind[key]))
        gaps.sort(key=lambda g: g[2], reverse=True)
        return gaps[:n]

    def advanced_report_text(self):
        """Final Part 2-er report: full statistics, correlation, trend, demand gap."""
        lines = [t("adv_title"), ""]

        oc = self.overcharge_stats()
        lines.append(t("adv_oc_head"))
        if oc:
            lines.append(t("adv_stats_row", mean=oc["mean"], median=oc["median"], std=oc["std"],
                           var=oc["var"], low=oc["min"], high=oc["max"]))
            lines.append(t("adv_oc_percent", n=oc["overcharged"], total=oc["count"], p=oc["percent"]))
        else:
            lines.append(t("rep_no_feedback"))
        lines.append("")

        lines.append(t("adv_rating_head"))
        rs = self.rating_stats()
        for key in ("fare", "driver", "clean"):
            s = rs[key]
            if s:
                lines.append(t("adv_rating_row", name=t("cat_" + key), mean=s["mean"],
                               median=s["median"], std=s["std"]))
        lines.append("")

        lines.append(t("adv_corr_head"))
        c = self.correlations()
        lines.append(t("adv_corr_fare", r=c["fare_vs_over"] if c["fare_vs_over"] is not None else "-",
                       label=self.correlation_label(c["fare_vs_over"])))
        lines.append(t("adv_corr_driver", r=c["driver_vs_clean"] if c["driver_vs_clean"] is not None else "-",
                       label=self.correlation_label(c["driver_vs_clean"])))
        lines.append("")

        lines.append(t("adv_trend_head"))
        for d, avg, n in self.overcharge_trend():
            lines.append(t("adv_trend_row", date=d, avg=avg, n=n))
        slope, label = self.trend_direction()
        lines.append(t("adv_trend_result", slope=slope if slope is not None else "-", label=label))
        lines.append("")

        hs = self.history_summary()
        lines.append(t("adv_hist_head"))
        lines.append(t("adv_hist_row", total=hs["total"], direct=hs["direct"],
                       transfer=hs["transfer"], none=hs["none"]))
        top = self.top_searched_stops(5)
        if top:
            parts = []
            for stop, n in top:
                parts.append(f"{stop} ({n})")
            lines.append(t("adv_top_stops", stops=", ".join(parts)))
        lines.append("")

        lines.append(t("adv_gap_head"))
        gaps = self.demand_gap(10)
        if len(gaps) == 0:
            lines.append(t("adv_no_gap"))
        for i, (frm, to, n, kind) in enumerate(gaps, 1):
            lines.append(t("adv_gap_row", i=i, frm=frm, to=to, n=n, kind=t("kind_" + kind)))
        return "\n".join(lines)
