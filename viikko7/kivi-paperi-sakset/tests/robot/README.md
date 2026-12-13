# Selainkäyttöliittymän Robot Framework -testit

Testit käynnistävät sovelluksen itse, avaavat Chromiumin ja sulkevat molemmat
testien jälkeen. Ne kattavat aloitusnäkymän, molemmat tekoälyt, kaksinpelin,
kierroksen tuloksen, tasapelin, pisteiden nollauksen sekä pelin päättymisen,
kun jompikumpi osapuoli saavuttaa viisi kierrosvoittoa.

Asenna riippuvuudet ja Browser-kirjaston selaimet projektin juuresta:

```sh
uv sync --dev
```

Testit käyttävät SeleniumLibrarya sekä Chromen/Chromiumin chromedriveria.
Jos chromedriver ei ole PATH-ympäristömuuttujassa, Selenium Manager pyrkii
lataamaan selaimeen sopivan ajurin automaattisesti.

Aja testit:

```sh
uv run robot tests/robot/kps_browser.robot
```

Testitulokset (`output.xml`, `log.html` ja `report.html`) syntyvät projektin
juureen; ne on lisätty `.gitignore`-tiedostoon.
