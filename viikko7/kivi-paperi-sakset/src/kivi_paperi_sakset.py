from tuomari import Tuomari
from pelisaannot import SIIRROT


class KiviPaperiSakset:
    def pelaa(self):
        tuomari = Tuomari()

        ekan_siirto = self._ensimmaisen_siirto()
        tokan_siirto = self._toisen_siirto(ekan_siirto)

        while self._onko_ok_siirto(ekan_siirto) and self._onko_ok_siirto(tokan_siirto):
            tuomari.kirjaa_siirto(ekan_siirto, tokan_siirto)
            print(tuomari)
            self._siirron_jalkeen(ekan_siirto, tokan_siirto)

            ekan_siirto = self._ensimmaisen_siirto()
            tokan_siirto = self._toisen_siirto(ekan_siirto)

        print("Kiitos!")
        print(tuomari)

    def _ensimmaisen_siirto(self):
        return input("Ensimmäisen pelaajan siirto: ")

    def _toisen_siirto(self, ensimmaisen_siirto):
        raise NotImplementedError("Aliluokan pitää toteuttaa toisen pelaajan siirto")

    def _siirron_jalkeen(self, ensimmaisen_siirto, toisen_siirto):
        pass

    def _onko_ok_siirto(self, siirto):
        return siirto in SIIRROT
