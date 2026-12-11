from naplozas import naplozas
from erzekenyseg import erzekenyseg_ablak
from koltsegek import (BERUHAZAS, EVES_UZEMELTETES, HARDVER, SZOFTVER, INTEGRACIO, BETANITAS)

import customtkinter as ctk
from tkinter import messagebox, ttk, filedialog
import shutil
import json
import time
import queue
import csv
import os
import paho.mqtt.client as mqtt
import math
from subscriber import (adatok_ellenorzese, ismetlodo_uzenet,
    TOPIC_BERUHAZAS, TOPIC_ELOTTE, TOPIC_UTANA, TOPIC_STATUSZ)

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


# Gazdasági beállítások
DISZKONTRATA = 0.08
EVEK = 5

adat_sor = queue.Queue()
havi_eredmenyek = {}
havi_allasidok = {}
aktualis_futas = None
aktiv_statusz_futas = None
aktiv_publisher = None

# Megjelenés
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

HATTER = "#F8FAFC"
FEHER = "#FFFFFF"
SZOVEG = "#172033"
SZURKE = "#64748B"
KEK = "#2563EB"
ZOLD = "#059669"
PIROS = "#DC2626"
KERET = "#E2E8F0"

ablak = ctk.CTk()
ablak.title("Beruházási döntéstámogató rendszer")
ablak.geometry("1150x750")
ablak.minsize(950, 650)
ablak.configure(fg_color=HATTER)

ablak.grid_columnconfigure(1, weight=1)
ablak.grid_rowconfigure(0, weight=1)


def forint(ertek):
    return f"{ertek:,.0f}".replace(",", " ") + " Ft"


def szam(ertek):
    return f"{ertek:.2f}".replace(".", ",")


# ==================================
# OLDALSÁV
# ==================================

oldalsav = ctk.CTkFrame(
    ablak,
    width=225,
    corner_radius=0,
    fg_color=FEHER
)
oldalsav.grid(row=0, column=0, sticky="nsew")
oldalsav.grid_propagate(False)

ctk.CTkLabel(
    oldalsav,
    text="IPAR 4.0",
    font=("Segoe UI", 26, "bold"),
    text_color=KEK
).pack(anchor="w", padx=24, pady=(30, 0))

ctk.CTkLabel(
    oldalsav,
    text="Beruházási elemzőrendszer",
    font=("Segoe UI", 11),
    text_color=SZURKE
).pack(anchor="w", padx=24, pady=(0, 35))

ctk.CTkLabel(
    oldalsav,
    text="MENÜ",
    font=("Segoe UI", 11, "bold"),
    text_color=SZURKE
).pack(anchor="w", padx=24, pady=(0, 10))

menugombok = {}
oldalak = {}

# Fő tartalom
tartalom = ctk.CTkFrame(
    ablak,
    fg_color=HATTER,
    corner_radius=0
)
tartalom.grid(
    row=0, column=1,
    sticky="nsew",
    padx=25, pady=20
)

tartalom.grid_rowconfigure(0, weight=1)
tartalom.grid_columnconfigure(0, weight=1)


def oldal_letrehozasa(nev, alcim):

    oldal = ctk.CTkFrame(
        tartalom,
        fg_color=HATTER
    )

    oldal.grid(row=0, column=0, sticky="nsew")

    ctk.CTkLabel(
        oldal,
        text=nev,
        font=("Segoe UI", 28, "bold"),
        text_color=SZOVEG
    ).pack(anchor="w")

    ctk.CTkLabel(
        oldal,
        text=alcim,
        font=("Segoe UI", 12),
        text_color=SZURKE
    ).pack(anchor="w", pady=(0, 18))

    oldalak[nev] = oldal
    return oldal


def oldal_megnyitasa(nev):

    oldalak[nev].tkraise()

    for cim, gomb in menugombok.items():
        gomb.configure(
            fg_color="#EFF6FF" if cim == nev
            else "transparent",
            text_color=KEK if cim == nev
            else SZURKE
        )

    if nev == "Mérési napló":
        naplo_betoltese()


# Érzékenységvizsgálat
def erzekenyseg_megnyitasa():

    if not havi_eredmenyek:
        messagebox.showinfo(
            "Tájékoztatás",
            "Még nem érkeztek szimulációs adatok."
        )
        return

    honapok = sorted(havi_eredmenyek)[-12:]

    atlag_elotte = sum(
        havi_allasidok[h][0] for h in honapok
    ) / len(honapok)

    atlag_utana = sum(
        havi_allasidok[h][1] for h in honapok
    ) / len(honapok)

    erzekenyseg_ablak(
        ablak,
        atlag_elotte,
        atlag_utana
    )


# Menü
for nev in [
    "Áttekintés",
    "Üzemi adatok",
    "Gazdasági eredmények",
    "Érzékenységvizsgálat",
    "Mérési napló"
]:

    gomb = ctk.CTkButton(
        oldalsav,
        text=nev,
        height=42,
        corner_radius=8,
        anchor="w",
        font=("Segoe UI", 13),
        fg_color="transparent",
        text_color=SZURKE,
        hover_color="#F1F5F9",
        command=lambda n=nev: oldal_megnyitasa(n)
    )

    gomb.pack(fill="x", padx=14, pady=3)
    menugombok[nev] = gomb


allapot = ctk.CTkLabel(
    oldalsav,
    text="● Kapcsolódás...",
    text_color=SZURKE,
    font=("Segoe UI", 12)
)
allapot.pack(side="bottom", pady=25)


# ==================================
# KÁRTYÁK
# ==================================

mezok = {}


def kartya(szulo, nev, kulcs, sor, oszlop):

    doboz = ctk.CTkFrame(
        szulo,
        fg_color=FEHER,
        corner_radius=12,
        border_width=1,
        border_color=KERET
    )

    doboz.grid(
        row=sor, column=oszlop,
        sticky="nsew", padx=5, pady=5
    )

    ctk.CTkLabel(
        doboz,
        text=nev,
        font=("Segoe UI", 12),
        text_color=SZURKE
    ).pack(anchor="w", padx=18, pady=(14, 2))

    ertek = ctk.CTkLabel(
        doboz,
        text="—",
        font=("Segoe UI", 23, "bold"),
        text_color=SZOVEG
    )

    ertek.pack(anchor="w", padx=18, pady=(0, 14))

    mezok[kulcs] = ertek


def kartyakeret(szulo, oszlopok):

    keret = ctk.CTkFrame(
        szulo,
        fg_color="transparent"
    )
    keret.pack(fill="x")

    for i in range(oszlopok):
        keret.grid_columnconfigure(
            i, weight=1, uniform="kartya"
        )

    return keret


# ==================================
# ÁTTEKINTÉS
# ==================================

attekintes = oldal_letrehozasa(
    "Áttekintés",
    "A beruházás legfontosabb gazdasági és üzemi mutatói"
)

keret = kartyakeret(attekintes, 2)

kartya(keret, "Beruházási költség", "beruhazas", 0, 0)
kartya(keret, "Éves nettó megtakarítás", "netto", 0, 1)
kartya(keret, "Megtérülési idő", "megterules", 1, 0)
kartya(keret, "Nettó jelenérték", "npv", 1, 1)

mezok["beruhazas"].configure(text=forint(BERUHAZAS))

dontes = ctk.CTkLabel(
    attekintes,
    text="Várakozás a szimulációs adatokra...",
    font=("Segoe UI", 13, "bold"),
    text_color=SZURKE
)
dontes.pack(side="bottom", pady=8)

honap_felirat = ctk.CTkLabel(
    attekintes,
    text="",
    font=("Segoe UI", 11),
    text_color=SZURKE
)
honap_felirat.pack(side="bottom")

diagram_keret = ctk.CTkFrame(
    attekintes,
    fg_color=FEHER,
    corner_radius=12,
    border_width=1,
    border_color=KERET
)
diagram_keret.pack(
    fill="both", expand=True,
    padx=5, pady=12
)

ctk.CTkLabel(
    diagram_keret,
    text="Havi gépállásidő",
    font=("Segoe UI", 16, "bold"),
    text_color=SZOVEG
).pack(anchor="w", padx=18, pady=(12, 0))

fig = Figure(figsize=(6, 3), dpi=100, facecolor=FEHER)
ax = fig.add_subplot(111)

canvas = FigureCanvasTkAgg(fig, master=diagram_keret)
canvas.get_tk_widget().pack(
    fill="both", expand=True,
    padx=12, pady=10
)


def diagram_stilus(tengely):

    tengely.set_facecolor(FEHER)

    for oldal in ["top", "right", "left", "bottom"]:
        tengely.spines[oldal].set_visible(False)

    tengely.grid(axis="y", color=KERET)
    tengely.set_axisbelow(True)
    tengely.tick_params(colors=SZURKE, length=0)


diagram_stilus(ax)
ax.set_xticks([])
ax.set_yticks([])
canvas.draw()


# ==================================
# ÜZEMI ADATOK
# ==================================

uzemi = oldal_letrehozasa(
    "Üzemi adatok",
    "A szimulált gyártóüzem működési mutatói"
)

uzemi_tartalom = ctk.CTkScrollableFrame(uzemi, fg_color=HATTER)
uzemi_tartalom.pack(fill="both", expand=True)
uzemi_keret = kartyakeret(uzemi_tartalom, 2)
kartya(uzemi_keret, "Gépek száma", "gepek", 0, 0)
kartya(uzemi_keret, "Hibák előtte / utána", "hibak", 0, 1)
kartya(uzemi_keret, "Havi állásidő előtte", "elotte", 1, 0)
kartya(uzemi_keret, "Havi állásidő utána", "utana", 1, 1)
kartya(uzemi_keret, "Megtakarított idő", "ido", 2, 0)
kartya(uzemi_keret, "Állásidő-csökkenés", "javulas", 2, 1)

uzemi_grafikon = ctk.CTkFrame(uzemi_tartalom, fg_color=FEHER,
    corner_radius=12, border_width=1, border_color=KERET)
uzemi_grafikon.pack(fill="x", padx=5, pady=12)
ctk.CTkLabel(uzemi_grafikon, text="Gépállásidő alakulása – utolsó 12 hónap",
    font=("Segoe UI", 16, "bold"), text_color=SZOVEG).pack(anchor="w", padx=18, pady=12)
fig3 = Figure(figsize=(6, 2.5), dpi=100, facecolor=FEHER)
ax3 = fig3.add_subplot(111)
canvas3 = FigureCanvasTkAgg(fig3, master=uzemi_grafikon)
canvas3.get_tk_widget().pack(fill="both", expand=True, padx=12, pady=8)
diagram_stilus(ax3)
ax3.set_xticks([])
ax3.set_yticks([])
canvas3.draw()

mqtt_panel = ctk.CTkFrame(uzemi_tartalom, fg_color=FEHER,
    corner_radius=12, border_width=1, border_color=KERET)
mqtt_panel.pack(fill="x", padx=5, pady=(0, 12))
ctk.CTkLabel(mqtt_panel, text="MQTT-kommunikáció",
    font=("Segoe UI", 16, "bold"), text_color=SZOVEG).pack(anchor="w", padx=18, pady=(12, 4))
uzemi_allapot = ctk.CTkLabel(mqtt_panel, text="Kapcsolódás...", text_color=SZURKE)
uzemi_allapot.pack(anchor="w", padx=18)
publisher_allapot = ctk.CTkLabel(mqtt_panel, text="Publisher: ismeretlen", text_color=SZURKE)
publisher_allapot.pack(anchor="w", padx=18)
uzemi_uzenetek = ctk.CTkLabel(mqtt_panel, text="Üzemi üzenetek: várakozás", text_color=SZURKE)
uzemi_uzenetek.pack(anchor="w", padx=18)
uzenet_szamlalo = {TOPIC_ELOTTE: 0, TOPIC_UTANA: 0}
mqtt_keret = kartyakeret(mqtt_panel, 2)
kartya(mqtt_keret, "Üzenet késleltetése", "kesleltetes", 0, 0)
kartya(mqtt_keret, "Szimulált hónap", "honap", 0, 1)


# ==================================
# GAZDASÁGI EREDMÉNYEK
# ==================================

gazdasagi = oldal_letrehozasa(
    "Gazdasági eredmények",
    "Pénzügyi mutatók és a havi megtakarítás alakulása"
)

gazdasagi_tartalom = ctk.CTkScrollableFrame(gazdasagi, fg_color=HATTER)
gazdasagi_tartalom.pack(fill="both", expand=True)
gazdasagi_keret = kartyakeret(gazdasagi_tartalom, 2)

kartya(gazdasagi_keret, "Havi bruttó megtakarítás", "havi", 0, 0)
kartya(gazdasagi_keret, "Éves bruttó megtakarítás", "brutto", 0, 1)
kartya(gazdasagi_keret, "Éves üzemeltetés", "uzemeltetes", 1, 0)
kartya(gazdasagi_keret, "Éves nettó megtakarítás", "netto2", 1, 1)

kartya(gazdasagi_keret, "Megtérülési idő", "gaz_megterules", 2, 0)
kartya(gazdasagi_keret, "Nettó jelenérték", "gaz_npv", 2, 1)

mezok["uzemeltetes"].configure(
    text=forint(EVES_UZEMELTETES)
)

grafikon = ctk.CTkFrame(
    gazdasagi_tartalom,
    fg_color=FEHER,
    corner_radius=12,
    border_width=1,
    border_color=KERET
)
grafikon.pack(fill="x", padx=5, pady=12)

ctk.CTkLabel(
    grafikon,
    text="Megtakarítás alakulása – utolsó 12 hónap",
    font=("Segoe UI", 15, "bold"),
    text_color=SZOVEG
).pack(anchor="w", padx=18, pady=12)

fig2 = Figure(figsize=(6, 3), dpi=100, facecolor=FEHER)
ax2 = fig2.add_subplot(111)

canvas2 = FigureCanvasTkAgg(fig2, master=grafikon)
canvas2.get_tk_widget().pack(
    fill="both", expand=True,
    padx=12, pady=10
)

diagram_stilus(ax2)
canvas2.draw()


def gazdasagi_diagram(cim):
    panel = ctk.CTkFrame(gazdasagi_tartalom, fg_color=FEHER,
        corner_radius=12, border_width=1, border_color=KERET)
    panel.pack(fill="x", padx=5, pady=8)
    ctk.CTkLabel(panel, text=cim, font=("Segoe UI", 16, "bold"),
        text_color=SZOVEG).pack(anchor="w", padx=18, pady=12)
    f = Figure(figsize=(6, 2.8), dpi=100, facecolor=FEHER)
    a = f.add_subplot(111)
    c = FigureCanvasTkAgg(f, master=panel)
    c.get_tk_widget().pack(fill="both", expand=True, padx=12, pady=8)
    return f, a, c

fig4, ax4, canvas4 = gazdasagi_diagram("Beruházási költségek megoszlása")
koltseg_ertekek = [HARDVER, SZOFTVER, INTEGRACIO, BETANITAS]
koltseg_nevek = ["Hardver", "Szoftver", "Integráció", "Betanítás"]
if sum(koltseg_ertekek) > 0:
    szeletek, _, _ = ax4.pie(koltseg_ertekek, autopct="%1.0f%%", startangle=90,
        colors=[KEK, "#60A5FA", "#94A3B8", "#CBD5E1"],
        wedgeprops={"width": 0.42, "edgecolor": FEHER})
    ax4.legend(szeletek, [f"{n}: {forint(v)}" for n, v in zip(koltseg_nevek, koltseg_ertekek)],
        loc="center left", bbox_to_anchor=(1, 0.5), frameon=False, fontsize=9)
else:
    ax4.text(0.5, 0.5, "Nincs beruházási költség", ha="center")
    ax4.axis("off")
fig4.tight_layout()
canvas4.draw()

fig5, ax5, canvas5 = gazdasagi_diagram("Ötéves pénzügyi előrejelzés – kumulált pénzáram")
diagram_stilus(ax5)
ax5.set_xticks([])
ax5.set_yticks([])
ax5.text(0.5, 0.5, "Várakozás az adatokra...", ha="center", transform=ax5.transAxes)
canvas5.draw()


# ==================================
# ÉRZÉKENYSÉGVIZSGÁLAT
# ==================================

erzekenyseg = oldal_letrehozasa(
    "Érzékenységvizsgálat",
    "Különböző beruházási lehetőségek összehasonlítása"
)

panel = ctk.CTkFrame(
    erzekenyseg,
    fg_color=FEHER,
    corner_radius=12,
    border_width=1,
    border_color=KERET
)
panel.pack(fill="x", pady=5)

ctk.CTkLabel(
    panel,
    text="Beruházási forgatókönyvek",
    font=("Segoe UI", 22, "bold"),
    text_color=SZOVEG
).pack(anchor="w", padx=25, pady=(25, 10))

ctk.CTkLabel(
    panel,
    text=(
        "Vizsgáld meg, hogyan változik a beruházás "
        "megtérülése a költségek,\n"
        "a gazdasági paraméterek és az "
        "állásidő-csökkenés módosításával."
    ),
    justify="left",
    font=("Segoe UI", 13),
    text_color=SZURKE
).pack(anchor="w", padx=25, pady=10)

ctk.CTkButton(
    panel,
    text="Érzékenységvizsgálat indítása",
    command=erzekenyseg_megnyitasa,
    height=42,
    corner_radius=8,
    font=("Segoe UI", 13, "bold"),
    fg_color=KEK
).pack(anchor="w", padx=25, pady=25)


# ==================================
# MÉRÉSI NAPLÓ
# ==================================

naplo = oldal_letrehozasa(
    "Mérési napló", "A korábbi szimulációs eredmények és mentett mérések"
)
naplo_utvonal = os.path.join(os.path.dirname(os.path.abspath(__file__)), "meresi_naplo.csv")

naplo_info = ctk.CTkFrame(naplo, fg_color="#EFF6FF", corner_radius=12)
naplo_info.pack(fill="x", pady=(0, 12))
naplo_db = ctk.CTkLabel(naplo_info, text="Összes mérés: –", font=("Segoe UI", 20, "bold"), text_color=KEK)
naplo_db.pack(anchor="w", padx=18, pady=(12, 0))
naplo_statusz = ctk.CTkLabel(naplo_info, text="", text_color=SZURKE)
naplo_statusz.pack(anchor="w", padx=18, pady=(0, 12))

def naplo_megnyitasa():
    try:
        os.startfile(naplo_utvonal)
    except (OSError, AttributeError) as hiba:
        messagebox.showerror("Megnyitási hiba", str(hiba), parent=ablak)

def naplo_export():
    if not os.path.isfile(naplo_utvonal):
        messagebox.showinfo("Tájékoztatás", "Még nincs mérési napló.", parent=ablak)
        return
    cel = filedialog.asksaveasfilename(parent=ablak, defaultextension=".csv", filetypes=[("CSV-fájl", "*.csv")], initialfile="meresi_naplo_export.csv")
    if not cel:
        return
    try:
        shutil.copyfile(naplo_utvonal, cel)
        messagebox.showinfo("Exportálás", "A teljes mérési napló mentése sikerült.", parent=ablak)
    except OSError as hiba:
        messagebox.showerror("Exportálási hiba", str(hiba), parent=ablak)

gombkeret = ctk.CTkFrame(naplo, fg_color="transparent")
gombkeret.pack(fill="x", pady=(0, 10))
for cim, parancs, szelesseg in [("Frissítés", lambda: naplo_betoltese(), 110), ("CSV megnyitása", naplo_megnyitasa, 145), ("CSV exportálása", naplo_export, 145)]:
    ctk.CTkButton(gombkeret, text=cim, command=parancs, width=szelesseg, height=36, fg_color=KEK).pack(side="left", padx=(0, 8))

naplo_keret = ctk.CTkFrame(naplo, fg_color=FEHER, corner_radius=12, border_width=1, border_color=KERET)
naplo_keret.pack(fill="both", expand=True, pady=(0, 8))
naplo_keret.grid_columnconfigure(0, weight=1)
naplo_keret.grid_rowconfigure(0, weight=1)
stilus = ttk.Style()
stilus.configure("Naplo.Treeview", font=("Segoe UI", 10), rowheight=32, background=FEHER, fieldbackground=FEHER, foreground=SZOVEG, borderwidth=0)
stilus.configure("Naplo.Treeview.Heading", font=("Segoe UI", 10, "bold"), padding=8)
stilus.map("Naplo.Treeview", background=[("selected", KEK)], foreground=[("selected", FEHER)])
tabla = ttk.Treeview(naplo_keret, show="headings", style="Naplo.Treeview")
tabla.tag_configure("paros", background="#F1F5F9")
tabla.tag_configure("paratlan", background=FEHER)
fuggoleges = ttk.Scrollbar(naplo_keret, orient="vertical", command=tabla.yview)
vizszintes = ttk.Scrollbar(naplo_keret, orient="horizontal", command=tabla.xview)
tabla.configure(yscrollcommand=fuggoleges.set, xscrollcommand=vizszintes.set)
tabla.grid(row=0, column=0, sticky="nsew", padx=(8, 0), pady=(8, 0))
fuggoleges.grid(row=0, column=1, sticky="ns", pady=(8, 0))
vizszintes.grid(row=1, column=0, sticky="ew", padx=(8, 0), pady=(0, 8))
ctk.CTkLabel(naplo, text="Forrás: meresi_naplo.csv • A táblázat a legutóbbi 500 mérést mutatja.", text_color=SZURKE, font=("Segoe UI", 11)).pack(anchor="w")

def naplo_betoltese():
    try:
        with open(naplo_utvonal, encoding="utf-8-sig", newline="") as fajl:
            olvaso = csv.reader(fajl, delimiter=";")
            fejlec = next(olvaso, [])
            sorok = [sor for sor in olvaso if fejlec and len(sor) == len(fejlec) and any(sor)]
    except FileNotFoundError:
        fejlec, sorok = [], []
    except (OSError, UnicodeError, csv.Error) as hiba:
        messagebox.showerror("Naplózási hiba", str(hiba), parent=ablak)
        return
    tabla.delete(*tabla.get_children())
    tabla["columns"] = [str(i) for i in range(len(fejlec))]
    for i, cim in enumerate(fejlec):
        tabla.heading(str(i), text=cim)
        tabla.column(str(i), width=max(125, len(cim)*8+24), minwidth=100, stretch=False, anchor="center")
    for i, sor in enumerate(reversed(sorok[-500:])):
        tabla.insert("", "end", values=sor, tags=("paros" if i % 2 == 0 else "paratlan",))
    naplo_db.configure(text=f"Összes mérés: {len(sorok):,}".replace(",", " "))
    naplo_statusz.configure(text=f"Megjelenítve: {min(len(sorok), 500)} mérés  |  Frissítve: {time.strftime('%H:%M:%S')}" if sorok else "Még nincs mentett mérés.")


# ==================================
# MQTT-KOMMUNIKÁCIÓ
# ==================================

def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        client.subscribe([(t, 1) for t in (TOPIC_BERUHAZAS,
            TOPIC_ELOTTE, TOPIC_UTANA, TOPIC_STATUSZ)])
        adat_sor.put(("allapot", "MQTT-kapcsolat aktív"))
    else:
        adat_sor.put(("allapot", "Kapcsolódási hiba"))


def on_disconnect(client, userdata, flags, reason_code, properties):
    adat_sor.put(("allapot", "MQTT-kapcsolat megszakadt"))


def on_message(client, userdata, msg):
    try:
        if msg.topic not in (TOPIC_BERUHAZAS, TOPIC_ELOTTE,
                             TOPIC_UTANA, TOPIC_STATUSZ):
            return
        adatok = json.loads(msg.payload.decode("utf-8"))
        adatok_ellenorzese(adatok, msg.topic)
        if msg.topic == TOPIC_STATUSZ:
            if not isinstance(adatok.get("futas_id"), str) or not adatok["futas_id"].strip():
                raise ValueError("Hiányzó futásazonosító")
            adat_sor.put(("publisher", adatok))
            return
        if msg.topic == TOPIC_BERUHAZAS:
            for mezo in ("megtakaritott_ido", "tenyleges_javulas", "teljesitmenyjavulas"):
                v = adatok[mezo]
                if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
                    raise ValueError(f"Hibás mező: {mezo}")
            adatok["meghibasodasok"] = adatok["meghibasodasok_elotte"]
        if ismetlodo_uzenet(msg.topic, adatok["uzenet_id"]):
            return
        adatok["kesleltetes"] = (time.time() - adatok["idobelyeg"]) * 1000
        adat_sor.put(("adat" if msg.topic == TOPIC_BERUHAZAS else msg.topic, adatok))
    except (ValueError, KeyError, TypeError, OverflowError) as hiba:
        print("Hibás MQTT-üzenet:", hiba)


# ==================================
# GAZDASÁGI SZÁMÍTÁSOK
# ==================================

def frissites(adatok):

    global aktualis_futas
    if aktualis_futas != adatok["futas_id"]:
        havi_eredmenyek.clear()
        havi_allasidok.clear()
        aktualis_futas = adatok["futas_id"]
    honap = adatok["honap"]
    elotte = adatok["allasido_elotte"]
    utana = adatok["allasido_utana"]

    havi_eredmenyek[honap] = adatok["havi_megtakaritas"]
    havi_allasidok[honap] = (elotte, utana)

    honapok = sorted(havi_eredmenyek)[-12:]
    for regi in list(havi_eredmenyek):
        if regi not in honapok:
            del havi_eredmenyek[regi]
            del havi_allasidok[regi]

    havi_atlag = sum(
        havi_eredmenyek[h] for h in honapok
    ) / len(honapok)

    eves_brutto = havi_atlag * 12
    eves_netto = eves_brutto - EVES_UZEMELTETES

    npv = -BERUHAZAS

    for ev in range(1, EVEK + 1):
        npv += eves_netto / (1 + DISZKONTRATA) ** ev

    megterules = (
        BERUHAZAS / eves_netto * 12
        if eves_netto > 0 else None
    )

    javulas = adatok.get(
        "tenyleges_javulas",
        (elotte - utana) / elotte * 100
        if elotte > 0 else 0
    )

    # Áttekintés
    mezok["netto"].configure(
        text=forint(eves_netto),
        text_color=ZOLD if eves_netto >= 0 else PIROS
    )

    mezok["npv"].configure(
        text=forint(npv),
        text_color=ZOLD if npv >= 0 else PIROS
    )

    mezok["megterules"].configure(
        text=szam(megterules) + " hónap"
        if megterules is not None
        else "Nem térül meg"
    )

    honap_felirat.configure(
        text=f"{honap}. szimulált hónap"
    )

    # Üzemi adatok
    mezok["gepek"].configure(text=str(adatok["gepek_szama"]))
    mezok["hibak"].configure(text=f"{adatok['meghibasodasok_elotte']} / {adatok['meghibasodasok_utana']}")
    mezok["javulas"].configure(text=szam(javulas) + "%")
    mezok["kesleltetes"].configure(
        text=szam(adatok["kesleltetes"]) + " ms"
    )
    mezok["elotte"].configure(text=szam(elotte) + " óra")
    mezok["utana"].configure(text=szam(utana) + " óra")
    mezok["ido"].configure(
        text=szam(adatok["megtakaritott_ido"]) + " óra"
    )
    mezok["honap"].configure(text=str(honap))

    mezok["ido"].configure(text_color=ZOLD if adatok["megtakaritott_ido"] >= 0 else PIROS)
    mezok["javulas"].configure(text_color=ZOLD if javulas >= 0 else PIROS)

    ax3.clear()
    diagram_stilus(ax3)
    ax3.plot(honapok, [havi_allasidok[h][0] for h in honapok],
             color="#94A3B8", marker="o", linewidth=2, label="Beruházás előtt")
    ax3.plot(honapok, [havi_allasidok[h][1] for h in honapok],
             color=KEK, marker="o", linewidth=2, label="Beruházás után")
    ax3.set_xticks(honapok)
    ax3.set_xlabel("Szimulált hónap", color=SZURKE)
    ax3.set_ylabel("Állásidő (óra)", color=SZURKE)
    ax3.set_ylim(bottom=0)
    ax3.legend(frameon=False, fontsize=9)
    fig3.tight_layout()
    canvas3.draw_idle()

    # Gazdasági adatok
    mezok["havi"].configure(
        text=forint(adatok["havi_megtakaritas"])
    )
    mezok["brutto"].configure(text=forint(eves_brutto))
    mezok["netto2"].configure(text=forint(eves_netto))

    mezok["netto2"].configure(text_color=ZOLD if eves_netto >= 0 else PIROS)
    mezok["gaz_npv"].configure(text=forint(npv), text_color=ZOLD if npv >= 0 else PIROS)
    mezok["gaz_megterules"].configure(text=szam(megterules) + " hónap" if megterules is not None else "Nem térül meg")

    ax5.clear()
    diagram_stilus(ax5)
    evek = list(range(EVEK + 1))
    egyszeru = [-BERUHAZAS + ev * eves_netto for ev in evek]
    diszkontalt = [-BERUHAZAS + sum(eves_netto / (1 + DISZKONTRATA) ** t for t in range(1, ev + 1)) for ev in evek]
    ax5.plot(evek, [v / 1e6 for v in egyszeru], color=KEK, marker="o", label="Egyszerű pénzáram")
    ax5.plot(evek, [v / 1e6 for v in diszkontalt], color=ZOLD, marker="o", label="Diszkontált pénzáram")
    ax5.axhline(0, color=SZURKE, linestyle="--", linewidth=1)
    ax5.set_xticks(evek)
    ax5.set_xlabel("Év", color=SZURKE)
    ax5.set_ylabel("Millió Ft", color=SZURKE)
    ax5.legend(frameon=False, fontsize=9)
    fig5.tight_layout()
    canvas5.draw_idle()

    # Állásidődiagram
    ax.clear()
    diagram_stilus(ax)

    oszlopok = ax.bar(
        ["Beruházás előtt", "Beruházás után"],
        [elotte, utana],
        color=["#CBD5E1", "#2563EB"],
        width=0.4
    )

    ax.bar_label(
        oszlopok,
        labels=[
            szam(elotte) + " óra",
            szam(utana) + " óra"
        ],
        padding=6,
        fontsize=11,
        color=SZOVEG
    )

    ax.set_ylim(0, max(elotte, utana, 1) * 1.3)
    ax.set_ylabel("Állásidő (óra)", color=SZURKE)

    fig.tight_layout()
    canvas.draw_idle()

    # Megtakarítási grafikon
    ax2.clear()
    diagram_stilus(ax2)

    ertekek = [havi_eredmenyek[h] for h in honapok]

    ax2.plot(
        honapok,
        ertekek,
        color=KEK,
        marker="o",
        linewidth=2
    )

    ax2.set_xticks(honapok)
    ax2.set_xlabel("Szimulált hónap", color=SZURKE)
    ax2.set_ylabel("Megtakarítás (Ft)", color=SZURKE)

    fig2.tight_layout()
    canvas2.draw_idle()

    # Döntés
    if npv > 0:
        dontes.configure(
            text="✓ A beruházás gazdaságilag kedvező",
            text_color=ZOLD
        )
    elif npv < 0:
        dontes.configure(
            text="A beruházás gazdaságilag nem kedvező",
            text_color=PIROS
        )
    else:
        dontes.configure(
            text="A beruházás a megtérülési határon van",
            text_color=SZURKE
        )

    # Naplózás
    try:
        naplozas(adatok, eves_netto, npv, megterules)
    except OSError as hiba:
        print("Naplózási hiba:", hiba)


def ellenorzes():
    global aktiv_statusz_futas, aktiv_publisher

    while not adat_sor.empty():

        tipus, tartalom = adat_sor.get()

        if tipus == "allapot":
            uzemi_allapot.configure(text="● " + tartalom,
                text_color=ZOLD if tartalom.endswith("aktív") else PIROS)
            allapot.configure(
                text="● " + tartalom,
                text_color=ZOLD
                if tartalom.endswith("aktív")
                else PIROS
            )
            if not tartalom.endswith("aktív"):
                aktiv_publisher = None
                publisher_allapot.configure(text="Publisher: ismeretlen", text_color=SZURKE)
        elif tipus == "publisher":
            aktiv_statusz_futas = tartalom["futas_id"]
            aktiv_publisher = tartalom["allapot"]
            publisher_allapot.configure(text="Publisher: " + aktiv_publisher,
                text_color=ZOLD if aktiv_publisher == "online" else PIROS)
        elif tipus in uzenet_szamlalo:
            uzenet_szamlalo[tipus] += 1
            uzemi_uzenetek.configure(text=f"Fogadott üzemi üzenetek – előtte: {uzenet_szamlalo[TOPIC_ELOTTE]} | utána: {uzenet_szamlalo[TOPIC_UTANA]}")
        elif tipus == "adat":
            if aktiv_statusz_futas is None or tartalom["futas_id"] == aktiv_statusz_futas:
                frissites(tartalom)

    ablak.after(200, ellenorzes)


# ==================================
# PROGRAM INDÍTÁSA
# ==================================

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)

client.on_connect = on_connect
client.on_disconnect = on_disconnect
client.on_message = on_message

client.reconnect_delay_set(min_delay=1, max_delay=30)
client.connect_async("localhost", 1883, 60)
client.loop_start()


def bezaras():
    client.disconnect()
    client.loop_stop()
    ablak.destroy()


ablak.protocol("WM_DELETE_WINDOW", bezaras)

oldal_megnyitasa("Áttekintés")
ellenorzes()
ablak.mainloop()