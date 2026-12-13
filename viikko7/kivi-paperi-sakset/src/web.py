"""Yksinkertainen selainkäyttöliittymä kivi-paperi-sakset-peliin."""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import uuid

from tekoaly import Tekoaly
from tekoaly_parannettu import TekoalyParannettu
from tuomari import Tuomari


WEB_DIR = Path(__file__).parent / "web"
PELIT = {}
SIIRROT = {"k": "Kivi", "p": "Paperi", "s": "Sakset"}
VOITTOON_TARVITTAVAT_KIERROKSET = 3


def uusi_peli(tyyppi):
    if tyyppi not in ("a", "b", "c"):
        raise ValueError("Tuntematon pelimuoto")

    tekoaly = Tekoaly() if tyyppi == "b" else TekoalyParannettu(10) if tyyppi == "c" else None
    return {"tyyppi": tyyppi, "tuomari": Tuomari(), "tekoaly": tekoaly}


class Pelipalvelin(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/api/game":
            peli = self._hae_peli()
            if peli is None:
                return
            self._json_vastaus(self._pelin_tiedot(peli))
            return

        polku = "/index.html" if self.path == "/" else self.path
        tiedosto = (WEB_DIR / polku.lstrip("/")).resolve()
        if WEB_DIR.resolve() not in tiedosto.parents or not tiedosto.is_file():
            self.send_error(404)
            return

        sisalto = tiedosto.read_bytes()
        sisaltotyypit = {
            ".html": "text/html; charset=utf-8",
            ".css": "text/css; charset=utf-8",
            ".js": "text/javascript; charset=utf-8",
        }
        self.send_response(200)
        self.send_header("Content-Type", sisaltotyypit.get(tiedosto.suffix, "application/octet-stream"))
        self.send_header("Content-Length", str(len(sisalto)))
        self.end_headers()
        self.wfile.write(sisalto)

    def do_POST(self):
        if self.path != "/api/game":
            self.send_error(404)
            return

        peli = self._hae_peli()
        if peli is None:
            return

        try:
            pituus = int(self.headers.get("Content-Length", "0"))
            data = json.loads(self.rfile.read(pituus))
            if data.get("action") == "start":
                peli = uusi_peli(data.get("mode"))
                self._aseta_peli(peli)
                self._json_vastaus(self._pelin_tiedot(peli))
                return

            if data.get("action") == "reset":
                peli = uusi_peli(peli["tyyppi"]) if peli else uusi_peli("b")
                self._aseta_peli(peli)
                self._json_vastaus(self._pelin_tiedot(peli))
                return

            if self._voittaja(peli) is not None:
                self._json_vastaus({"error": "Peli on päättynyt. Aloita uusi peli."}, status=409)
                return

            if peli is None:
                raise ValueError("Valitse ensin pelimuoto")

            eka = data.get("playerMove")
            toka = data.get("opponentMove")
            if eka not in SIIRROT:
                raise ValueError("Valitse kivi, paperi tai sakset")
            if peli["tyyppi"] == "a":
                if toka not in SIIRROT:
                    raise ValueError("Valitse myös toisen pelaajan siirto")
            else:
                toka = peli["tekoaly"].anna_siirto()

            tuomari = peli["tuomari"]
            pisteet_ennen = (tuomari.ekan_pisteet, tuomari.tokan_pisteet, tuomari.tasapelit)
            tuomari.kirjaa_siirto(eka, toka)
            pisteet_jalkeen = (tuomari.ekan_pisteet, tuomari.tokan_pisteet, tuomari.tasapelit)
            tulos = "Tasapeli!"
            if pisteet_jalkeen[0] > pisteet_ennen[0]:
                tulos = "Sinä voitit kierroksen!" if peli["tyyppi"] != "a" else "Pelaaja 1 voitti kierroksen!"
            elif pisteet_jalkeen[1] > pisteet_ennen[1]:
                tulos = "Tietokone voitti kierroksen!" if peli["tyyppi"] != "a" else "Pelaaja 2 voitti kierroksen!"

            if peli["tekoaly"] is not None:
                peli["tekoaly"].aseta_siirto(eka)

            self._json_vastaus({
                **self._pelin_tiedot(peli),
                "round": {"playerMove": eka, "opponentMove": toka, "result": tulos},
            })
        except (ValueError, json.JSONDecodeError) as virhe:
            self._json_vastaus({"error": str(virhe)}, status=400)

    def _hae_peli(self):
        session_id = self._session_id()
        if session_id not in PELIT:
            PELIT[session_id] = uusi_peli("b")
        return PELIT[session_id]

    def _aseta_peli(self, peli):
        PELIT[self._session_id()] = peli

    def _session_id(self):
        if hasattr(self, "_kps_session"):
            return self._kps_session
        for cookie in self.headers.get("Cookie", "").split(";"):
            nimi, _, arvo = cookie.strip().partition("=")
            if nimi == "kps_session" and arvo:
                self._kps_session = arvo
                return self._kps_session
        self._kps_session = uuid.uuid4().hex
        self._new_session = True
        return self._kps_session

    def _pelin_tiedot(self, peli):
        tuomari = peli["tuomari"]
        return {
            "mode": peli["tyyppi"],
            "winner": self._voittaja(peli),
            "score": {
                "player": tuomari.ekan_pisteet,
                "opponent": tuomari.tokan_pisteet,
                "draws": tuomari.tasapelit,
            },
        }

    def _voittaja(self, peli):
        if peli is None:
            return None
        tuomari = peli["tuomari"]
        if tuomari.ekan_pisteet >= VOITTOON_TARVITTAVAT_KIERROKSET and tuomari.ekan_pisteet - tuomari.tokan_pisteet >= 2:
            return "player"
        if tuomari.tokan_pisteet >= VOITTOON_TARVITTAVAT_KIERROKSET and tuomari.tokan_pisteet - tuomari.ekan_pisteet >= 2:
            return "opponent"
        return None

    def _json_vastaus(self, data, status=200):
        sisalto = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(sisalto)))
        if getattr(self, "_new_session", False):
            self.send_header("Set-Cookie", f"kps_session={self._kps_session}; Path=/; SameSite=Lax")
        self.end_headers()
        self.wfile.write(sisalto)

    def log_message(self, format, *args):
        # Pidetään kehityspalvelimen loki tiiviinä.
        super().log_message(format, *args)


if __name__ == "__main__":
    osoite = ("127.0.0.1", 8000)
    print(f"Peli käynnissä osoitteessa http://{osoite[0]}:{osoite[1]}")
    ThreadingHTTPServer(osoite, Pelipalvelin).serve_forever()
