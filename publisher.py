
import paho.mqtt.client as mqtt
import json
import time
import uuid
import threading

from szimulacio import szimulacio

BROKER = "localhost"
PORT = 1883

TOPIC_BERUHAZAS = "gyar/beruhazas"
TOPIC_ELOTTE = "gyar/uzem/elotte"
TOPIC_UTANA = "gyar/uzem/utana"
TOPIC_STATUSZ = "gyar/statusz"

FUTAS_ID = str(uuid.uuid4())

kapcsolat = threading.Event()


def on_connect(client, userdata, flags,
               reason_code, properties):

    if reason_code == 0:
        print("Sikeres MQTT-csatlakozas.")
        kapcsolat.set()

        client.publish(
            TOPIC_STATUSZ,
            json.dumps({
                "allapot": "online",
                "futas_id": FUTAS_ID,
                "idobelyeg": time.time()
            }),
            qos=1,
            retain=True
        )

    else:
        kapcsolat.clear()
        print(f"Csatlakozasi hiba: {reason_code}")


def on_disconnect(client, userdata,
                  disconnect_flags,
                  reason_code, properties):

    kapcsolat.clear()
    print(f"MQTT-kapcsolat megszunt: {reason_code}")


def kuldes(client, topic, adatok):

    if not kapcsolat.is_set():
        print("Nincs aktiv MQTT-kapcsolat.")
        return False

    try:
        eredmeny = client.publish(
            topic,
            json.dumps(adatok),
            qos=1
        )

        eredmeny.wait_for_publish(timeout=5)

        if eredmeny.is_published():
            print(f"Sikeres adatkuldes: {topic}")
            return True

        print(f"Sikertelen adatkuldes: {topic}")
        return False

    except (RuntimeError, ValueError) as hiba:
        print(f"Adatkuldesi hiba: {hiba}")
        return False


def main():

    client = mqtt.Client(
        mqtt.CallbackAPIVersion.VERSION2,
        client_id="beruhazasi_publisher"
    )

    client.on_connect = on_connect
    client.on_disconnect = on_disconnect

    # Automatikus ujracsatlakozas
    client.reconnect_delay_set(
        min_delay=1,
        max_delay=30
    )

    # Varatlan kapcsolatmegszakadas jelzese
    client.will_set(
        TOPIC_STATUSZ,
        json.dumps({
            "allapot": "offline",
            "futas_id": FUTAS_ID,
            "ok": "varatlan kapcsolatmegszakadas"
        }),
        qos=1,
        retain=True
    )

    client.connect_async(BROKER, PORT, 60)
    client.loop_start()

    honap = 1

    try:
        while True:

            if not kapcsolat.wait(timeout=10):
                print("Varakozas az MQTT-brokerre...")
                continue

            adatok = szimulacio()

            kozos_adatok = {
                "honap": honap,
                "idobelyeg": time.time(),
                "futas_id": FUTAS_ID,
                "uzenet_id": f"{FUTAS_ID}-{honap}",
                "modell_verzio": 2
            }

            adatok.update(kozos_adatok)

            elotte = {
                **kozos_adatok,
                "gepek_szama": adatok["gepek_szama"],
                "meghibasodasok":
                    adatok["meghibasodasok_elotte"],
                "allasido": adatok["allasido_elotte"]
            }

            utana = {
                **kozos_adatok,
                "gepek_szama": adatok["gepek_szama"],
                "meghibasodasok":
                    adatok["meghibasodasok_utana"],
                "allasido": adatok["allasido_utana"]
            }

            print(f"\n===== {honap}. HONAP =====")

            siker_elotte = kuldes(
                client, TOPIC_ELOTTE, elotte
            )

            siker_utana = kuldes(
                client, TOPIC_UTANA, utana
            )

            siker_beruhazas = kuldes(
                client, TOPIC_BERUHAZAS, adatok
            )

            if all([
                siker_elotte,
                siker_utana,
                siker_beruhazas
            ]):
                print("Minden adat sikeresen elkuldve.")
            else:
                print("Hianyos havi adatkuldes.")

            print(json.dumps(adatok, indent=2))

            honap += 1
            time.sleep(5)

    except KeyboardInterrupt:
        print("Adatkuldes leallitva.")

    finally:

        if kapcsolat.is_set():
            try:
                eredmeny = client.publish(
                    TOPIC_STATUSZ,
                    json.dumps({
                        "allapot": "offline",
                        "futas_id": FUTAS_ID,
                        "idobelyeg": time.time(),
                        "ok": "szabalyos leallitas"
                    }),
                    qos=1,
                    retain=True
                )

                eredmeny.wait_for_publish(timeout=5)

            except RuntimeError:
                pass

        client.disconnect()
        client.loop_stop()


if __name__ == "__main__":
    main()
