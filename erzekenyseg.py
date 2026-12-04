
import customtkinter as ctk
from tkinter import messagebox
import math

from koltsegek import (
    HARDVER,
    SZOFTVER,
    INTEGRACIO,
    BETANITAS,
    EVES_UZEMELTETES
)

HATTER = "#F8FAFC"
FEHER = "#FFFFFF"
SZOVEG = "#172033"
SZURKE = "#64748B"
KEK = "#2563EB"
ZOLD = "#059669"
PIROS = "#DC2626"
KERET = "#E2E8F0"


def erzekenyseg_ablak(szulo, atlag_elotte, atlag_utana):

    ablak = ctk.CTkToplevel(szulo)
    ablak.title("Érzékenységvizsgálat")
    ablak.geometry("1050x850")
    ablak.after(100, lambda: ablak.state("zoomed"))
    ablak.minsize(800, 600)
    ablak.configure(fg_color=HATTER)

    alap_javulas = (
        (atlag_elotte - atlag_utana)
        / atlag_elotte * 100
        if atlag_elotte > 0 else 0
    )

    def forint(ertek):
        return f"{ertek:,.0f}".replace(",", " ") + " Ft"

    def szam(ertek):
        return f"{ertek:.2f}".replace(".", ",")

    # Döntési panel
    dontes_panel = ctk.CTkFrame(
        ablak,
        fg_color=FEHER,
        corner_radius=12
    )
    dontes_panel.pack(side="bottom", fill="x", padx=25, pady=(0, 15))

    dontes_felirat = ctk.CTkLabel(
        dontes_panel,
        text="",
        font=("Segoe UI", 16, "bold")
    )
    dontes_felirat.pack(pady=15)

    # Görgethető tartalom
    tartalom = ctk.CTkScrollableFrame(
        ablak,
        fg_color=HATTER,
        corner_radius=0
    )
    tartalom.pack(
        fill="both", expand=True,
        padx=25, pady=15
    )

    # Fejléc
    ctk.CTkLabel(
        tartalom,
        text="Érzékenységvizsgálat",
        font=("Segoe UI", 28, "bold"),
        text_color=SZOVEG
    ).pack(anchor="w")

    ctk.CTkLabel(
        tartalom,
        text="Beruházási forgatókönyvek és gazdasági hatások elemzése",
        font=("Segoe UI", 12),
        text_color=SZURKE
    ).pack(anchor="w", pady=(0, 15))

    # Kiindulási adatok
    alap_panel = ctk.CTkFrame(
        tartalom,
        fg_color="#EFF6FF",
        corner_radius=12
    )
    alap_panel.pack(fill="x", pady=(0, 15))

    ctk.CTkLabel(
        alap_panel,
        text="Kiindulási állapot",
        font=("Segoe UI", 12, "bold"),
        text_color=KEK
    ).pack(anchor="w", padx=18, pady=(10, 0))

    ctk.CTkLabel(
        alap_panel,
        text=(
            f"Átlagos havi állásidő: "
            f"{szam(atlag_elotte)} óra"
            f"    |    "
            f"Jelenlegi javulás: {szam(alap_javulas)}%"
        ),
        font=("Segoe UI", 13),
        text_color=SZOVEG
    ).pack(anchor="w", padx=18, pady=(3, 12))

    # Paraméterek
    parameterek = ctk.CTkFrame(
        tartalom,
        fg_color="transparent"
    )
    parameterek.pack(fill="x")

    parameterek.grid_columnconfigure(
        0, weight=1, uniform="panel"
    )
    parameterek.grid_columnconfigure(
        1, weight=1, uniform="panel"
    )

    def panel_letrehozasa(cim, oszlop):

        panel = ctk.CTkFrame(
            parameterek,
            fg_color=FEHER,
            corner_radius=12,
            border_width=1,
            border_color=KERET
        )

        panel.grid(
            row=0, column=oszlop,
            sticky="nsew", padx=5, pady=5
        )

        ctk.CTkLabel(
            panel,
            text=cim,
            font=("Segoe UI", 17, "bold"),
            text_color=SZOVEG
        ).pack(anchor="w", padx=20, pady=(15, 10))

        return panel

    bal = panel_letrehozasa(
        "Beruházási költségek", 0
    )

    jobb = panel_letrehozasa(
        "Gazdasági paraméterek", 1
    )

    mezok = {}
    alapertekek = {}

    def mezo(szulo, nev, alapertelmezett):

        sor = ctk.CTkFrame(
            szulo,
            fg_color="transparent"
        )
        sor.pack(fill="x", padx=15, pady=1)

        ctk.CTkLabel(
            sor,
            text=nev,
            font=("Segoe UI", 12),
            text_color=SZURKE
        ).pack(anchor="w")

        beviteli_mezo = ctk.CTkEntry(
            sor,
            height=28,
            corner_radius=7,
            fg_color=HATTER,
            border_color=KERET,
            border_width=1,
            text_color=SZOVEG,
            font=("Segoe UI", 13)
        )

        beviteli_mezo.insert(
            0, str(alapertelmezett)
        )
        beviteli_mezo.pack(fill="x", pady=(2, 0))

        mezok[nev] = beviteli_mezo
        alapertekek[nev] = alapertelmezett

    # Beruházási költségek
    mezo(bal, "Hardver (Ft)", HARDVER)
    mezo(bal, "Szoftver (Ft)", SZOFTVER)
    mezo(bal, "Integráció (Ft)", INTEGRACIO)
    mezo(bal, "Betanítás (Ft)", BETANITAS)

    osszesen = ctk.CTkLabel(
        bal,
        text="Teljes beruházás: —",
        font=("Segoe UI", 15, "bold"),
        text_color=KEK
    )
    osszesen.pack(
        anchor="w", padx=20, pady=15
    )

    # Gazdasági paraméterek
    mezo(jobb, "Éves üzemeltetés (Ft)", EVES_UZEMELTETES)
    mezo(jobb, "Óránkénti veszteség (Ft)", 5000)
    mezo(jobb, "Diszkontráta (%)", 8)
    mezo(jobb, "Vizsgált évek száma", 5)
    mezo(
        jobb,
        "Állásidő-csökkenés (%)",
        round(alap_javulas, 2)
    )

    ctk.CTkLabel(
        jobb, text=""
    ).pack(pady=2)

    # Gombok helye
    gombok = ctk.CTkFrame(
        tartalom,
        fg_color="transparent"
    )
    gombok.pack(fill="x", pady=15)

    # Eredmények
    ctk.CTkLabel(
        tartalom,
        text="Számítási eredmények",
        font=("Segoe UI", 20, "bold"),
        text_color=SZOVEG
    ).pack(anchor="w", pady=(5, 8))

    eredmeny_keret = ctk.CTkFrame(
        tartalom,
        fg_color="transparent"
    )
    eredmeny_keret.pack(fill="x")

    for i in range(3):
        eredmeny_keret.grid_columnconfigure(
            i, weight=1, uniform="eredmeny"
        )

    eredmenyek = {}

    def eredmeny_kartya(cim, kulcs, sor, oszlop):

        kartya = ctk.CTkFrame(
            eredmeny_keret,
            fg_color=FEHER,
            corner_radius=12,
            border_width=1,
            border_color=KERET
        )

        kartya.grid(
            row=sor, column=oszlop,
            sticky="nsew", padx=5, pady=5
        )

        ctk.CTkLabel(
            kartya,
            text=cim,
            font=("Segoe UI", 12),
            text_color=SZURKE
        ).pack(anchor="w", padx=18, pady=(12, 2))

        ertek = ctk.CTkLabel(
            kartya,
            text="—",
            font=("Segoe UI", 21, "bold"),
            text_color=SZOVEG
        )

        ertek.pack(
            anchor="w", padx=18, pady=(0, 12)
        )

        eredmenyek[kulcs] = ertek

    eredmeny_kartya("Éves nettó megtakarítás", "netto", 0, 0)
    eredmeny_kartya("Nettó jelenérték", "npv", 0, 1)
    eredmeny_kartya("Megtérülési idő", "megterules", 0, 2)
    eredmeny_kartya("Új havi állásidő", "allasido", 1, 0)
    eredmeny_kartya("Szükséges állásidő-csökkenés", "minimum_ora", 1, 1)
    eredmeny_kartya("Minimálisan szükséges javulás", "minimum_szazalek", 1, 2)

    def beolvasas(nev):
        return float(
            mezok[nev].get().strip()
            .replace(" ", "").replace(",", ".")
        )

    # Gazdasági számítások
    def szamitas():

        try:
            hardver = beolvasas("Hardver (Ft)")
            szoftver = beolvasas("Szoftver (Ft)")
            integracio = beolvasas("Integráció (Ft)")
            betanitas = beolvasas("Betanítás (Ft)")

            beruhazas = (
                hardver + szoftver
                + integracio + betanitas
            )

            uzemeltetes = beolvasas(
                "Éves üzemeltetés (Ft)"
            )

            veszteseg = beolvasas(
                "Óránkénti veszteség (Ft)"
            )

            rata = beolvasas(
                "Diszkontráta (%)"
            ) / 100

            evek = int(
                mezok["Vizsgált évek száma"].get()
            )

            javulas = beolvasas(
                "Állásidő-csökkenés (%)"
            )

            if not all(math.isfinite(x) for x in [
                hardver, szoftver, integracio,
                betanitas, beruhazas, uzemeltetes,
                veszteseg, rata, javulas
            ]):
                raise ValueError

            if (
                min(
                    hardver, szoftver,
                    integracio, betanitas
                ) < 0
                or uzemeltetes < 0
                or veszteseg <= 0
                or rata < 0
                or not 1 <= evek <= 100
                or not 0 <= javulas <= 100
            ):
                raise ValueError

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
                (1 + rata) ** (-ev)
                for ev in range(1, evek + 1)
            )

            npv = (
                -beruhazas + eves_netto * faktor
            )

            minimum_orak = (
                beruhazas / faktor + uzemeltetes
            ) / (12 * veszteseg)

            minimum_szazalek = (
                minimum_orak / atlag_elotte * 100
                if atlag_elotte > 0 else None
            )

            if eves_netto > 0:
                megterules = (
                    szam(
                        beruhazas / eves_netto * 12
                    ) + " hónap"
                )
            else:
                megterules = "Nem térül meg"

            # Eredmények frissítése
            osszesen.configure(
                text=(
                    "Teljes beruházás: "
                    + forint(beruhazas)
                )
            )

            eredmenyek["netto"].configure(
                text=forint(eves_netto),
                text_color=(
                    ZOLD if eves_netto >= 0 else PIROS
                )
            )

            eredmenyek["npv"].configure(
                text=forint(npv),
                text_color=ZOLD if npv >= 0 else PIROS
            )

            eredmenyek["megterules"].configure(
                text=megterules,
                text_color=(
                    SZOVEG if eves_netto > 0 else PIROS
                )
            )

            eredmenyek["allasido"].configure(
                text=szam(uj_allasido) + " óra"
            )

            eredmenyek["minimum_ora"].configure(
                text=szam(minimum_orak) + " óra"
            )

            eredmenyek["minimum_szazalek"].configure(
                text=(
                    szam(minimum_szazalek) + "%"
                    if minimum_szazalek is not None
                    else "Nem számítható"
                ),
                text_color=(
                    PIROS
                    if minimum_szazalek is not None
                    and minimum_szazalek > 100
                    else SZOVEG
                )
            )

            # Döntés
            if abs(npv) < 0.01:

                dontes_panel.configure(
                    fg_color="#EFF6FF"
                )

                dontes_felirat.configure(
                    text="A beruházás a megtérülési határon van",
                    text_color=KEK
                )

            elif npv > 0:

                dontes_panel.configure(
                    fg_color="#DCFCE7"
                )

                dontes_felirat.configure(
                    text="✓ A beruházás gazdaságilag kedvező",
                    text_color=ZOLD
                )

            else:

                dontes_panel.configure(
                    fg_color="#FEE2E2"
                )

                dontes_felirat.configure(
                    text="✕ A beruházás gazdaságilag nem kedvező",
                    text_color=PIROS
                )

        except (
            ValueError,
            OverflowError,
            ZeroDivisionError
        ):
            messagebox.showerror(
                "Hibás adatok",
                "Ellenőrizd a megadott értékeket!",
                parent=ablak
            )

    # Alapértékek visszaállítása
    def visszaallitas():

        for nev, ertek in alapertekek.items():
            mezok[nev].delete(0, "end")
            mezok[nev].insert(0, str(ertek))

        szamitas()

    ctk.CTkButton(
        gombok,
        text="Számítás",
        command=szamitas,
        height=42,
        width=180,
        corner_radius=8,
        fg_color=KEK,
        font=("Segoe UI", 13, "bold")
    ).pack(side="left", padx=5)

    ctk.CTkButton(
        gombok,
        text="Alapértékek visszaállítása",
        command=visszaallitas,
        height=42,
        corner_radius=8,
        fg_color=FEHER,
        text_color=SZOVEG,
        border_width=1,
        border_color=KERET,
        hover_color="#F1F5F9",
        font=("Segoe UI", 12)
    ).pack(side="left", padx=5)

    szamitas()
