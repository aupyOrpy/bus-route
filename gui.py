# gui.py
# Tkinter GUI: Home window, Passenger window (4 tab), Admin window (6 tab).
# Shob color ar font upore ek jaygay, tai design change korte shudhu ekhane change korlei hobe.

import os
import tkinter as tk
from tkinter import ttk, messagebox

from models import BUS_TYPES, RATING_RANGE
from manager import BusManager, read_json, write_json, SETTINGS_FILE
from i18n import t, set_language, get_language, LANGUAGES, LANGUAGE_NAMES
from analyzer import Analyzer
import exporter

# matplotlib na thakle-o app cholbe, shudhu chart dekhabe na (Final Part 2)
try:
    import charts
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
except ImportError:
    charts = None

# ---------- Theme (color + font) ----------
PRIMARY = "#0F766E"      # teal (Dhaka bus green)
PRIMARY_DARK = "#115E59"
ACCENT = "#F59E0B"       # holud
DANGER = "#DC2626"       # laal
SUCCESS = "#16A34A"      # sobuj
BG = "#F1F5F9"           # halka dhushor background
CARD = "#FFFFFF"
TEXT = "#0F172A"
MUTED = "#64748B"
FONT = "Helvetica"


def setup_style(root):
    """ttk widget gular design set kore."""
    root.configure(bg=BG)
    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure(".", font=(FONT, 12), background=BG, foreground=TEXT)
    style.configure("TFrame", background=BG)
    style.configure("Card.TFrame", background=CARD)
    style.configure("TLabel", background=BG)
    style.configure("Card.TLabel", background=CARD)
    style.configure("Muted.TLabel", background=CARD, foreground=MUTED, font=(FONT, 11))
    style.configure("TCheckbutton", background=CARD)

    style.configure("TButton", padding=(14, 8), font=(FONT, 12, "bold"),
                    background="#E2E8F0", borderwidth=0)
    style.map("TButton", background=[("active", "#CBD5E1")])
    style.configure("Primary.TButton", background=PRIMARY, foreground="white")
    style.map("Primary.TButton", background=[("active", PRIMARY_DARK)])
    style.configure("Accent.TButton", background=ACCENT, foreground=TEXT)
    style.map("Accent.TButton", background=[("active", "#D97706")])
    style.configure("Danger.TButton", background=DANGER, foreground="white")
    style.map("Danger.TButton", background=[("active", "#B91C1C")])
    style.configure("Big.TButton", padding=(20, 16), font=(FONT, 14, "bold"),
                    background=PRIMARY, foreground="white")
    style.map("Big.TButton", background=[("active", PRIMARY_DARK)])

    style.configure("TNotebook", background=BG, borderwidth=0, tabmargins=(10, 8, 10, 0))
    style.configure("TNotebook.Tab", padding=(18, 8), font=(FONT, 12, "bold"),
                    background="#E2E8F0", foreground=MUTED)
    style.map("TNotebook.Tab", background=[("selected", CARD)],
              foreground=[("selected", PRIMARY)])

    style.configure("Treeview", rowheight=30, font=(FONT, 12), background=CARD,
                    fieldbackground=CARD, borderwidth=0)
    style.configure("Treeview.Heading", font=(FONT, 12, "bold"), background=PRIMARY,
                    foreground="white", padding=6)
    style.map("Treeview.Heading", background=[("active", PRIMARY_DARK)])
    style.map("Treeview", background=[("selected", "#99F6E4")], foreground=[("selected", TEXT)])
    style.configure("TCombobox", padding=5)
    style.configure("TEntry", padding=5)


def header(parent, title, subtitle="", on_language=None):
    """Window-er upore rongin banner (dan pashe English / Bangla switch)."""
    bar = tk.Frame(parent, bg=PRIMARY)
    bar.pack(fill="x")
    if on_language:
        language_switch(bar, on_language).pack(side="right", anchor="n", padx=16, pady=16)
    tk.Label(bar, text=title, bg=PRIMARY, fg="white",
             font=(FONT, 20, "bold")).pack(anchor="w", padx=20, pady=(14, 0))
    tk.Label(bar, text=subtitle, bg=PRIMARY, fg="#CCFBF1",
             font=(FONT, 12)).pack(anchor="w", padx=20, pady=(0, 14))


def language_switch(parent, on_language):
    """Duita button: English | বাংলা. Je bhasha chalu ache seta shada dekhay."""
    box = tk.Frame(parent, bg="white", padx=2, pady=2)
    for lang in LANGUAGES:
        active = lang == get_language()
        lbl = tk.Label(box, text=LANGUAGE_NAMES[lang], font=(FONT, 11, "bold"),
                       padx=10, pady=3, cursor="hand2",
                       bg="white" if active else PRIMARY,
                       fg=PRIMARY if active else "white")
        lbl.pack(side="left")
        if not active:
            lbl.bind("<Button-1>", lambda e, l=lang: on_language(l))
    return box


def card(parent, **pack):
    """Shada box (card), jar bhitore form ba table thake."""
    frame = ttk.Frame(parent, style="Card.TFrame", padding=15)
    frame.pack(fill=pack.get("fill", "x"), expand=pack.get("expand", False),
               padx=15, pady=(12, 0))
    return frame


def make_table(parent, columns, widths, height=12):
    """Scrollbar shoho ekta Treeview table banay."""
    frame = ttk.Frame(parent, style="Card.TFrame")
    frame.pack(fill="both", expand=True, pady=(8, 0))
    tree = ttk.Treeview(frame, columns=columns, show="headings", height=height)
    for col, w in zip(columns, widths):
        tree.heading(col, text=col)
        tree.column(col, width=w, anchor="w")
    tree.tag_configure("odd", background="#F8FAFC")
    tree.tag_configure("best", background="#DCFCE7")
    tree.tag_configure("recommended", background="#FEF9C3")   # halka holud
    bar = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=bar.set)
    tree.pack(side="left", fill="both", expand=True)
    bar.pack(side="right", fill="y")
    return tree


def clear_table(tree):
    for row in tree.get_children():
        tree.delete(row)


def stat_box(parent, title, value, color):
    """Report-er choto rongin box (jemon: Mot route 112)."""
    box = tk.Frame(parent, bg=color, padx=16, pady=10)
    box.pack(side="left", fill="x", expand=True, padx=6)
    tk.Label(box, text=value, bg=color, fg="white", font=(FONT, 22, "bold")).pack(anchor="w")
    tk.Label(box, text=title, bg=color, fg="white", font=(FONT, 11)).pack(anchor="w")


class App:
    def __init__(self, root):
        self.root = root
        self.manager = BusManager()
        self.analyzer = Analyzer(self.manager)
        self.windows = {}   # khola window: {naam: (Toplevel, abar kholar function)}
        self.admin_user = "admin"   # login-er por ashol username boshe
        set_language(read_json(SETTINGS_FILE, {}).get("language", "en"))
        root.geometry("560x480")
        setup_style(root)
        self.build_home()

    def new_window(self, key, title, size, reopen):
        old = self.windows.pop(key, None)
        if old and old[0].winfo_exists():
            old[0].destroy()
        win = tk.Toplevel(self.root)
        win.title(title)
        win.geometry(size)
        win.configure(bg=BG)
        self.windows[key] = (win, reopen)
        return win

    def change_language(self, lang):
        """Bhasha bodlay, setting save kore, ar khola shob window notun bhashay abar banay."""
        set_language(lang)
        write_json(SETTINGS_FILE, {"language": lang})
        for w in self.root.winfo_children():
            if not isinstance(w, tk.Toplevel):
                w.destroy()
        self.build_home()
        for key, (win, reopen) in list(self.windows.items()):
            if win.winfo_exists():
                reopen()
            else:
                del self.windows[key]

    # ================= HOME =================
    def build_home(self):
        self.root.title(t("app_title"))
        header(self.root, "🚌  " + t("app_title"), t("home_subtitle"), self.change_language)

        box = card(self.root, fill="both", expand=True)
        ttk.Label(box, text=t("who_are_you"), style="Card.TLabel",
                  font=(FONT, 16, "bold")).pack(pady=(10, 15))
        ttk.Button(box, text="👤   " + t("passenger"), style="Big.TButton",
                   command=self.open_passenger).pack(fill="x", padx=40, pady=6)
        ttk.Label(box, text=t("passenger_hint"),
                  style="Muted.TLabel").pack()
        ttk.Button(box, text="🔐   " + t("admin_login"), style="Accent.TButton",
                   command=self.open_login).pack(fill="x", padx=40, pady=(18, 6), ipady=8)
        ttk.Label(box, text=t("admin_hint"), style="Muted.TLabel").pack()

        tk.Label(self.root, text=t("home_footer", routes=len(self.manager.routes),
                                   stops=len(self.manager.all_stops)),
                 bg=BG, fg=MUTED, font=(FONT, 11)).pack(pady=12)

    # ================= PASSENGER =================
    def open_passenger(self):
        win = self.new_window("passenger", t("passenger"), "1100x800", self.open_passenger)
        header(win, t("passenger"), t("passenger_subtitle"), self.change_language)
        tabs = ttk.Notebook(win)
        tabs.pack(fill="both", expand=True)

        t1, t2, t3, t4 = ttk.Frame(tabs), ttk.Frame(tabs), ttk.Frame(tabs), ttk.Frame(tabs)
        tabs.add(t1, text="🔍  " + t("tab_search"))
        tabs.add(t2, text="📍  " + t("tab_stops"))
        tabs.add(t3, text="⭐  " + t("tab_feedback"))
        tabs.add(t4, text="🕘  " + t("tab_history"))
        run_search = self.build_search_tab(t1)
        self.build_stoplist_tab(t2)
        self.build_feedback_tab(t3)
        self.build_history_tab(t4, tabs, t1, run_search)

    def build_search_tab(self, tab):
        stops = sorted(self.manager.all_stops)
        form = card(tab)

        ttk.Label(form, text=t("from_where"), style="Muted.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(form, text=t("to_where"), style="Muted.TLabel").grid(row=0, column=1, sticky="w", padx=10)
        frm_box = ttk.Combobox(form, values=stops, width=28)
        frm_box.grid(row=1, column=0)
        to_box = ttk.Combobox(form, values=stops, width=28)
        to_box.grid(row=1, column=1, padx=10)

        # english naam theke bangla naam (dropdown filter-er jonno)
        bangla = {}
        for bn, en in self.manager.bn_to_en.items():
            bangla[en] = bn

        def filter_stops(event):
            """Type korar shomoy dropdown-e shudhu mile jaoa stop gula dekhay."""
            box = event.widget          # je combobox-e type hocche
            typed = box.get().strip().lower()
            if typed == "":
                box.config(values=stops)
                return
            shown = []
            for name in stops:
                if typed in name.lower() or typed in bangla.get(name, ""):
                    shown.append(name)
            box.config(values=shown)

        frm_box.bind("<KeyRelease>", filter_stops)
        to_box.bind("<KeyRelease>", filter_stops)
        student = tk.BooleanVar()
        ttk.Checkbutton(form, text="🎓 " + t("student"), variable=student).grid(row=1, column=2, padx=10)

        btns = ttk.Frame(form, style="Card.TFrame")
        btns.grid(row=2, column=0, columnspan=3, sticky="w", pady=(12, 0))
        status = ttk.Label(form, text=t("search_hint"),
                           style="Muted.TLabel")
        status.grid(row=3, column=0, columnspan=3, sticky="w", pady=(10, 0))

        # Final: jatrar chobi, stop gula ekta line-e (table-er niche)
        line_card = ttk.Frame(tab, style="Card.TFrame", padding=10)
        line_card.pack(side="bottom", fill="x", padx=15, pady=(8, 15))
        line_title = ttk.Label(line_card, text=t("journey_hint"), style="Muted.TLabel")
        line_title.pack(anchor="w")
        canvas = tk.Canvas(line_card, height=130, bg=CARD, highlightthickness=0)
        canvas.pack(fill="x")

        area = ttk.Frame(tab)
        area.pack(fill="both", expand=True, padx=15)
        table = make_table(area, (t("col_code"), t("col_route"), t("col_change_at"),
                                 t("col_stops"), t("col_km"), t("col_fare")),
                           (150, 470, 140, 60, 60, 70), height=8)
        results = []   # search result list (sort-er jonno rakha)

        def draw_journey(result):
            """Ekta result-er stop gula line-e ake. Shuru/shesh sobuj, bus change holud."""
            canvas.delete("all")
            stops_list = self.manager.journey_stops(result)
            if len(stops_list) == 0:
                return
            line_title.config(text=t("journey_title", code=result["code"],
                                     n=result["stops"], fare=result["fare"]))
            width = canvas.winfo_width()
            if width < 300:            # window ekhono akano na hole
                width = 1000
            left = 50
            right = width - 50
            y = 55
            canvas.create_line(left, y, right, y, width=3, fill="#CBD5E1")
            gap = (right - left) / max(len(stops_list) - 1, 1)
            for i, (name, kind) in enumerate(stops_list):
                x = left + i * gap
                if kind == "start" or kind == "end":
                    color, size = PRIMARY, 9
                elif kind == "change":
                    color, size = ACCENT, 9
                else:
                    color, size = "#94A3B8", 6
                canvas.create_oval(x - size, y - size, x + size, y + size,
                                   fill=color, outline="white", width=2)
                # naam ekbar upore, ekbar niche: jate lekha ek-ta arekta-r upor na pore
                if i % 2 == 0:
                    text_y = y - 22
                else:
                    text_y = y + 22
                weight = "normal"
                if kind != "stop":
                    weight = "bold"
                canvas.create_text(x, text_y, text=name, font=(FONT, 9, weight), fill=TEXT)
            # legend (rong-er mane)
            legend = ((PRIMARY, t("legend_start")), (ACCENT, t("legend_change")),
                      ("#94A3B8", t("legend_stop")))
            lx = left
            for color, label in legend:
                canvas.create_oval(lx, 108, lx + 10, 118, fill=color, outline=color)
                canvas.create_text(lx + 16, 113, text=label, anchor="w",
                                   font=(FONT, 9), fill=MUTED)
                lx = lx + 130

        def row_selected(event=None):
            selected = table.selection()
            if len(selected) > 0:
                draw_journey(results[table.index(selected[0])])

        table.bind("<<TreeviewSelect>>", row_selected)

        def show(rows):
            clear_table(table)
            cheapest = min((r["fare"] for r in rows), default=None)
            lowest = min((r["score"] for r in rows), default=None)
            marked = False   # recommended shudhu ekta row-te dekhabo
            for i, r in enumerate(rows):
                name = r["route_name"]
                if r["score"] == lowest and not marked:
                    tag = "recommended"
                    name = t("recommended_mark") + "  " + name
                    marked = True
                elif r["fare"] == cheapest:
                    tag = "best"
                elif i % 2:
                    tag = "odd"
                else:
                    tag = ""
                table.insert("", "end", tags=(tag,), values=(
                    r["code"], name, r["change_at"], r["stops"], r["distance"], r["fare"]))

        def search():
            try:
                frm = self.manager.find_stop(frm_box.get())
                to = self.manager.find_stop(to_box.get())
                found = self.manager.search_route(frm, to, student.get())
                kind = "direct"
                # direct bus na thakle bus change khuji
                if len(found) == 0:
                    found = self.manager.search_transfer(frm, to, student.get())
                    kind = "transfer"
                # ekbar bodle-o na gele duibar bus change (Final)
                if len(found) == 0:
                    found = self.manager.search_two_transfers(frm, to, student.get())
                    kind = "transfer2"
                if len(found) == 0:
                    kind = "none"
            except ValueError as e:
                messagebox.showerror(t("error"), str(e), parent=tab)
                return

            # box-e ashol stop naam boshai (jemon "mirpur 10" -> "Mirpur-10")
            frm_box.set(frm)
            to_box.set(to)
            frm_box.config(values=stops)
            to_box.config(values=stops)

            # protita result-er recommendation score
            for r in found:
                r["score"] = self.analyzer.recommend_score(r)
            results.clear()
            results.extend(found)
            show(results)

            canvas.delete("all")
            line_title.config(text=t("journey_hint"))
            if kind == "none":
                status.config(text=t("no_bus"))
            else:
                best = results[0]
                for r in results:
                    if r["score"] < best["score"]:
                        best = r
                if kind == "direct":
                    text = t("found_buses", n=len(found), fare=found[0]["fare"])
                elif kind == "transfer":
                    text = t("transfer_found", n=len(found), fare=found[0]["fare"])
                else:
                    text = t("transfer2_found", n=len(found), fare=found[0]["fare"])
                status.config(text=text + "\n" + t("recommended_status", code=best["code"]))
                tab.update_idletasks()
                draw_journey(best)          # recommended route-er chobi

            # search history-te save (kichu na paoa search-o)
            try:
                saved_kind = kind
                if kind == "transfer2":
                    saved_kind = "transfer"     # history-te duibar bodol-o "bus change"
                self.manager.save_history_entry(frm, to, len(found), saved_kind)
            except OSError as e:
                messagebox.showerror(t("error"), t("err_save", e=e), parent=tab)

        def sort_by(key):
            results.sort(key=lambda r: r[key])
            show(results)

        def run_search(frm, to):
            """History tab theke: From/To boshiye abar search kore."""
            frm_box.set(frm)
            to_box.set(to)
            search()

        ttk.Button(btns, text=t("search"), style="Primary.TButton", command=search).pack(side="left")
        ttk.Button(btns, text=t("cheapest"), command=lambda: sort_by("fare")).pack(side="left", padx=8)
        ttk.Button(btns, text=t("fewest_stops"), command=lambda: sort_by("stops")).pack(side="left")
        ttk.Button(btns, text=t("sort_recommended"),
                   command=lambda: sort_by("score")).pack(side="left", padx=8)
        return run_search

    def build_history_tab(self, tab, tabs, search_tab, run_search):
        form = card(tab)
        ttk.Label(form, text=t("history_hint"), style="Muted.TLabel").pack(anchor="w")
        btns = ttk.Frame(form, style="Card.TFrame")
        btns.pack(anchor="w", pady=(10, 0))

        area = ttk.Frame(tab)
        area.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        table = make_table(area, (t("col_date"), t("col_time"), t("col_from"), t("col_to"),
                                 t("col_results"), t("col_kind")),
                           (110, 70, 250, 250, 80, 120))
        shown = []   # table-e je entry gula dekhano ache (row number = index)

        def refresh(event=None):
            clear_table(table)
            shown.clear()
            last = self.manager.history[-20:]   # shesh 20 ta
            last.reverse()                      # notun gula age
            for i, h in enumerate(last):
                shown.append(h)
                kind = h.get("kind", "none")
                table.insert("", "end", iid=str(i), tags=("odd" if i % 2 else "",), values=(
                    h.get("date", ""), h.get("time", ""), h.get("from", ""), h.get("to", ""),
                    h.get("results", 0), t("kind_" + kind)))

        def search_again():
            selected = table.selection()
            if len(selected) == 0:
                messagebox.showerror(t("error"), t("err_select_history"), parent=tab)
                return
            h = shown[int(selected[0])]
            tabs.select(search_tab)          # search tab-e niye jai
            run_search(h.get("from", ""), h.get("to", ""))

        def clear():
            if not messagebox.askyesno(t("confirm"), t("confirm_clear_history"), parent=tab):
                return
            try:
                self.manager.clear_history()
            except OSError as e:
                messagebox.showerror(t("error"), t("err_save", e=e), parent=tab)
                return
            refresh()
            messagebox.showinfo(t("success"), t("history_cleared"), parent=tab)

        ttk.Button(btns, text=t("search_again"), style="Primary.TButton",
                   command=search_again).pack(side="left")
        ttk.Button(btns, text=t("clear_history"), style="Danger.TButton",
                   command=clear).pack(side="left", padx=8)
        # tab bodlale history notun kore dekhai
        tabs.bind("<<NotebookTabChanged>>", refresh)
        refresh()

    def route_choices(self):
        return [f"{r.code} | {r.route_name}" for r in self.manager.routes.values()]

    def build_stoplist_tab(self, tab):
        form = card(tab)
        ttk.Label(form, text=t("select_route"), style="Muted.TLabel").pack(anchor="w")
        route_box = ttk.Combobox(form, values=self.route_choices(), width=70, state="readonly")
        route_box.pack(anchor="w", pady=(4, 10))
        info = ttk.Label(form, text="", style="Card.TLabel", font=(FONT, 12))
        info.pack(anchor="w")
        rating = ttk.Label(form, text="", style="Card.TLabel", font=(FONT, 12, "bold"),
                           foreground=PRIMARY)
        rating.pack(anchor="w", pady=(4, 0))
        group = ttk.Label(form, text="", style="Card.TLabel", font=(FONT, 12))
        group.pack(anchor="w", pady=(4, 0))

        area = ttk.Frame(tab)
        area.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        table = make_table(area, (t("col_no"), t("col_stop"), t("col_bangla"), t("col_km"),
                                  t("col_buses_here")),
                           (50, 280, 280, 90, 110))

        def show_stops(event=None):
            code = route_box.get().split(" | ")[0]
            route = self.manager.routes.get(code)
            if route is None:   # admin route delete kore dile
                messagebox.showerror(t("error"), t("err_no_bus"), parent=tab)
                return
            clear_table(table)
            for i, s in enumerate(route.stops, 1):
                # koyta bus ei stop diye jay (hub hole beshi)
                buses = self.manager.stop_route_count.get(s["name"], 0)
                table.insert("", "end", tags=("odd" if i % 2 == 0 else "",),
                             values=(i, s["name"], s.get("name_bn", ""), s["km"], buses))
            group.config(text=t("route_group", group=t("cluster_" + (route.cluster or "none"))))
            info.config(text=t("route_info", operator=route.operator or "-",
                                type=route.bus_type, n=len(route.stops)))
            avg = self.analyzer.route_avg_rating(code)
            if avg:
                rating.config(text=t("route_rating", fare=avg["fare"], driver=avg["driver"],
                                      clean=avg["clean"], count=avg["count"],
                                      label=self.analyzer.rating_label(avg["overall"])))
            else:
                rating.config(text=t("no_feedback_yet"))

        route_box.bind("<<ComboboxSelected>>", show_stops)

    def build_feedback_tab(self, tab):
        form = card(tab)
        ratings = [str(i) for i in range(RATING_RANGE[0], RATING_RANGE[1] + 1)]

        def row_label(text, r):
            ttk.Label(form, text=text, style="Card.TLabel").grid(row=r, column=0, sticky="e",
                                                                 pady=6, padx=(0, 10))

        row_label(t("lbl_route"), 0)
        route_box = ttk.Combobox(form, values=self.route_choices(), width=60, state="readonly")
        route_box.grid(row=0, column=1, sticky="w")
        row_label(t("lbl_from"), 1)
        frm_box = ttk.Combobox(form, width=30, state="readonly")
        frm_box.grid(row=1, column=1, sticky="w")
        row_label(t("lbl_to"), 2)
        to_box = ttk.Combobox(form, width=30, state="readonly")
        to_box.grid(row=2, column=1, sticky="w")

        boxes = []
        for i, label in enumerate([t("lbl_fare_rating"), t("lbl_driver_rating"),
                                   t("lbl_clean_rating")]):
            row_label(label, 3 + i)
            box = ttk.Combobox(form, values=ratings, width=5)
            box.grid(row=3 + i, column=1, sticky="w")
            boxes.append(box)

        row_label(t("lbl_paid"), 6)
        paid_entry = ttk.Entry(form, width=12)
        paid_entry.grid(row=6, column=1, sticky="w")

        result = tk.Label(tab, text="", font=(FONT, 15, "bold"), bg=BG, pady=14)

        def route_selected(event=None):
            code = route_box.get().split(" | ")[0]
            if code not in self.manager.routes:   # admin route delete kore dile
                messagebox.showerror(t("error"), t("err_no_bus"), parent=tab)
                return
            names = self.manager.routes[code].stop_names()
            frm_box.config(values=names)
            to_box.config(values=names)
            frm_box.set("")
            to_box.set("")

        def submit():
            if route_box.get() == "":
                messagebox.showerror(t("error"), t("err_empty"), parent=tab)
                return
            code = route_box.get().split(" | ")[0]
            try:
                official, over = self.manager.add_feedback(
                    code, boxes[0].get(), boxes[1].get(), boxes[2].get(),
                    frm_box.get(), to_box.get(), paid_entry.get())
            except ValueError as e:
                messagebox.showerror(t("error"), str(e), parent=tab)
                return
            if over > 0:
                result.config(bg="#FEE2E2", fg=DANGER, text=t("overcharged", official=official, over=f"{over:g}"))
            elif over == 0:
                result.config(bg="#DCFCE7", fg=SUCCESS,
                              text=t("fare_ok", official=official))
            else:
                result.config(bg="#FEF3C7", fg="#B45309",
                              text=t("underpaid", official=official, under=f"{-over:g}"))
            messagebox.showinfo(t("success"), t("feedback_saved"), parent=tab)

        route_box.bind("<<ComboboxSelected>>", route_selected)
        ttk.Button(form, text=t("submit_feedback"), style="Primary.TButton",
                   command=submit).grid(row=7, column=1, sticky="w", pady=(12, 0))
        result.pack(fill="x", padx=15, pady=15)

    # ================= ADMIN =================
    def open_login(self):
        win = self.new_window("login", t("admin_login"), "420x340", self.open_login)
        header(win, "🔐  " + t("admin_login"), t("login_subtitle"), self.change_language)
        box = card(win, fill="both", expand=True)
        ttk.Label(box, text=t("username"), style="Muted.TLabel").pack(anchor="w")
        user = ttk.Entry(box)
        user.pack(fill="x", pady=(2, 10))
        ttk.Label(box, text=t("password"), style="Muted.TLabel").pack(anchor="w")
        pw = ttk.Entry(box, show="*")
        pw.pack(fill="x", pady=(2, 14))

        def login(event=None):
            if self.manager.check_login(user.get(), pw.get()):
                self.admin_user = user.get()      # password bodlanor shomoy lagbe
                win.destroy()
                self.windows.pop("login", None)
                self.open_admin()
            else:
                messagebox.showerror(t("error"), t("wrong_password"), parent=win)

        ttk.Button(box, text=t("login"), style="Primary.TButton", command=login).pack(fill="x")
        win.bind("<Return>", login)
        user.focus()

    def open_admin(self):
        win = self.new_window("admin", t("admin_panel"), "1180x760", self.open_admin)
        header(win, t("admin_panel"), t("admin_subtitle"), self.change_language)
        tabs = ttk.Notebook(win)
        tabs.pack(fill="both", expand=True)
        t1, t2, t3 = ttk.Frame(tabs), ttk.Frame(tabs), ttk.Frame(tabs)
        t4, t5, t6 = ttk.Frame(tabs), ttk.Frame(tabs), ttk.Frame(tabs)   # Final Part 2 + 3
        tabs.add(t1, text="🛠  " + t("tab_manage"))
        tabs.add(t2, text="📋  " + t("tab_all"))
        tabs.add(t3, text="📊  " + t("tab_report"))
        tabs.add(t4, text="📈  " + t("tab_stats"))
        tabs.add(t5, text="🚏  " + t("tab_demand"))
        tabs.add(t6, text="💾  " + t("tab_export"))
        refresh_all = self.build_all_routes_tab(t2)
        self.build_manage_tab(t1, refresh_all)
        self.build_report_tab(t3)
        self.build_stats_tab(t4)
        self.build_demand_tab(t5)
        self.build_export_tab(t6)

    def build_manage_tab(self, tab, refresh_all):
        form = card(tab, fill="both", expand=True)
        entries = {}
        for i, (label, key) in enumerate([("Code", "lbl_code"), ("Route Name", "lbl_route_name"),
                                          ("Operator", "lbl_operator")]):
            ttk.Label(form, text=t(key), style="Card.TLabel").grid(row=i, column=0, sticky="e",
                                                                       pady=5, padx=(0, 10))
            e = ttk.Entry(form, width=55)
            e.grid(row=i, column=1, sticky="w", pady=5)
            entries[label] = e
        ttk.Label(form, text=t("lbl_bus_type"), style="Card.TLabel").grid(row=3, column=0, sticky="e", padx=(0, 10))
        type_box = ttk.Combobox(form, values=BUS_TYPES, state="readonly", width=12)
        type_box.set(BUS_TYPES[0])
        type_box.grid(row=3, column=1, sticky="w", pady=5)

        ttk.Label(form, text=t("lbl_stops"), style="Card.TLabel").grid(row=4, column=0, sticky="ne",
                                                               padx=(0, 10), pady=5)
        stops_text = tk.Text(form, width=55, height=12, font=(FONT, 12), relief="solid",
                             borderwidth=1, highlightthickness=0)
        stops_text.grid(row=4, column=1, sticky="w", pady=5)
        ttk.Label(form, text=t("stops_hint"),
                  style="Muted.TLabel").grid(row=5, column=1, sticky="w")

        def read_stops():
            """Text box theke 'Naam, km' line gula stop list banay."""
            stops = []
            for line in stops_text.get("1.0", "end").strip().splitlines():
                if line.strip() == "":
                    continue
                parts = line.rsplit(",", 1)
                if len(parts) != 2:
                    raise ValueError(t("err_stop_line"))
                try:
                    km = float(parts[1])
                except ValueError:
                    raise ValueError(t("err_km", line=line))
                stops.append({"name": parts[0].strip(), "name_bn": "", "km": km})
            return stops

        def form_values():
            code = entries["Code"].get().strip().upper()
            old = self.manager.routes.get(code)
            stops = read_stops()
            if old:   # Bangla naam jate update-e haray na
                bangla = {s["name"]: s.get("name_bn", "") for s in old.stops}
                for s in stops:
                    s["name_bn"] = bangla.get(s["name"], "")
            return (code, entries["Route Name"].get().strip(),
                    entries["Operator"].get().strip(), type_box.get(), stops)

        def do(action, success_msg):
            try:
                action()
            except ValueError as e:
                messagebox.showerror(t("error"), str(e), parent=tab)
                return
            refresh_all()
            messagebox.showinfo(t("success"), success_msg, parent=tab)

        def add():
            do(lambda: self.manager.add_route(*form_values()), t("route_added"))

        def update():
            do(lambda: self.manager.update_route(*form_values()), t("route_updated"))

        def delete():
            code = entries["Code"].get().strip().upper()
            if code and messagebox.askyesno(t("confirm"), t("confirm_delete", code=code), parent=tab):
                do(lambda: self.manager.delete_route(code), t("route_deleted"))

        def load():
            code = entries["Code"].get().strip().upper()
            route = self.manager.routes.get(code)
            if route is None:
                messagebox.showerror(t("error"), t("err_no_bus"), parent=tab)
                return
            for key, val in (("Route Name", route.route_name), ("Operator", route.operator)):
                entries[key].delete(0, "end")
                entries[key].insert(0, val)
            type_box.set(route.bus_type)
            stops_text.delete("1.0", "end")
            for s in route.stops:
                stops_text.insert("end", f"{s['name']}, {s['km']}\n")

        btns = ttk.Frame(form, style="Card.TFrame")
        btns.grid(row=6, column=1, sticky="w", pady=(12, 0))
        ttk.Button(btns, text=t("load_by_code"), command=load).pack(side="left")
        ttk.Button(btns, text=t("add"), style="Primary.TButton", command=add).pack(side="left", padx=8)
        ttk.Button(btns, text=t("update"), style="Accent.TButton", command=update).pack(side="left")
        ttk.Button(btns, text=t("delete"), style="Danger.TButton", command=delete).pack(side="left", padx=8)

    def build_all_routes_tab(self, tab):
        area = ttk.Frame(tab)
        area.pack(fill="both", expand=True, padx=15, pady=15)
        table = make_table(area, (t("col_code"), t("col_route_name"), t("col_operator"),
                                 t("col_type"), t("col_stops"), t("col_group")),
                           (80, 420, 140, 80, 60, 220), height=20)

        def refresh():
            clear_table(table)
            for i, r in enumerate(self.manager.routes.values()):
                table.insert("", "end", tags=("odd" if i % 2 else "",),
                             values=(r.code, r.route_name, r.operator or "-", r.bus_type, len(r.stops),
                                     t("cluster_" + (r.cluster or "none"))))
        refresh()
        return refresh

    def build_report_tab(self, tab):
        stats = ttk.Frame(tab)
        stats.pack(fill="x", padx=10, pady=(12, 0))
        text = tk.Text(tab, font=("Menlo", 12), relief="flat", padx=14, pady=10,
                       bg=CARD, fg=TEXT, highlightthickness=0)

        def refresh():
            for w in stats.winfo_children():
                w.destroy()
            oc = self.analyzer.overcharge_summary()
            stat_box(stats, t("stat_routes"), len(self.manager.routes), PRIMARY)
            stat_box(stats, t("stat_stops"), len(self.manager.all_stops), "#2563EB")
            stat_box(stats, t("stat_feedback"), len(self.manager.feedbacks), "#7C3AED")
            stat_box(stats, t("stat_avg_over"), f"Tk {oc['avg']}" if oc else "-", DANGER)
            text.delete("1.0", "end")
            text.insert("end", self.analyzer.report_text())

        ttk.Button(tab, text="🔄  " + t("refresh_report"), style="Primary.TButton",
                   command=refresh).pack(anchor="w", padx=15, pady=10)
        text.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        refresh()

    # ================= ADMIN: Final Part 2 =================
    def build_stats_tab(self, tab):
        """Full statistics (std, correlation, trend) + chart button."""
        stats = ttk.Frame(tab)
        stats.pack(fill="x", padx=10, pady=(12, 0))
        bar = card(tab)
        ttk.Label(bar, text=t("charts_head"), style="Card.TLabel",
                  font=(FONT, 12, "bold")).pack(anchor="w", pady=(0, 6))
        chart_btns = ttk.Frame(bar, style="Card.TFrame")
        chart_btns.pack(anchor="w")
        for name in ("overcharge_distribution", "overcharge_trend", "rating_by_category",
                     "most_searched_stops", "demand_gap"):
            ttk.Button(chart_btns, text="📊 " + t("chart_" + name),
                       command=lambda n=name: self.open_chart(n)).pack(side="left", padx=(0, 6))
        text = tk.Text(tab, font=("Menlo", 12), relief="flat", padx=14, pady=10,
                       bg=CARD, fg=TEXT, highlightthickness=0)

        def refresh():
            for w in stats.winfo_children():
                w.destroy()
            oc = self.analyzer.overcharge_stats()
            corr = self.analyzer.correlations()["fare_vs_over"]
            slope, label = self.analyzer.trend_direction()
            stat_box(stats, t("stat_std_over"), oc["std"] if oc else "-", PRIMARY)
            stat_box(stats, t("stat_corr"), corr if corr is not None else "-", "#2563EB")
            stat_box(stats, t("stat_trend"), f"{slope:+}" if slope is not None else "-", DANGER)
            stat_box(stats, t("stat_searches"), len(self.manager.history), "#7C3AED")
            text.delete("1.0", "end")
            text.insert("end", self.analyzer.advanced_report_text())

        ttk.Button(tab, text="🔄  " + t("refresh_report"), style="Primary.TButton",
                   command=refresh).pack(anchor="w", padx=15, pady=10)
        text.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        refresh()

    def open_chart(self, name):
        """matplotlib chart notun window-e dekhay (FigureCanvasTkAgg diye)."""
        if charts is None:
            messagebox.showerror(t("error"), t("err_no_matplotlib"))
            return
        fig = charts.make_chart(name, self.analyzer)
        win = self.new_window("chart", t("chart_" + name), "760x600", lambda: self.open_chart(name))
        save_btn = ttk.Button(win, text="💾  " + t("save_chart"))
        save_btn.pack(side="bottom", pady=8)      # age button, jate chart-er niche jayga thake
        canvas = FigureCanvasTkAgg(fig, master=win)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)

        def save():
            try:
                os.makedirs(exporter.EXPORT_DIR, exist_ok=True)
                path = os.path.join(exporter.EXPORT_DIR, "chart_" + name + ".png")
                fig.savefig(path)
            except OSError as e:
                messagebox.showerror(t("error"), t("err_save", e=e), parent=win)
                return
            messagebox.showinfo(t("success"), t("chart_saved", path=path), parent=win)

        save_btn.config(command=save)

    def build_demand_tab(self, tab):
        """Demand gap: manush khoje kintu direct bus nai emon jora."""
        form = card(tab)
        ttk.Label(form, text=t("demand_hint"), style="Muted.TLabel",
                  wraplength=1050).pack(anchor="w")
        top_label = ttk.Label(form, text="", style="Card.TLabel", font=(FONT, 12, "bold"),
                              foreground=PRIMARY, wraplength=1050)
        top_label.pack(anchor="w", pady=(8, 0))

        area = ttk.Frame(tab)
        area.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        table = make_table(area, (t("col_no"), t("col_from"), t("col_to"),
                                 t("col_searches"), t("col_result")),
                           (50, 330, 330, 100, 160), height=14)

        def refresh():
            clear_table(table)
            for i, (frm, to, n, kind) in enumerate(self.analyzer.demand_gap(20), 1):
                tag = "odd" if i % 2 == 0 else ""
                table.insert("", "end", tags=(tag,), values=(i, frm, to, n, t("kind_" + kind)))
            parts = []
            for stop, n in self.analyzer.top_searched_stops(5):
                parts.append(f"{stop} ({n})")
            top_label.config(text=t("top_stops_label", stops=", ".join(parts) if parts else "-"))

        ttk.Button(form, text="🔄  " + t("refresh"), style="Primary.TButton",
                   command=refresh).pack(anchor="w", pady=(10, 0))
        refresh()

    # ================= ADMIN: Final Part 3 =================
    def build_export_tab(self, tab):
        """CSV export + admin password change."""
        box = card(tab)
        ttk.Label(box, text=t("export_head"), style="Card.TLabel",
                  font=(FONT, 14, "bold")).pack(anchor="w")
        ttk.Label(box, text=t("export_hint") + ":  " + exporter.EXPORT_DIR,
                  style="Muted.TLabel").pack(anchor="w", pady=(2, 10))
        btns = ttk.Frame(box, style="Card.TFrame")
        btns.pack(anchor="w")

        def do_export(action):
            try:
                result = action()
            except OSError as e:
                messagebox.showerror(t("error"), t("err_save", e=e), parent=tab)
                return
            if isinstance(result, str):     # ekta file hole list banai
                result = [result]
            names = []
            for p in result:
                names.append(os.path.basename(p))
            messagebox.showinfo(t("success"), t("export_done", n=len(names),
                                                files="\n".join(names)), parent=tab)

        def report_files():
            return [exporter.export_statistics(self.analyzer),
                    exporter.export_report_text(self.analyzer)]

        ttk.Button(btns, text=t("export_routes"),
                   command=lambda: do_export(lambda: exporter.export_routes(self.manager))).pack(side="left")
        ttk.Button(btns, text=t("export_feedback"),
                   command=lambda: do_export(lambda: exporter.export_feedback(self.manager))).pack(side="left", padx=6)
        ttk.Button(btns, text=t("export_history"),
                   command=lambda: do_export(lambda: exporter.export_history(self.manager))).pack(side="left")
        ttk.Button(btns, text=t("export_report"),
                   command=lambda: do_export(report_files)).pack(side="left", padx=6)
        ttk.Button(btns, text="📦  " + t("export_all"), style="Primary.TButton",
                   command=lambda: do_export(lambda: exporter.export_all(self.manager, self.analyzer))).pack(side="left")

        pw_box = card(tab)
        ttk.Label(pw_box, text="🔐  " + t("password_head"), style="Card.TLabel",
                  font=(FONT, 14, "bold")).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 8))
        entries = []
        for i, key in enumerate(("old_password", "new_password", "confirm_password")):
            ttk.Label(pw_box, text=t(key), style="Card.TLabel").grid(row=i + 1, column=0, sticky="e",
                                                                     padx=(0, 10), pady=4)
            e = ttk.Entry(pw_box, show="*", width=30)
            e.grid(row=i + 1, column=1, sticky="w", pady=4)
            entries.append(e)

        def change():
            try:
                self.manager.change_password(self.admin_user, entries[0].get(),
                                             entries[1].get(), entries[2].get())
            except ValueError as e:
                messagebox.showerror(t("error"), str(e), parent=tab)
                return
            except OSError as e:
                messagebox.showerror(t("error"), t("err_save", e=e), parent=tab)
                return
            for e in entries:
                e.delete(0, "end")
            messagebox.showinfo(t("success"), t("password_changed"), parent=tab)

        ttk.Button(pw_box, text=t("change_password"), style="Accent.TButton",
                   command=change).grid(row=4, column=1, sticky="w", pady=(10, 0))

