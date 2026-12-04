
import random

GEPEK_SZAMA = 5
MUNKANAPOK = 22
NAPI_MUNKAIDO = 8
MEGHIBASODASI_ESELY = 0.03
ORANKENTI_VESZTESEG = 5000
TELJESITMENYJAVULAS = 50

random.seed(42)


def szimulacio(javulas=TELJESITMENYJAVULAS):

    if not 0 <= javulas <= 100:
        raise ValueError("A javulás 0 és 100 közötti lehet.")

    allasido_elotte = 0
    allasido_utana = 0
    meghibasodasok = 0

    for gep in range(GEPEK_SZAMA):
        for nap in range(MUNKANAPOK):
            ora = 0

            while ora < NAPI_MUNKAIDO:
                if random.random() < MEGHIBASODASI_ESELY:
                    meghibasodasok += 1

                    javitasi_ido = random.uniform(1, 3)
                    hatralevo = NAPI_MUNKAIDO - ora

                    elotte = min(javitasi_ido, hatralevo)

                    utana = min(
                        javitasi_ido * (1 - javulas / 100),
                        hatralevo
                    )

                    allasido_elotte += elotte
                    allasido_utana += utana

                    ora += javitasi_ido
                else:
                    ora += 1

    megtakaritott_ido = allasido_elotte - allasido_utana

    havi_megtakaritas = (
        megtakaritott_ido * ORANKENTI_VESZTESEG
    )

    tenyleges_javulas = (
        megtakaritott_ido / allasido_elotte * 100
        if allasido_elotte > 0 else 0
    )

    return {
        "gepek_szama": GEPEK_SZAMA,
        "meghibasodasok": meghibasodasok,
        "allasido_elotte": round(allasido_elotte, 2),
        "allasido_utana": round(allasido_utana, 2),
        "megtakaritott_ido": round(megtakaritott_ido, 2),
        "havi_megtakaritas": round(havi_megtakaritas, 2),
        "teljesitmenyjavulas": javulas,
        "tenyleges_javulas": round(tenyleges_javulas, 2)
    }


if __name__ == "__main__":
    print(szimulacio())
