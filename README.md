# Ipar 4.0 alapú beruházási döntéstámogató rendszer

## A projekt célja

A projekt célja egy olyan beruházási döntéstámogató rendszer kialakítása, amely egy szimulált gyártóüzem működési adatai alapján vizsgálja egy technológiai beruházás gazdasági megtérülését. A rendszer MQTT-kommunikáció segítségével továbbítja és dolgozza fel a szimulációs adatokat.

## A rendszer fő funkciói

- Öt ipari gép működésének és meghibásodásainak szimulációja.
- Beruházás előtti és utáni gépállásidő összehasonlítása.
- MQTT-alapú adatkommunikáció.
- Éves nettó megtakarítás számítása.
- Megtérülési idő és nettó jelenérték (NPV) meghatározása.
- Beruházási költségek részletes elemzése.
- Érzékenységvizsgálat módosítható gazdasági paraméterekkel.
- Ötéves pénzügyi előrejelzés.
- Grafikus adatmegjelenítés.
- CSV-alapú adatnaplózás és exportálás.

## A grafikus felület menüpontjai

- **Áttekintés:** a legfontosabb gazdasági mutatók.
- **Üzemi adatok:** meghibásodások, gépállásidők és teljesítményjavulás.
- **Gazdasági eredmények:** pénzügyi mutatók és diagramok.
- **Érzékenységvizsgálat:** különböző beruházási forgatókönyvek vizsgálata.
- **Mérési napló:** korábbi szimulációs eredmények megtekintése és exportálása.

## Felhasznált technológiák

- Python
- CustomTkinter
- Matplotlib
- MQTT
- Mosquitto MQTT Broker
- Paho MQTT
- JSON
- CSV

## A projekt fájljai

| Fájl | Feladat |
|---|---|
| dashboard.py | Grafikus felület és gazdasági számítások |
| szimulacio.py | Gyártóüzemi szimuláció |
| publisher.py | MQTT-adatok küldése |
| subscriber.py | MQTT-adatok fogadása |
| erzekenyseg.py | Érzékenységvizsgálat |
| koltsegek.py | Beruházási költségek |
| naplozas.py | Mérési adatok mentése |
| meresi_naplo.csv | Rögzített mérési eredmények |
| requirements.txt | Szükséges Python-csomagok |

## Telepítés és futtatás

A szükséges Python-csomagok telepítése:

`pip install -r requirements.txt`

A program futtatásához telepített és működő Mosquitto MQTT Broker szükséges.

MQTT-kapcsolat beállításai:

- Szerver: localhost
- Port: 1883
- Topic: gyar/beruhazas

A grafikus felület indítása az első terminálban:

`py dashboard.py`

A szimuláció indítása a második terminálban:

`py publisher.py`

## Összegzés

A rendszer segítségével megvizsgálható, hogy egy Ipar 4.0 technológiai beruházás milyen hatással lehet a gyártóüzem működésére és gazdasági eredményeire. A módosítható paraméterek és a grafikus megjelenítés támogatják a beruházási döntések előkészítését.

A projekt oktatási célból készült, szimulált üzemi adatok felhasználásával.
