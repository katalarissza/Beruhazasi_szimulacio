
from naplozas import naplozas
from erzekenyseg import erzekenyseg_ablak
import tkinter as tk
from tkinter import messagebox
import json
import time
import queue
import paho.mqtt.client as mqtt

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# Gazdasági beállítások
from koltsegek import BERUHAZAS, EVES_UZEMELTETES

DISZKONTRATA = 0.08
EVEK = 5


adat_sor = queue.Queue()
havi_eredmenyek = {}
havi_allasidok = {}

# Grafikus ablak
ablak = tk.Tk()
ablak.title("Beruházási döntéstámogató rendszer")
ablak.geometry("900x650")
ablak.configure(bg="#eef2f6")

tk.Label(
    ablak,
    text="Beruházási döntéstámogató rendszer",
    font=("Arial", 22, "bold"),
    bg="#eef2f6",
    fg="#17365d"
).pack(pady=8)

allapot = tk.Label(
    ablak,
    text="Kapcsolódás az MQTT Brokerhez...",
    font=("Arial", 11),
    bg="#eef2f6"
)
allapot.pack()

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

tk.Button(
    ablak,
    text="Érzékenységvizsgálat",
    command=erzekenyseg_megnyitasa,
    font=("Arial", 11, "bold"),
    bg="#17365d",
    fg="white",
    padx=20,
    pady=5
).pack(pady=5)

# Eredmények megjelenítése
keret = tk.Frame(ablak, bg="#eef2f6")
keret.pack(pady=5, fill="x", padx=25)

mezok = {}

def kartya(nev, sor, oszlop):
    doboz = tk.Frame(
        keret, bg="white", padx=10, pady=5
    )

    doboz.grid(
        row=sor, column=oszlop,
        padx=6, pady=5, sticky="nsew"
    )

    tk.Label(
        doboz,
        text=nev,
        font=("Arial", 11),
        bg="white"
    ).pack()

    ertek = tk.Label(
        doboz,
        text="-",
        font=("Arial", 19, "bold"),
        fg="#17365d",
        bg="white"
    )

    ertek.pack(pady=3)
    mezok[nev] = ertek

keret.columnconfigure(0, weight=1)
keret.columnconfigure(1, weight=1)

kartya("Beruházási költség", 0, 0)
kartya("Éves nettó megtakarítás", 0, 1)
kartya("Megtérülési idő", 1, 0)
kartya("Nettó jelenérték", 1, 1)

# Alsó információs feliratok
dontes = tk.Label(
    ablak,
    text="",
    font=("Arial", 13, "bold"),
    bg="#eef2f6"
)
dontes.pack(side="bottom", pady=5)

informacio = tk.Label(
    ablak,
    text="Várakozás az adatokra...",
    font=("Arial", 10),
    bg="#eef2f6"
)
informacio.pack(side="bottom", pady=5)

# Diagram
fig = Figure(figsize=(7, 2), dpi=100)
ax = fig.add_subplot(111)

canvas = FigureCanvasTkAgg(fig, master=ablak)
canvas.get_tk_widget().pack(
    fill="both", expand=True, padx=25
)

def forint(ertek):
    return f"{ertek:,.0f}".replace(",", " ") + " Ft"

# MQTT kapcsolat
def on_connect(client, userdata, flags,
               reason_code, properties):

    if reason_code == 0:
        client.subscribe("gyar/beruhazas", qos=1)
        adat_sor.put(
            ("allapot", "MQTT-kapcsolat aktív")
        )
    else:
        adat_sor.put(
            ("allapot", "Kapcsolódási hiba")
        )

def on_disconnect(client, userdata, flags,
                  reason_code, properties):

    adat_sor.put(
        ("allapot", "MQTT-kapcsolat megszakadt")
    )

def on_message(client, userdata, msg):
    adatok = json.loads(msg.payload.decode("utf-8"))

    adatok["kesleltetes"] = (
        time.time() - adatok["idobelyeg"]
    ) * 1000

    adat_sor.put(("adat", adatok))

# Gazdasági számítások
def frissites(adatok):

    honap = adatok["honap"]

    havi_eredmenyek[honap] = adatok["havi_megtakaritas"]

    havi_allasidok[honap] = (
        adatok["allasido_elotte"],
        adatok["allasido_utana"]
    )

    utolso_honapok = sorted(havi_eredmenyek)[-12:]

    havi_atlag = sum(
        havi_eredmenyek[h] for h in utolso_honapok
    ) / len(utolso_honapok)

    eves_netto = havi_atlag * 12 - EVES_UZEMELTETES

    npv = -BERUHAZAS

    for ev in range(1, EVEK + 1):
        npv += eves_netto / (1 + DISZKONTRATA) ** ev

    megterules = (
        BERUHAZAS / eves_netto * 12
        if eves_netto > 0 else None
    )

    mezok["Beruházási költség"].config(
        text=forint(BERUHAZAS)
    )

    mezok["Éves nettó megtakarítás"].config(
        text=forint(eves_netto)
    )

    mezok["Megtérülési idő"].config(
        text=f"{megterules:.2f} hónap"
        if megterules is not None
        else "Nem térül meg"
    )

    mezok["Nettó jelenérték"].config(
        text=forint(npv)
    )

    # Naplózás
    try:
        naplozas(adatok, eves_netto, npv, megterules)
    except OSError as hiba:
        print("Naplózási hiba:", hiba)

    # Állásidő diagram
    ax.clear()

    ertekek = [
        adatok["allasido_elotte"],
        adatok["allasido_utana"]
    ]

    oszlopok = ax.bar(
        ["Beruházás előtt", "Beruházás után"],
        ertekek,
        color=["#d96c4a", "#35a276"]
    )

    ax.bar_label(oszlopok, fmt="%.2f")
    ax.set_ylabel("Állásidő (óra)")
    ax.set_title("Havi gépállásidő összehasonlítása")
    ax.set_ylim(0, max(ertekek + [1]) * 1.25)

    fig.tight_layout()
    canvas.draw()

    javulas = adatok.get("tenyleges_javulas", 0)

    informacio.config(
        text=(
            f"Hónap: {honap} | "
            f"Gépek: {adatok['gepek_szama']} | "
            f"Hibák: {adatok['meghibasodasok']} | "
            f"Javulás: {javulas:.2f}% | "
            f"Késleltetés: "
            f"{adatok['kesleltetes']:.2f} ms"
        )
    )

    if npv > 0:
        dontes.config(
            text="A beruházás gazdaságilag kedvező.",
            fg="green"
        )
    elif npv < 0:
        dontes.config(
            text="A beruházás gazdaságilag nem kedvező.",
            fg="red"
        )
    else:
        dontes.config(
            text="A beruházás a megtérülési határon van.",
            fg="#17365d"
        )

def ellenorzes():
    while not adat_sor.empty():
        tipus, tartalom = adat_sor.get()

        if tipus == "allapot":
            allapot.config(
                text=tartalom,
                fg="green"
                if tartalom.endswith("aktív")
                else "red"
            )
        else:
            frissites(tartalom)

    ablak.after(200, ellenorzes)

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_connect = on_connect
client.on_disconnect = on_disconnect
client.on_message = on_message

client.connect("localhost", 1883, 60)
client.loop_start()

def bezaras():
    client.disconnect()
    client.loop_stop()
    ablak.destroy()

ablak.protocol("WM_DELETE_WINDOW", bezaras)

ellenorzes()
ablak.mainloop()
