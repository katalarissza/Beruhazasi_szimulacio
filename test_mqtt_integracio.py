
import unittest
import json
import threading
import subprocess
import sys
import uuid
from pathlib import Path

import paho.mqtt.client as mqtt


class MQTTIntegraciosTeszt(unittest.TestCase):

    def test_mqtt_kommunikacio(self):

        fogadott = {}
        kesz = threading.Event()
        feliratkozva = threading.Event()

        temakorok = [
            "gyar/beruhazas",
            "gyar/uzem/elotte",
            "gyar/uzem/utana",
            "gyar/statusz"
        ]

        def on_connect(client, userdata, flags,
                       reason_code, properties):

            if reason_code == 0:
                client.subscribe([
                    (topic, 1) for topic in temakorok
                ])

        def on_subscribe(client, userdata, mid,
                         reason_codes, properties):

            if all(not r.is_failure for r in reason_codes):
                feliratkozva.set()

        def on_message(client, userdata, msg):

            if msg.retain:
                return

            adat = json.loads(msg.payload.decode("utf-8"))
            fogadott[msg.topic] = adat

            if all(t in fogadott for t in temakorok):
                kesz.set()

        client = mqtt.Client(
            mqtt.CallbackAPIVersion.VERSION2,
            client_id="integracios-teszt-" + uuid.uuid4().hex
        )

        client.on_connect = on_connect
        client.on_subscribe = on_subscribe
        client.on_message = on_message

        folyamat = None

        try:
            client.connect("localhost", 1883, 60)
            client.loop_start()

            self.assertTrue(
                feliratkozva.wait(5),
                "Sikertelen MQTT-feliratkozas."
            )

            folyamat = subprocess.Popen(
                [
                    sys.executable,
                    str(Path(__file__).parent / "publisher.py")
                ],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )

            self.assertTrue(
                kesz.wait(20),
                "Nem erkezett meg minden MQTT-uzenet."
            )

            elotte = fogadott["gyar/uzem/elotte"]
            utana = fogadott["gyar/uzem/utana"]
            osszes = fogadott["gyar/beruhazas"]
            statusz = fogadott["gyar/statusz"]

            self.assertEqual(statusz["allapot"], "online")

            self.assertEqual(
                elotte["uzenet_id"],
                osszes["uzenet_id"]
            )

            self.assertEqual(
                utana["uzenet_id"],
                osszes["uzenet_id"]
            )

            self.assertEqual(
                statusz["futas_id"],
                osszes["futas_id"]
            )

            self.assertEqual(
                elotte["allasido"],
                osszes["allasido_elotte"]
            )

            self.assertEqual(
                utana["allasido"],
                osszes["allasido_utana"]
            )

            print("\nMind a negy MQTT-temakor mukodik.")
            print("Az uzenetazonositok megegyeznek.")
            print("Az uzemi adatok konzisztensek.")

        finally:
            if folyamat is not None:
                folyamat.terminate()
                folyamat.wait(timeout=5)

            client.disconnect()
            client.loop_stop()


if __name__ == "__main__":
    unittest.main(verbosity=2)
