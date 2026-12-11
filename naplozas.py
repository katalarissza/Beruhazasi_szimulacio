
import csv
import os
from datetime import datetime

FAJLNEV = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "meresi_naplo_v2.csv"
)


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
                "Futtatás azonosítója",
                "Üzenet azonosítója",
                "Modell verziója",
                "Szimulált hónap",
                "Gépek száma",
                "Meghibásodások előtte",
                "Meghibásodások utána",
                "Állásidő előtte (óra)",
                "Állásidő utána (óra)",
                "Megtakarított idő (óra)",
                "Állásidő-csökkenés (%)",
                "Havi bruttó megtakarítás (Ft)",
                "Éves nettó megtakarítás (Ft)",
                "Megtérülési idő (hónap)",
                "Nettó jelenérték (Ft)",
                "Késleltetés (ms)",
                "Gazdasági döntés"
            ])

        iro.writerow([
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            adatok["futas_id"],
            adatok["uzenet_id"],
            adatok["modell_verzio"],
            adatok["honap"],
            adatok["gepek_szama"],
            adatok["meghibasodasok_elotte"],
            adatok["meghibasodasok_utana"],
            adatok["allasido_elotte"],
            adatok["allasido_utana"],
            adatok["megtakaritott_ido"],
            adatok["tenyleges_javulas"],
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
