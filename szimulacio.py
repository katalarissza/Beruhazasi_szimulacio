
import random

GEPEK_SZAMA = 5
MUNKANAPOK = 22
NAPI_MUNKAIDO = 8
ORANKENTI_VESZTESEG = 5000

# Beruházás előtti paraméterek
MEGHIBASODASI_ESELY = 0.03
JAVITASI_IDO_MIN = 1
JAVITASI_IDO_MAX = 3

# Beruházás utáni paraméterek
MEGHIBASODASI_ESELY_UTANA = 0.02
JAVITASI_IDO_MIN_UTANA = 1
JAVITASI_IDO_MAX_UTANA = 2

random.seed(42)


def uzemi_szimulacio(
    meghibasodasi_esely,
    javitasi_min,
    javitasi_max,
    rng=None
):
    if not 0 <= meghibasodasi_esely <= 1:
        raise ValueError("Érvénytelen meghibásodási esély.")

    if not 0 < javitasi_min <= javitasi_max:
        raise ValueError("Érvénytelen javítási idő.")

    if rng is None:
        rng = random

    allasido = 0
    meghibasodasok = 0

    for gep in range(GEPEK_SZAMA):
        for nap in range(MUNKANAPOK):
            ora = 0

            while ora < NAPI_MUNKAIDO:

                if rng.random() < meghibasodasi_esely:

                    meghibasodasok += 1

                    javitasi_ido = rng.uniform(
                        javitasi_min,
                        javitasi_max
                    )

                    hatralevo = NAPI_MUNKAIDO - ora

                    kieses = min(
                        javitasi_ido,
                        hatralevo
                    )

                    allasido += kieses
                    ora += kieses

                else:
                    ora += 1

    return allasido, meghibasodasok


def szimulacio(seed=None):

    rng = random.Random(seed) if seed is not None else random

    # Beruházás előtti működés
    allasido_elotte, hibak_elotte = uzemi_szimulacio(
        MEGHIBASODASI_ESELY,
        JAVITASI_IDO_MIN,
        JAVITASI_IDO_MAX,
        rng
    )

    # Beruházás utáni működés
    allasido_utana, hibak_utana = uzemi_szimulacio(
        MEGHIBASODASI_ESELY_UTANA,
        JAVITASI_IDO_MIN_UTANA,
        JAVITASI_IDO_MAX_UTANA,
        rng
    )

    megtakaritott_ido = (
        allasido_elotte - allasido_utana
    )

    havi_megtakaritas = (
        megtakaritott_ido * ORANKENTI_VESZTESEG
    )

    tenyleges_javulas = (
        megtakaritott_ido / allasido_elotte * 100
        if allasido_elotte > 0 else 0
    )

    return {
        "gepek_szama": GEPEK_SZAMA,
        "meghibasodasok": hibak_elotte,
        "meghibasodasok_elotte": hibak_elotte,
        "meghibasodasok_utana": hibak_utana,
        "allasido_elotte": round(allasido_elotte, 2),
        "allasido_utana": round(allasido_utana, 2),
        "megtakaritott_ido": round(megtakaritott_ido, 2),
        "havi_megtakaritas": round(havi_megtakaritas, 2),
        "teljesitmenyjavulas": round(tenyleges_javulas, 2),
        "tenyleges_javulas": round(tenyleges_javulas, 2)
    }


if __name__ == "__main__":

    eredmeny = szimulacio()

    print("SZIMULÁCIÓS EREDMÉNYEK")
    print("-" * 45)

    for kulcs, ertek in eredmeny.items():
        print(f"{kulcs}: {ertek}")
