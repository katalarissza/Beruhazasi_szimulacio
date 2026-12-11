
import unittest
import random

from szimulacio import (
    szimulacio,
    uzemi_szimulacio,
    GEPEK_SZAMA,
    MUNKANAPOK,
    NAPI_MUNKAIDO
)

from subscriber import (
    gazdasagi_szamitas,
    adatok_ellenorzese,
    ismetlodo_uzenet,
    feldolgozott,
    TOPIC_BERUHAZAS,
    TOPIC_ELOTTE,
    TOPIC_STATUSZ
)


class SzimulacioTeszt(unittest.TestCase):

    def test_reprodukalhatosag(self):
        self.assertEqual(
            szimulacio(seed=42),
            szimulacio(seed=42)
        )

    def test_nincs_meghibasodas(self):
        allasido, hibak = uzemi_szimulacio(
            0, 1, 3, random.Random(42)
        )

        self.assertEqual(allasido, 0)
        self.assertEqual(hibak, 0)

    def test_biztos_meghibasodas(self):
        allasido, hibak = uzemi_szimulacio(
            1, 1, 1, random.Random(42)
        )

        maximum = (
            GEPEK_SZAMA *
            MUNKANAPOK *
            NAPI_MUNKAIDO
        )

        self.assertEqual(allasido, maximum)
        self.assertEqual(hibak, maximum)

    def test_allasido_hatarok(self):
        maximum = (
            GEPEK_SZAMA *
            MUNKANAPOK *
            NAPI_MUNKAIDO
        )

        for seed in range(100):
            adat = szimulacio(seed=seed)

            for mezo in [
                "allasido_elotte",
                "allasido_utana"
            ]:
                self.assertGreaterEqual(
                    adat[mezo], 0
                )

                self.assertLessEqual(
                    adat[mezo], maximum
                )

    def test_megtakaritas_szamitasa(self):
        adat = szimulacio(seed=42)

        self.assertAlmostEqual(
            adat["megtakaritott_ido"],
            adat["allasido_elotte"]
            - adat["allasido_utana"],
            delta=0.02
        )

        self.assertAlmostEqual(
            adat["havi_megtakaritas"],
            adat["megtakaritott_ido"] * 5000,
            delta=25.01
        )

    def test_hibas_meghibasodasi_esely(self):
        with self.assertRaises(ValueError):
            uzemi_szimulacio(-0.1, 1, 3)

        with self.assertRaises(ValueError):
            uzemi_szimulacio(1.1, 1, 3)

    def test_hibas_javitasi_ido(self):
        with self.assertRaises(ValueError):
            uzemi_szimulacio(0.03, 3, 1)


class GazdasagiTeszt(unittest.TestCase):

    def test_eves_megtakaritas(self):
        adat = gazdasagi_szamitas(100000)

        self.assertEqual(
            adat["eves_brutto"], 1200000
        )

        self.assertEqual(
            adat["eves_netto"], 1100000
        )

    def test_megterules(self):
        adat = gazdasagi_szamitas(100000)

        self.assertAlmostEqual(
            adat["megterules"],
            10.9090909,
            places=5
        )

    def test_npv(self):
        adat = gazdasagi_szamitas(100000)

        elvart = -1000000 + sum(
            1100000 / 1.08 ** ev
            for ev in range(1, 6)
        )

        self.assertAlmostEqual(
            adat["npv"], elvart, places=2
        )

    def test_nincs_megterules(self):
        adat = gazdasagi_szamitas(0)

        self.assertIsNone(adat["megterules"])
        self.assertLess(adat["npv"], 0)


class MQTTTeszt(unittest.TestCase):

    def setUp(self):
        feldolgozott.clear()

        self.adat = szimulacio(seed=42)

        self.adat.update({
            "honap": 1,
            "idobelyeg": 1700000000.0,
            "futas_id": "teszt-futas",
            "uzenet_id": "teszt-1",
            "modell_verzio": 2
        })

    def test_helyes_uzenet(self):
        adatok_ellenorzese(
            self.adat, TOPIC_BERUHAZAS
        )

    def test_hianyzo_mezo(self):
        del self.adat["honap"]

        with self.assertRaises(ValueError):
            adatok_ellenorzese(
                self.adat, TOPIC_BERUHAZAS
            )

    def test_hibas_modellverzio(self):
        self.adat["modell_verzio"] = 1

        with self.assertRaises(ValueError):
            adatok_ellenorzese(
                self.adat, TOPIC_BERUHAZAS
            )

    def test_negativ_allasido(self):
        self.adat["allasido_elotte"] = -5

        with self.assertRaises(ValueError):
            adatok_ellenorzese(
                self.adat, TOPIC_BERUHAZAS
            )

    def test_hibas_adattipus(self):
        self.adat["honap"] = "egy"

        with self.assertRaises(ValueError):
            adatok_ellenorzese(
                self.adat, TOPIC_BERUHAZAS
            )

    def test_ismetlodo_uzenet(self):
        self.assertFalse(
            ismetlodo_uzenet(
                TOPIC_BERUHAZAS, "teszt-1"
            )
        )

        self.assertTrue(
            ismetlodo_uzenet(
                TOPIC_BERUHAZAS, "teszt-1"
            )
        )

    def test_kulon_temakorok(self):
        self.assertFalse(
            ismetlodo_uzenet(
                TOPIC_BERUHAZAS, "teszt-1"
            )
        )

        self.assertFalse(
            ismetlodo_uzenet(
                TOPIC_ELOTTE, "teszt-1"
            )
        )

    def test_helyes_statusz(self):
        adatok_ellenorzese(
            {"allapot": "online"},
            TOPIC_STATUSZ
        )

    def test_hibas_statusz(self):
        with self.assertRaises(ValueError):
            adatok_ellenorzese(
                {"allapot": "hibas"},
                TOPIC_STATUSZ
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
