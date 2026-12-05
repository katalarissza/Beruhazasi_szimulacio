
import csv
import statistics as stat
import math
from pathlib import Path
from scipy import stats

# Mérési napló beolvasása
fajl = Path(__file__).parent / "meresi_naplo.csv"

with open(fajl, encoding="utf-8-sig", newline="") as f:
    adatok = list(csv.DictReader(f, delimiter=";"))

elotte = [
    float(sor["Állásidő előtte (óra)"])
    for sor in adatok
]

utana = [
    float(sor["Állásidő utána (óra)"])
    for sor in adatok
]

kulonbseg = [
    a - b for a, b in zip(elotte, utana)
]

n = len(adatok)

# Leíró statisztika
print("=" * 60)
print("STATISZTIKAI VALIDÁLÁS")
print("=" * 60)

print(f"Mérések száma: {n}")

print("\nMutató                 Előtte       Utána")
print("-" * 45)

mutatok = [
    ("Átlag", stat.mean),
    ("Medián", stat.median),
    ("Szórás", stat.stdev),
    ("Minimum", min),
    ("Maximum", max)
]

for nev, fuggveny in mutatok:
    print(
        f"{nev:<20}"
        f"{fuggveny(elotte):>10.2f}"
        f"{fuggveny(utana):>12.2f}"
    )

# Állásidő-csökkenés
atlag_csokkenes = stat.mean(kulonbseg)
szoras = stat.stdev(kulonbseg)

szazalek = (
    atlag_csokkenes / stat.mean(elotte) * 100
)

print("\nÁLLÁSIDŐ-CSÖKKENÉS")
print("-" * 45)
print(f"Átlagos csökkenés: {atlag_csokkenes:.2f} óra")
print(f"Százalékos csökkenés: {szazalek:.2f}%")
print(f"Különbségek szórása: {szoras:.2f} óra")

# Adatminőség ellenőrzése
egyedi_sorok = {
    tuple(sor.values()) for sor in adatok
}

honapok = {
    sor["Szimulált hónap"] for sor in adatok
}

print("\nADATMINŐSÉG")
print("-" * 45)
print(f"Ismétlődő teljes sorok: {n - len(egyedi_sorok)}")
print(f"Ismétlődő hónapsorszámok: {n - len(honapok)}")

# Páros t-próba
t_ertek, p_ertek = stats.ttest_rel(elotte, utana)

# 95%-os konfidenciaintervallum
standard_hiba = szoras / math.sqrt(n)
kritikus_t = stats.t.ppf(0.975, n - 1)

also = atlag_csokkenes - kritikus_t * standard_hiba
felso = atlag_csokkenes + kritikus_t * standard_hiba

print("\nPÁROS T-PRÓBA")
print("-" * 45)
print(f"t-érték: {t_ertek:.2f}")
print(f"Szabadságfok: {n - 1}")
print("Szignifikanciaszint: 0.05")

if p_ertek < 0.001:
    print("p-érték: < 0.001")
else:
    print(f"p-érték: {p_ertek:.6f}")

print(
    f"95%-os konfidenciaintervallum: "
    f"{also:.2f} - {felso:.2f} óra"
)

if p_ertek < 0.05:
    print("Eredmény: feltételesen szignifikáns különbség.")
else:
    print("Eredmény: nincs szignifikáns különbség.")

print("\nKORLÁTOZÁS:")
print("A próba független mérési párokat feltételez.")
print("A mérések függetlensége nem igazolt.")
print("Az eredmények szimulált adatokon alapulnak.")
print("=" * 60)
