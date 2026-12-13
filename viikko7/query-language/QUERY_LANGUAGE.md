# Kyselykieli

Ohjelman `parse`-funktiolla voi muuntaa kyselymerkkijonon matcher-olioksi ja
käyttää sitä pelaajien suodattamiseen `Statistics.matches`-metodilla.

```python
from matchers import parse

matcher = parse("team = NYR and goals >= 10 and goals < 20")

for player in stats.matches(matcher):
    print(player)
```

## Syntaksi

Kysely muodostuu yhdestä tai useammasta ehdosta. Ehtojen välissä voi käyttää
pienillä kirjaimilla kirjoitettuja `and`- ja `or`-operaattoreita.

| Ehto | Merkitys | Esimerkki |
| --- | --- | --- |
| `team = JOUKKUE` | Pelaajan joukkue vastaa annettua tunnusta. | `team = NYR` |
| `goals >= LUKU` | Maalien määrä on vähintään luku. | `goals >= 10` |
| `goals < LUKU` | Maalien määrä on lukua pienempi. | `goals < 20` |
| `assists >= LUKU`, `assists < LUKU` | Syöttöjen määrää vertaillaan lukuun. | `assists >= 10` |
| `points >= LUKU`, `points < LUKU` | Pisteiden määrää vertaillaan lukuun. | `points >= 50` |

Joukkue-ehto tukee `=`-operaattoria. Tilastokenttien `goals`, `assists` ja
`points` vertailuissa tuetaan operaattoreita `>=` ja `<`. Lukuarvojen tulee olla
kokonaislukuja. Ehtojen ja operaattorien ympärillä tulee olla välilyönnit,
esimerkiksi `goals >= 10`.

### Loogiset operaattorit

`and` sitoo vahvemmin kuin `or`. Peräkkäiset `and`-ehdot muodostavat siis yhden
ryhmän, ja `or` erottaa vaihtoehtoiset ryhmät. Esimerkiksi:

```text
team = PHI and assists >= 10 and goals < 10 or team = EDM and points >= 50
```

tarkoittaa seuraavaa:

```text
(team = PHI and assists >= 10 and goals < 10)
or
(team = EDM and points >= 50)
```

Kyselykielen tässä versiossa ei ole sulkeita, `!=`- tai `<=`-operaattoreita
eikä muita loogisia operaattoreita. Tuntematon ehto, virheellinen rakenne,
tyhjä kysely tai epäkelpo lukuarvo aiheuttaa `ValueError`-poikkeuksen.

## Toteutuksen rakenne

`parse` on toteutettu `src/matchers.py`-tiedostossa `QueryBuilder`-luokan
yhteydessä. Se jakaa kyselyn välilyöntien kohdalta ja käsittelee ehdot
vasemmalta oikealle. Ehdon tunnistamisen jälkeen se kutsuu vastaavaa
`QueryBuilder`-metodia:

- `team = ...` → `plays_in(...)`
- `kenttä >= luku` → `has_at_least(...)`
- `kenttä < luku` → `has_fewer_than(...)`

Näin ehtojen vertailulogiikka jää nykyisille matcher-luokille. `and`-ehdot
kertyvät samaan `QueryBuilder`-olioon. Jokaisen `or`-operaattorin kohdalla
valmis ryhmä tallennetaan vaihtoehdoksi ja aloitetaan uusi builder. Ryhmät
yhdistetään lopuksi `QueryBuilder.one_of(...)`-metodilla.

```mermaid
flowchart TD
    A["Kyselymerkkijono"] --> B["Jaa välilyöntien kohdalta"]
    B --> C["Tunnista ehto"]
    C --> D{"Ehdon tyyppi"}
    D -->|"team = ..."| E["QueryBuilder.plays_in"]
    D -->|"kenttä >= luku"| F["QueryBuilder.has_at_least"]
    D -->|"kenttä < luku"| G["QueryBuilder.has_fewer_than"]
    E --> H{"Seuraava operaattori"}
    F --> H
    G --> H
    H -->|"and"| C
    H -->|"or"| I["Tallenna nykyinen ryhmä ja aloita uusi"]
    I --> C
    H -->|"Kysely päättyy"| J["Yhdistä ryhmät one_of-metodilla"]
    J --> K["Matcher-olio"]
```

Ryhmittelyn vaikutus näkyy seuraavassa rakenteessa: jokainen sisempi ryhmä
vastaa builderin tuottamaa `And`-matcher-oliota, ja vaihtoehtoiset ryhmät
yhdistetään `Or`-matcher-olioksi `one_of`-metodin kautta.

```mermaid
flowchart LR
    A["team = PHI"] --> P["PHI-ryhmän QueryBuilder"]
    B["assists >= 10"] --> P
    C["goals < 10"] --> P
    P --> D["And-matcher"]
    E["team = EDM"] --> Q["EDM-ryhmän QueryBuilder"]
    F["points >= 50"] --> Q
    Q --> G["And-matcher"]
    D --> H["QueryBuilder.one_of"]
    G --> H
    H --> I["Or-matcher"]
```

## Testit

Parserin yksikkötestit löytyvät tiedostosta `tests/test_parse.py`. Ne testaavat
yksittäisiä ehtoja, `and`-operaattorin etusijaa `or`-operaattoriin nähden,
matcher-olion käyttöä `Statistics.matches`-metodissa sekä virheellisten
kyselyjen hylkäämistä. Testit voi ajaa projektin juurihakemistosta:

```sh
PYTHONPATH=src python3 -m unittest discover -s tests -v
```
