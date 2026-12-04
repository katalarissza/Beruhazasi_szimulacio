
import paho.mqtt.client as mqtt
import json
import time

# Beruházási költségek
HARDVER = 500000
SZOFTVER = 300000
INTEGRACIO = 150000
BETANITAS = 50000

BERUHAZAS = HARDVER + SZOFTVER + INTEGRACIO + BETANITAS
EVES_UZEMELTETES = 100000
DISZKONTRATA = 0.08
EVEK = 5

# Kapcsolódás az MQTT Brokerhez
def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print("Sikeres MQTT kapcsolat!")
        client.subscribe("gyar/beruhazas", qos=1)
    else:
        print("Kapcsolódási hiba:", reason_code)

# Beérkező adatok feldolgozása
def on_message(client, userdata, msg):
    adatok = json.loads(msg.payload.decode("utf-8"))

    havi_megtakaritas = adatok["havi_megtakaritas"]

    # Gazdasági számítások
    eves_brutto = havi_megtakaritas * 12
    eves_netto = eves_brutto - EVES_UZEMELTETES

    # Megtérülési idő hónapokban
    if eves_netto > 0:
        megterules = BERUHAZAS / eves_netto * 12
    else:
        megterules = None

    # Nettó jelenérték
    npv = -BERUHAZAS

    for ev in range(1, EVEK + 1):
        npv += eves_netto / (1 + DISZKONTRATA) ** ev

    # Adatátviteli késleltetés
    kesleltetes = (time.time() - adatok["idobelyeg"]) * 1000

    # Eredmények megjelenítése
    print("\n===== BERUHÁZÁSI ELEMZÉS =====")
    print(f"Gépek száma: {adatok['gepek_szama']}")
    print(f"Állásidő előtte: {adatok['allasido_elotte']} óra")
    print(f"Állásidő utána: {adatok['allasido_utana']} óra")
    print(f"Havi bruttó megtakarítás: {havi_megtakaritas:.0f} Ft")
    print(f"Éves bruttó megtakarítás: {eves_brutto:.0f} Ft")
    print(f"Éves nettó megtakarítás: {eves_netto:.0f} Ft")
    print(f"Beruházási költség: {BERUHAZAS} Ft")

    if megterules is not None:
        print(f"Megtérülési idő: {megterules:.2f} hónap")
    else:
        print("A beruházás nem térül meg.")

    print(f"Nettó jelenérték: {npv:.0f} Ft")
    print(f"Adatátviteli késleltetés: {kesleltetes:.2f} ms")

    if npv > 0:
        print("Döntés: A beruházás gazdaságilag kedvező.")
    else:
        print("Döntés: A beruházás gazdaságilag nem kedvező.")

# MQTT kliens létrehozása
client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_connect = on_connect
client.on_message = on_message

client.connect("localhost", 1883, 60)

try:
    client.loop_forever()
except KeyboardInterrupt:
    print("Adatfogadás leállítva.")
finally:
    client.disconnect()
