
import tkinter as tk
from tkinter import messagebox
import math

from koltsegek import (
    HARDVER,
    SZOFTVER,
    INTEGRACIO,
    BETANITAS,
    EVES_UZEMELTETES
)


def erzekenyseg_ablak(szulo, atlag_elotte, atlag_utana):

    ablak = tk.Toplevel(szulo)
    ablak.title("Érzékenységvizsgálat")
    ablak.geometry("800x650")
    ablak.configure(bg="#eef2f6")

    alap_javulas = (
        (atlag_elotte - atlag_utana)
        / atlag_elotte * 100
        if atlag_elotte > 0 else 0
    )

    tk.Label(
        ablak,
        text="Érzékenységvizsgálat",
        font=("Arial", 22, "bold"),
        bg="#eef2f6",
        fg="#17365d"
    ).pack(pady=10)

    tk.Label(
        ablak,
        text=f"Átlagos havi állásidő: {atlag_elotte:.2f} óra",
        font=("Arial", 11),
        bg="#eef2f6"
    ).pack(pady=5)

    keret = tk.Frame(ablak, bg="#eef2f6")
    keret.pack(padx=20, pady=5, fill="x")

    bal = tk.LabelFrame(
        keret,
        text="Beruházási költségek",
        font=("Arial", 12, "bold"),
        bg="#eef2f6",
        fg="#17365d",
        padx=15,
        pady=10
    )
    bal.pack(side="left", fill="both", expand=True, padx=5)

    jobb = tk.LabelFrame(
        keret,
        text="Gazdasági paraméterek",
        font=("Arial", 12, "bold"),
        bg="#eef2f6",
        fg="#17365d",
        padx=15,
        pady=10
    )
    jobb.pack(side="left", fill="both", expand=True, padx=5)

    mezok = {}

    def mezo(szulo, nev, alapertelmezett):

        tk.Label(
            szulo,
            text=nev,
            bg="#eef2f6",
            font=("Arial", 10)
        ).pack()

        beviteli_mezo = tk.Entry(
            szulo,
            font=("Arial", 11),
            justify="center"
        )

        beviteli_mezo.insert(0, str(alapertelmezett))
        beviteli_mezo.pack(pady=3)

        mezok[nev] = beviteli_mezo

    # Beruházási költségek
    mezo(bal, "Hardver (Ft)", HARDVER)
    mezo(bal, "Szoftver (Ft)", SZOFTVER)
    mezo(bal, "Integráció (Ft)", INTEGRACIO)
    mezo(bal, "Betanítás (Ft)", BETANITAS)

    osszesen = tk.Label(
        bal,
        text="Teljes beruházás: -",
        font=("Arial", 11, "bold"),
        bg="#eef2f6",
        fg="#17365d"
    )
    osszesen.pack(pady=10)

    # Gazdasági paraméterek
    mezo(jobb, "Éves üzemeltetés (Ft)", EVES_UZEMELTETES)
    mezo(jobb, "Óránkénti veszteség (Ft)", 5000)
    mezo(jobb, "Diszkontráta (%)", 8)
    mezo(jobb, "Vizsgált évek száma", 5)
    mezo(jobb, "Állásidő-csökkenés (%)", round(alap_javulas, 2))

    eredmeny = tk.Label(
        ablak,
        text="",
        font=("Arial", 11),
        bg="#eef2f6",
        justify="left"
    )

    def forint(ertek):
        return f"{ertek:,.0f}".replace(",", " ") + " Ft"

    def szamitas():

        try:
            hardver = float(mezok["Hardver (Ft)"].get())
            szoftver = float(mezok["Szoftver (Ft)"].get())
            integracio = float(mezok["Integráció (Ft)"].get())
            betanitas = float(mezok["Betanítás (Ft)"].get())

            beruhazas = (
                hardver + szoftver + integracio + betanitas
            )

            uzemeltetes = float(
                mezok["Éves üzemeltetés (Ft)"].get()
            )

            veszteseg = float(
                mezok["Óránkénti veszteség (Ft)"].get()
            )

            rata = float(
                mezok["Diszkontráta (%)"].get()
            ) / 100

            evek = int(
                mezok["Vizsgált évek száma"].get()
            )

            javulas = float(
                mezok["Állásidő-csökkenés (%)"].get()
            )

            if not all(math.isfinite(x) for x in [
                hardver, szoftver, integracio, betanitas,
                beruhazas, uzemeltetes, veszteseg, rata, javulas
            ]):
                raise ValueError

            if (
                min(hardver, szoftver, integracio, betanitas) < 0
                or uzemeltetes < 0
                or veszteseg <= 0
                or rata < 0
                or not 1 <= evek <= 100
                or not 0 <= javulas <= 100
            ):
                raise ValueError

            osszesen.config(
                text=f"Teljes beruházás: {forint(beruhazas)}"
            )

            megtakaritott_orak = (
                atlag_elotte * javulas / 100
            )

            uj_allasido = (
                atlag_elotte - megtakaritott_orak
            )

            eves_netto = (
                megtakaritott_orak
                * veszteseg * 12
                - uzemeltetes
            )

            faktor = sum(
                1 / (1 + rata) ** ev
                for ev in range(1, evek + 1)
            )

            npv = -beruhazas + eves_netto * faktor

            minimum_orak = (
                beruhazas / faktor + uzemeltetes
            ) / (12 * veszteseg)

            minimum_szazalek = (
                minimum_orak / atlag_elotte * 100
                if atlag_elotte > 0 else None
            )

            minimum_szoveg = (
                f"{minimum_szazalek:.2f}%"
                if minimum_szazalek is not None
                else "Nem számítható"
            )

            if eves_netto > 0:
                megterules = (
                    f"{beruhazas / eves_netto * 12:.2f} hónap"
                )
            else:
                megterules = "Nem térül meg"

            if abs(npv) < 0.01:
                dontes = "Megtérülési határ"
                szin = "#17365d"
            elif npv > 0:
                dontes = "Gazdaságilag kedvező"
                szin = "green"
            else:
                dontes = "Gazdaságilag nem kedvező"
                szin = "red"

            eredmeny.config(
                text=(
                    f"Új havi állásidő: {uj_allasido:.2f} óra\n"
                    f"Éves nettó megtakarítás: {forint(eves_netto)}\n"
                    f"Megtérülési idő: {megterules}\n"
                    f"Nettó jelenérték: {forint(npv)}\n"
                    f"Szükséges havi állásidő-csökkenés: "
                    f"{minimum_orak:.2f} óra\n"
                    f"Minimálisan szükséges javulás: "
                    f"{minimum_szoveg}\n"
                    f"Döntés: {dontes}"
                ),
                fg=szin
            )

        except (ValueError, OverflowError, ZeroDivisionError):
            messagebox.showerror(
                "Hiba",
                "Ellenőrizd a megadott értékeket!",
                parent=ablak
            )

    tk.Button(
        ablak,
        text="Számítás",
        command=szamitas,
        font=("Arial", 12, "bold"),
        bg="#17365d",
        fg="white",
        padx=25,
        pady=5
    ).pack(pady=10)

    eredmeny.pack(pady=5)

    szamitas()
