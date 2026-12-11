
import paho.mqtt.client as mqtt
import json
import time
import math
from collections import OrderedDict

BROKER = "localhost"
PORT = 1883

TOPIC_BERUHAZAS = "gyar/beruhazas"
TOPIC_ELOTTE = "gyar/uzem/elotte"
TOPIC_UTANA = "gyar/uzem/utana"
TOPIC_STATUSZ = "gyar/statusz"

# Beruhazasi koltsegek
HARDVER = 400000
SZOFTVER = 250000
INTEGRACIO = 250000
BETANITAS = 100000

BERUHAZAS = (
    HARDVER + SZOFTVER + INTEGRACIO + BETANITAS
)

EVES_UZEMELTETES = 100000
DISZKONTRATA = 0.08
EVEK = 5

# Feldolgozott uzenetek nyilvantartasa
feldolgozott = OrderedDict()
MAX_UZENET = 10000


def gazdasagi_szamitas(havi_megtakaritas):

    eves_brutto = havi_megtakaritas * 12
    eves_netto = eves_brutto - EVES_UZEMELTETES

    megterules = (
        BERUHAZAS / eves_netto * 12
        if eves_netto > 0 else None
    )

    npv = -BERUHAZAS

    for ev in range(1, EVEK + 1):
        npv += eves_netto / (1 + DISZKONTRATA) ** ev

    return {
        "eves_brutto": eves_brutto,
        "eves_netto": eves_netto,
        "megterules": megterules,
        "npv": npv
    }


def adatok_ellenorzese(adatok, topic):

    if not isinstance(adatok, dict):
        raise ValueError("Az uzenet nem JSON objektum.")

    if topic == TOPIC_STATUSZ:

        if adatok.get("allapot") not in [
            "online", "offline"
        ]:
            raise ValueError("Ervenytelen allapot.")

        return

    kotelezo = [
        "honap",
        "idobelyeg",
        "futas_id",
        "uzenet_id",
        "modell_verzio",
        "gepek_szama"
    ]

    if topic == TOPIC_BERUHAZAS:
        kotelezo += [
            "allasido_elotte",
            "allasido_utana",
            "havi_megtakaritas",
            "meghibasodasok_elotte",
            "meghibasodasok_utana"
        ]

    elif topic in [TOPIC_ELOTTE, TOPIC_UTANA]:
        kotelezo += [
            "allasido",
            "meghibasodasok"
        ]

    for mezo in kotelezo:
        if mezo not in adatok:
            raise ValueError(f"Hianyzo mezo: {mezo}")

    if adatok["modell_verzio"] != 2:
        raise ValueError("Nem tamogatott modellverzio.")

    for mezo in kotelezo:

        if mezo in ["futas_id", "uzenet_id"]:

            if not isinstance(adatok[mezo], str):
                raise ValueError(f"Hibas azonosito: {mezo}")

            if not adatok[mezo].strip():
                raise ValueError(f"Ures azonosito: {mezo}")

        else:

            ertek = adatok[mezo]

            if (
                isinstance(ertek, bool)
                or not isinstance(ertek, (int, float))
                or not math.isfinite(ertek)
            ):
                raise ValueError(f"Hibas szamertek: {mezo}")

            if mezo != "havi_megtakaritas" and ertek < 0:
                raise ValueError(f"Negativ ertek: {mezo}")

    for mezo in [
        "honap",
        "gepek_szama",
        "meghibasodasok",
        "meghibasodasok_elotte",
        "meghibasodasok_utana"
    ]:
        if mezo in adatok:
            if type(adatok[mezo]) is not int:
                raise ValueError(f"Nem egesz szam: {mezo}")

    if adatok["honap"] < 1:
        raise ValueError("Ervenytelen honapszam.")

    if adatok["gepek_szama"] < 1:
        raise ValueError("Ervenytelen gepszam.")


def ismetlodo_uzenet(topic, uzenet_id):

    kulcs = (topic, uzenet_id)

    if kulcs in feldolgozott:
        return True

    feldolgozott[kulcs] = True

    if len(feldolgozott) > MAX_UZENET:
        feldolgozott.popitem(last=False)

    return False


def on_connect(client, userdata, flags,
               reason_code, properties):

    if reason_code == 0:

        print("Sikeres MQTT kapcsolat!")

        client.subscribe([
            (TOPIC_BERUHAZAS, 1),
            (TOPIC_ELOTTE, 1),
            (TOPIC_UTANA, 1),
            (TOPIC_STATUSZ, 1)
        ])

        print("Feliratkozas mind a negy temakorre.")

    else:
        print(f"Kapcsolodasi hiba: {reason_code}")


def on_disconnect(client, userdata,
                  disconnect_flags,
                  reason_code, properties):

    print(f"MQTT-kapcsolat megszunt: {reason_code}")


def on_message(client, userdata, msg):

    try:

        adatok = json.loads(
            msg.payload.decode("utf-8")
        )

        adatok_ellenorzese(adatok, msg.topic)

        # Publisher allapota
        if msg.topic == TOPIC_STATUSZ:

            print("\n===== RENDSZERALLAPOT =====")
            print(f"Publisher: {adatok['allapot']}")

            if "ok" in adatok:
                print(f"Ok: {adatok['ok']}")

            return

        # Ismetlodo uzenetek kiszurese
        if ismetlodo_uzenet(
            msg.topic, adatok["uzenet_id"]
        ):
            print("Ismetlodo uzenet kiszurve.")
            return

        kesleltetes = (
            time.time() - adatok["idobelyeg"]
        ) * 1000

        # Beruhazas elotti uzemi adatok
        if msg.topic == TOPIC_ELOTTE:

            print("\n===== UZEM ELOTTE =====")
            print(f"Honap: {adatok['honap']}")
            print(f"Hibak: {adatok['meghibasodasok']}")
            print(f"Allasido: {adatok['allasido']} ora")
            print(f"Kesleltetes: {kesleltetes:.2f} ms")

        # Beruhazas utani uzemi adatok
        elif msg.topic == TOPIC_UTANA:

            print("\n===== UZEM UTANA =====")
            print(f"Honap: {adatok['honap']}")
            print(f"Hibak: {adatok['meghibasodasok']}")
            print(f"Allasido: {adatok['allasido']} ora")
            print(f"Kesleltetes: {kesleltetes:.2f} ms")

        # Gazdasagi adatok
        elif msg.topic == TOPIC_BERUHAZAS:

            havi = adatok["havi_megtakaritas"]
            eredmeny = gazdasagi_szamitas(havi)

            print("\n===== BERUHAZASI ELEMZES =====")

            print(f"Honap: {adatok['honap']}")
            print(f"Gepek: {adatok['gepek_szama']}")

            print(
                f"Allasido elotte: "
                f"{adatok['allasido_elotte']} ora"
            )

            print(
                f"Allasido utana: "
                f"{adatok['allasido_utana']} ora"
            )

            print(f"Havi megtakaritas: {havi:.0f} Ft")

            print(
                f"Eves brutto: "
                f"{eredmeny['eves_brutto']:.0f} Ft"
            )

            print(
                f"Eves netto: "
                f"{eredmeny['eves_netto']:.0f} Ft"
            )

            if eredmeny["megterules"] is not None:

                print(
                    f"Megterules: "
                    f"{eredmeny['megterules']:.2f} honap"
                )

            else:
                print("A beruhazas nem terul meg.")

            print(f"NPV: {eredmeny['npv']:.0f} Ft")
            print(f"Kesleltetes: {kesleltetes:.2f} ms")

            if eredmeny["npv"] >= 0:
                print("Dontes: gazdasagilag kedvezo.")
            else:
                print("Dontes: gazdasagilag nem kedvezo.")

    except (
        ValueError,
        KeyError,
        TypeError,
        OverflowError
    ) as hiba:

        print(f"Hibas MQTT-uzenet: {hiba}")


def main():

    client = mqtt.Client(
        mqtt.CallbackAPIVersion.VERSION2,
        client_id="beruhazasi_subscriber"
    )

    client.on_connect = on_connect
    client.on_disconnect = on_disconnect
    client.on_message = on_message

    client.reconnect_delay_set(
        min_delay=1,
        max_delay=30
    )

    client.connect_async(BROKER, PORT, 60)

    try:
        client.loop_forever(
            retry_first_connection=True
        )

    except KeyboardInterrupt:
        print("Adatfogadas leallitva.")

    finally:
        client.disconnect()


if __name__ == "__main__":
    main()
