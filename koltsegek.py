
# Beruházási költségek

HARDVER = 400000
SZOFTVER = 250000
INTEGRACIO = 250000
BETANITAS = 100000

EVES_UZEMELTETES = 100000

BERUHAZAS = (
    HARDVER
    + SZOFTVER
    + INTEGRACIO
    + BETANITAS
)


if __name__ == "__main__":
    print("===== BERUHÁZÁSI KÖLTSÉGEK =====")
    print(f"Hardver: {HARDVER} Ft")
    print(f"Szoftver: {SZOFTVER} Ft")
    print(f"Integráció: {INTEGRACIO} Ft")
    print(f"Betanítás: {BETANITAS} Ft")
    print("-------------------------------")
    print(f"Teljes beruházás: {BERUHAZAS} Ft")
    print(f"Éves üzemeltetés: {EVES_UZEMELTETES} Ft")
