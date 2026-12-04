# Beruházási döntéstámogató rendszer

## A projekt célja

A projekt célja egy Ipar 4.0 alapú digitalizációs
beruházás gazdasági megtérülésének vizsgálata
egy szimulált gyártóüzem segítségével.

A rendszer öt gép működését, meghibásodását és
állásidejét szimulálja. Az adatokat MQTT-protokollon
keresztül továbbítja a gazdasági elemző modulnak.

## A rendszer funkciói

- Gyártóüzem szimulációja
- MQTT-alapú adatkommunikáció
- Gépállásidők összehasonlítása
- Beruházási költségek meghatározása
- Éves nettó megtakarítás számítása
- Megtérülési idő számítása
- Nettó jelenérték számítása
- Érzékenységvizsgálat
- Minimálisan szükséges javulás meghatározása
- Adatátviteli késleltetés mérése
- Automatikus CSV-naplózás
- Grafikus eredménymegjelenítés

## Szükséges programok

- Python 3.13
- Mosquitto MQTT Broker
- Paho MQTT
- Matplotlib
- Tkinter

## Függőségek telepítése

```bash
py -m pip install paho-mqtt matplotlib
```

## MQTT-beállítások

- Broker: localhost
- Port: 1883
- Topic: gyar/beruhazas

## A rendszer indítása

1. A Mosquitto MQTT Broker elindítása.
2. A projektmappa megnyitása.
3. Az első terminálban:

```bash
py dashboard.py
```

4. A második terminálban:

```bash
py publisher.py
```

A grafikus felület automatikusan megjeleníti
a beérkező adatokat és a gazdasági eredményeket.

## Fájlok szerepe

- szimulacio.py – gyártóüzem szimulációja
- publisher.py – adatok publikálása
- subscriber.py – adatok fogadása és feldolgozása
- dashboard.py – grafikus kezelőfelület
- erzekenyseg.py – érzékenységvizsgálat
- koltsegek.py – beruházási költségek
- naplozas.py – mérési eredmények mentése
- meresi_naplo.csv – mérési napló

## A rendszer tesztelése

A tesztelés során ellenőrzésre került az
MQTT-kommunikáció, a gazdasági számítások,
a határértékek és a hibás bemeneti adatok kezelése.

## A modell korlátai

A gyártóüzem működése szimulált adatokon alapul.
A beruházási költségek és a gazdasági paraméterek
feltételezett értékek, nem valós üzemi adatok.

## Felhasználási cél

A rendszer egyetemi gyakorlati feladat keretében
készült, oktatási és demonstrációs célból.
