from kps_pelaaja_vs_pelaaja import KPSPelaajaVsPelaaja
from kps_tekoaly import KPSTekoaly
from kps_parempi_tekoaly import KPSParempiTekoaly
from tekoaly import Tekoaly
from tekoaly_parannettu import TekoalyParannettu


PELIT = {
    "a": (KPSPelaajaVsPelaaja, None),
    "b": (KPSTekoaly, Tekoaly),
    "c": (KPSParempiTekoaly, lambda: TekoalyParannettu(10)),
}


def luo_peli(tyyppi):
    peliasetus = PELIT.get(tyyppi)
    if peliasetus is None:
        return None

    peliluokka, _ = peliasetus
    return peliluokka()


def luo_tekoaly(tyyppi):
    peliasetus = PELIT.get(tyyppi)
    if peliasetus is None:
        raise ValueError("Tuntematon pelimuoto")

    _, tekoalyluokka = peliasetus
    if tekoalyluokka is None:
        return None
    return tekoalyluokka()
