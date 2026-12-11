
import csv
import random
import statistics as stat
import math
from pathlib import Path
from scipy import stats

from szimulacio import (
    szimulacio,
    uzemi_szimulacio,
    GEPEK_SZAMA,
    MUNKANAPOK,
    NAPI_MUNKAIDO,
    MEGHIBASODASI_ESELY,
    JAVITASI_IDO_MIN,
    JAVITASI_IDO_MAX
)

ISMETLESEK = 1000
VELETLEN_MAG = 2026

BERUHAZAS = 1000000
EVES_UZEMELTETES = 100000
DISZKONTRATA = 0.08
EVEK = 5

rng = random.Random(VELETLEN_MAG)

elotte = []
utana = []
kulonbseg = []
npv_ertekek = []
kontroll = []
referencia = []
eredmenyek = []


def konfidenciaintervallum(adatok):
    atlag = stat.mean(adatok)
    standard_hiba = (
        stat.stdev(adatok) / math.sqrt(len(adatok))
    )

    kritikus_t = stats.t.ppf(
        0.975, len(adatok) - 1
    )

    hibahatar = kritikus_t * standard_hiba

    return (
        atlag - hibahatar,
        atlag + hibahatar
    )


# Fuggetlen szimulacios ismetlesek
for i in range(ISMETLESEK):

    seed = rng.getrandbits(64)

    adat = szimulacio(seed=seed)

    a = adat["allasido_elotte"]
    b = adat["allasido_utana"]

    elotte.append(a)
    utana.append(b)
    kulonbseg.append(a - b)

    # Gazdasagi eredmenyek
    havi = adat["havi_megtakaritas"]
    eves_netto = havi * 12 - EVES_UZEMELTETES

    npv = -BERUHAZAS + sum(
        eves_netto / (1 + DISZKONTRATA) ** ev
        for ev in range(1, EVEK + 1)
    )

    npv_ertekek.append(npv)

    eredmenyek.append([
        i + 1,
        seed,
        a,
        b,
        round(a - b, 2),
        havi,
        round(npv, 2)
    ])

    # Kontrollvizsgalat:
    # Mindket esetben azonos parameterek
    kontroll_a, _ = uzemi_szimulacio(
        MEGHIBASODASI_ESELY,
        JAVITASI_IDO_MIN,
        JAVITASI_IDO_MAX,
        random.Random(rng.getrandbits(64))
    )

    kontroll_b, _ = uzemi_szimulacio(
        MEGHIBASODASI_ESELY,
        JAVITASI_IDO_MIN,
        JAVITASI_IDO_MAX,
        random.Random(rng.getrandbits(64))
    )

    kontroll.append(kontroll_a - kontroll_b)

    # Elmeleti referencia ellenorzese:
    # Pontosan 1 oras javitasi ido
    ref, _ = uzemi_szimulacio(
        MEGHIBASODASI_ESELY,
        1,
        1,
        random.Random(rng.getrandbits(64))
    )

    referencia.append(ref)


# Leiro statisztika
print("=" * 60)
print("STATISZTIKAI MODELLVIZSGALAT")
print("=" * 60)

print(f"Ismetlesek szama: {ISMETLESEK}")
print(f"Veletlenszam-mag: {VELETLEN_MAG}")

print("\nMutato                 Elotte       Utana")
print("-" * 45)

mutatok = [
    ("Atlag", stat.mean),
    ("Median", stat.median),
    ("Szoras", stat.stdev),
    ("Minimum", min),
    ("Maximum", max)
]

for nev, fuggveny in mutatok:
    print(
        f"{nev:<20}"
        f"{fuggveny(elotte):>10.2f}"
        f"{fuggveny(utana):>12.2f}"
    )


# Allasido-csokkenes
atlag_csokkenes = stat.mean(kulonbseg)

szazalek = (
    atlag_csokkenes / stat.mean(elotte) * 100
)

also, felso = konfidenciaintervallum(kulonbseg)

print("\nALLASIDO-CSOKKENES")
print("-" * 45)

print(
    f"Atlagos csokkenes: "
    f"{atlag_csokkenes:.2f} ora"
)

print(f"Szazalekos csokkenes: {szazalek:.2f}%")

print(
    f"Kulonbsegek szorasa: "
    f"{stat.stdev(kulonbseg):.2f} ora"
)

print(
    f"95%-os konfidenciaintervallum: "
    f"{also:.2f} - {felso:.2f} ora"
)


# Paros t-proba
t_ertek, p_ertek = stats.ttest_rel(
    elotte, utana
)

print("\nPAROS T-PROBA")
print("-" * 45)

print(f"t-ertek: {t_ertek:.2f}")
print(f"Szabadsagfok: {ISMETLESEK - 1}")
print("Szignifikanciaszint: 0.05")

if p_ertek < 0.001:
    print("p-ertek: < 0.001")
else:
    print(f"p-ertek: {p_ertek:.6f}")

if p_ertek < 0.05:
    print("Szignifikans kulonbseg a modellen belul.")
else:
    print("Nincs szignifikans kulonbseg.")


# Kontrollvizsgalat
kontroll_t, kontroll_p = stats.ttest_1samp(
    kontroll, 0
)

k_also, k_felso = konfidenciaintervallum(
    kontroll
)

print("\nKONTROLLVIZSGALAT")
print("-" * 45)

print(
    f"Atlagos kulonbseg: "
    f"{stat.mean(kontroll):.2f} ora"
)

print(f"p-ertek: {kontroll_p:.6f}")

print(
    f"95%-os konfidenciaintervallum: "
    f"{k_also:.2f} - {k_felso:.2f} ora"
)

if kontroll_p >= 0.05:
    print("Nem mutathato ki szisztematikus elteres.")
else:
    print("A kontrollvizsgalat elterest jelez.")


# Elmeleti referencia
osszes_uzemora = (
    GEPEK_SZAMA * MUNKANAPOK * NAPI_MUNKAIDO
)

elmeleti = (
    osszes_uzemora * MEGHIBASODASI_ESELY
)

szimulalt = stat.mean(referencia)

r_also, r_felso = konfidenciaintervallum(
    referencia
)

elteres = (
    abs(szimulalt - elmeleti) / elmeleti * 100
)

print("\nELMELETI REFERENCIA ELLENORZESE")
print("-" * 45)

print("Rogzitett javitasi ido: 1 ora")
print(f"Elmeleti allasido: {elmeleti:.2f} ora")
print(f"Szimulalt allasido: {szimulalt:.2f} ora")
print(f"Relativ elteres: {elteres:.2f}%")

print(
    f"95%-os konfidenciaintervallum: "
    f"{r_also:.2f} - {r_felso:.2f} ora"
)

if r_also <= elmeleti <= r_felso:
    print("A referencia az intervallumba esik.")
else:
    print("A referencia az intervallumon kivul esik.")


# Gazdasagi kockazat
kedvezotlen = sum(
    1 for npv in npv_ertekek if npv < 0
)

romlas = sum(
    1 for ertek in kulonbseg if ertek < 0
)

print("\nGAZDASAGI KOCKAZAT")
print("-" * 45)

print(
    f"Atlagos NPV: "
    f"{stat.mean(npv_ertekek):.0f} Ft"
)

print(
    f"Minimum NPV: {min(npv_ertekek):.0f} Ft"
)

print(
    f"Maximum NPV: {max(npv_ertekek):.0f} Ft"
)

print(
    f"Negativ NPV aranya: "
    f"{kedvezotlen / ISMETLESEK * 100:.2f}%"
)

print(
    f"Allasido-novekedes aranya: "
    f"{romlas / ISMETLESEK * 100:.2f}%"
)


# Eredmenyek mentese
fajl = (
    Path(__file__).parent
    / "statisztikai_eredmenyek_v2.csv"
)

with open(
    fajl, "w", newline="", encoding="utf-8-sig"
) as f:

    iro = csv.writer(f, delimiter=";")

    iro.writerow([
        "Futtatas",
        "Veletlenszam-mag",
        "Allasido elotte (ora)",
        "Allasido utana (ora)",
        "Megtakaritott ido (ora)",
        "Havi megtakaritas (Ft)",
        "NPV (Ft)"
    ])

    iro.writerows(eredmenyek)


print("\nKORLATOZASOK")
print("-" * 45)

print("Az eredmenyek szimulalt adatokon alapulnak.")
print("A beruhazas utani parameterek feltetelezesek.")
print("A vizsgalat nem igazol valos uzemi hatekonysagot.")
print("Az elmeleti referencia egyszerusitett esetre vonatkozik.")
print("Az NPV egy szimulalt honap evesitesen alapul.")

print(f"\nEredmenyek mentve: {fajl.name}")
print("=" * 60)
