
import csv
import os
from datetime import datetime

FAJLNEV = "meresi_naplo.csv"


def naplozas(adatok, eves_netto, npv, megterules):

    uj_fajl = (
        not os.path.exists(FAJLNEV)
        or os.path.getsize(FAJLNEV) == 0
    )

    with open(
        FAJLNEV, "a",
        newline="", encoding="utf-8-sig"
    ) as fajl:

        iro = csv.writer(fajl, delimiter=";")

        if uj_fajl:
            iro.writerow([
                "Mérés időpontja",
                "Szimulált hónap",
                "Gépek száma",
                "Meghibásodások száma",
                "Állásidő előtte (óra)",
                "Állásidő utána (óra)",
                "Megtakarított idő (óra)",
                "Havi bruttó megtakarítás (Ft)",
                "Éves nettó megtakarítás (Ft)",
                "Megtérülési idő (hónap)",
                "Nettó jelenérték (Ft)",
                "Késleltetés (ms)",
                "Gazdasági döntés"
            ])

        iro.writerow([
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            adatok["honap"],
            adatok["gepek_szama"],
            adatok["meghibasodasok"],
            adatok["allasido_elotte"],
            adatok["allasido_utana"],
            adatok["megtakaritott_ido"],
            adatok["havi_megtakaritas"],
            round(eves_netto, 2),
            round(megterules, 2)
            if megterules is not None else "Nem térül meg",
            round(npv, 2),
            round(adatok["kesleltetes"], 2),
            "Kedvező" if npv > 0 else
            "Nem kedvező" if npv < 0 else
            "Megtérülési határ"
        ])
