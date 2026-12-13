from kivi_paperi_sakset import KiviPaperiSakset


class KPSYksinpeli(KiviPaperiSakset):
    def __init__(self, tekoaly):
        self._tekoaly = tekoaly

    def _toisen_siirto(self, ensimmaisen_siirto):
        toisen_siirto = self._tekoaly.anna_siirto()
        print(f"Tietokone valitsi: {toisen_siirto}")
        return toisen_siirto

    def _siirron_jalkeen(self, ensimmaisen_siirto, toisen_siirto):
        self._tekoaly.aseta_siirto(ensimmaisen_siirto)
