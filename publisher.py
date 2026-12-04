
import paho.mqtt.client as mqtt
import json
import time

from szimulacio import szimulacio

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.connect("localhost", 1883, 60)
client.loop_start()

honap = 1

try:
    while True:
        # Új hónap szimulációja
        adatok = szimulacio()

        adatok["honap"] = honap
        adatok["idobelyeg"] = time.time()

        uzenet = json.dumps(adatok)

        eredmeny = client.publish(
            "gyar/beruhazas",
            uzenet,
            qos=1
        )

        eredmeny.wait_for_publish(timeout=5)

        if eredmeny.is_published():
            print(f"\n===== {honap}. HONAP =====")
            print("Adatok sikeresen elkuldve:")
            print(uzenet)
        else:
            print("Sikertelen adatkuldes.")

        honap += 1
        time.sleep(5)

except KeyboardInterrupt:
    print("Adatkuldes leallitva.")

finally:
    client.disconnect()
    client.loop_stop()
