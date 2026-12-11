
# Ipar 4.0 – Beruházási döntéstámogató rendszer

## A projekt bemutatása

A projekt célja egy Ipar 4.0 alapú beruházási döntéstámogató rendszer megvalósítása, amely szimulált üzemi adatok alapján értékeli egy technológiai beruházás gazdaságosságát.

A rendszer Python nyelven készült, MQTT-kommunikációt alkalmaz, és grafikus felületen jeleníti meg az üzemi és gazdasági eredményeket.

## Főbb funkciók

- Gépek működésének és meghibásodásainak szimulációja
- Beruházás előtti és utáni üzemi állapot összehasonlítása
- Valós idejű MQTT-kommunikáció
- Megtérülési idő számítása
- Nettó jelenérték (NPV) számítása
- Érzékenységvizsgálat
- Automatikus CSV-naplózás
- Statisztikai modellvizsgálat
- Automatizált tesztelés
- Grafikus döntéstámogató felület

## Alkalmazott technológiák

- Python
- MQTT
- Eclipse Mosquitto
- Eclipse Paho MQTT
- CustomTkinter
- Matplotlib
- SciPy
- CSV
- unittest

## Szimulációs modell

A rendszer öt gép működését szimulálja, havi 22 munkanappal és napi 8 órás munkaidővel.

A beruházás előtti és utáni állapot eltérő meghibásodási és javítási paraméterekkel kerül modellezésre.

Az állásidő-csökkenés nem előre rögzített százalékos érték, hanem a szimuláció eredményeként kerül meghatározásra.

A véletlenszám-magok alkalmazásával a szimuláció eredményei reprodukálhatók.

## Gazdasági paraméterek

| Megnevezés | Érték |
|---|---:|
| Hardverköltség | 400 000 Ft |
| Szoftverköltség | 250 000 Ft |
| Integráció | 250 000 Ft |
| Betanítás | 100 000 Ft |
| Teljes beruházási költség | 1 000 000 Ft |
| Éves üzemeltetési költség | 100 000 Ft |
| Óránkénti veszteség | 5 000 Ft |
| Diszkontráta | 8% |
| Vizsgálati időtáv | 5 év |

## MQTT-kommunikáció

A rendszer négy MQTT-témakört alkalmaz.

| Témakör | Funkció |
|---|---|
| gyar/beruhazas | Összesített üzemi és gazdasági adatok |
| gyar/uzem/elotte | Beruházás előtti üzemi adatok |
| gyar/uzem/utana | Beruházás utáni üzemi adatok |
| gyar/statusz | Publisher működési állapota |

A kommunikáció további funkciói:

- QoS 1 szolgáltatási szint
- Automatikus újracsatlakozás
- Last Will üzenet
- Online és offline állapotjelzés
- Egyedi futtatási és üzenetazonosítók
- Modellverzió nyilvántartása
- Ismétlődő üzenetek kiszűrése
- Beérkező adatok ellenőrzése
- Adatátviteli késleltetés mérése

## Statisztikai modellvizsgálat

A statisztikai vizsgálat 1000 különálló szimulációs ismétlésen alapul, rögzített kiindulási véletlenszám-mag alkalmazásával.

A vizsgálat tartalmazza:

- Leíró statisztikai mutatók
- Páros t-próba
- 95%-os konfidenciaintervallum
- Kontrollvizsgálat
- Elméleti referencia ellenőrzése
- Gazdasági kockázatelemzés

![Statisztikai vizsgálat](screenshots/statisztika_1.png)

![Kontrollvizsgálat és gazdasági kockázatok](screenshots/statisztika_2.png)

### Statisztikai eredmények

| Mutató | Eredmény |
|---|---:|
| Szimulációs ismétlések száma | 1000 |
| Véletlenszám-mag | 2026 |
| Elméleti referenciaérték | 26,4 óra |
| Referencia relatív eltérése | 0,12% |
| Referencia 95%-os konfidenciaintervalluma | 26,05–26,68 óra |
| Átlagos NPV | 3 898 380 Ft |
| Minimum NPV | -3 632 698 Ft |
| Maximum NPV | 13 235 677 Ft |
| Negatív NPV aránya | 7,50% |
| Állásidő-növekedés aránya | 2,40% |

Az eredmények a választott szimulációs feltételezések mellett értelmezhetők, és nem tekinthetők valós üzemi hatékonyságot igazoló méréseknek.


## Automatizált tesztelés

A rendszerhez 20 automatizált egységteszt és egy MQTT-integrációs teszt készült. Mind a 21 teszt sikeresen lefutott.

| Tesztelési terület | Sikeres tesztek |
|---|---:|
| Szimuláció | 7/7 |
| Gazdasági számítások | 4/4 |
| MQTT-adatfeldolgozás | 9/9 |
| MQTT-integráció | 1/1 |
| Összesen | 21/21 |

Az integrációs teszt igazolta a négy MQTT-témakör működését, az üzenetazonosítók egyezését és az üzemi adatok konzisztenciáját.

![Automatizált egységtesztek](screenshots/automatizalt_tesztek.png)

![MQTT-integrációs teszt](screenshots/mqtt_integracios_teszt.png)


## Projektfájlok

| Fájl | Funkció |
|---|---|
| szimulacio.py | Üzemi folyamatok szimulációja |
| publisher.py | MQTT-adatküldés |
| subscriber.py | MQTT-adatfogadás és feldolgozás |
| dashboard.py | Grafikus felhasználói felület |
| koltsegek.py | Gazdasági paraméterek |
| erzekenyseg.py | Érzékenységvizsgálat |
| naplozas.py | Mérési adatok naplózása |
| statisztika.py | Statisztikai modellvizsgálat |
| test_rendszer.py | Automatizált egységtesztek |
| test_mqtt_integracio.py | MQTT-integrációs teszt |
| meresi_naplo.csv | Korábbi modell mérési eredményei |
| meresi_naplo_v2.csv | Új modell mérési eredményei |
| statisztikai_eredmenyek_v2.csv | Statisztikai vizsgálat eredményei |
| requirements.txt | Szükséges Python-könyvtárak |

## Telepítés

A rendszer futtatásához Python és Eclipse Mosquitto szükséges.

A szükséges Python-könyvtárak telepítése:

```powershell
py -m pip install -r requirements.txt
```

## A rendszer indítása

Az MQTT-brokernek a localhost 1883-as portján kell működnie.

Első terminál:

```powershell
py dashboard.py
```

Második terminál:

```powershell
py publisher.py
```

A konzolos adatfogadó külön is futtatható:

```powershell
py subscriber.py
```

## Statisztikai vizsgálat futtatása

```powershell
py statisztika.py
```

## Automatizált tesztek futtatása

```powershell
py test_rendszer.py
```

MQTT-integrációs teszt:

```powershell
py test_mqtt_integracio.py
```

Az integrációs teszt futtatásához működő MQTT-broker szükséges. A többi alkalmazás ne fusson a teszt alatt.

## Rendszertervezési diagramok

![Rendszerarchitektúra](diagrams/architektura.png)

![Use Case diagram](diagrams/use_case.png)

![Adatfolyamdiagram](diagrams/adatfolyam.png)

## Grafikus felület

### Áttekintés

![Áttekintés](screenshots/attekintes.png)

### Üzemi adatok

![Üzemi adatok](screenshots/uzemi_adatok.png)

### Gazdasági eredmények

![Gazdasági eredmények](screenshots/gazdasagi_eredmenyek.png)

### Pénzügyi előrejelzés

![Pénzügyi előrejelzés](screenshots/penzugyi_elorejelzes.png)

### Mérési napló

![Mérési napló](screenshots/meresi_naplo.png)

### Érzékenységvizsgálat

![Kedvező eset](screenshots/erzekenyseg_kedvezo.png)

![Kedvezőtlen eset](screenshots/erzekenyseg_kedvezotlen.png)

## A rendszer korlátai

A rendszer szimulált üzemi adatokon alapul. A beruházás utáni működési paraméterek feltételezések, amelyek valós üzemi mérésekkel további ellenőrzést igényelnek.

A statisztikai vizsgálat a modell működésének és eredményeinek ellenőrzésére szolgál.

## Készítő

Somorjai Kata

Széchenyi István Egyetem

Gazdaságinformatikus BSc

2026
