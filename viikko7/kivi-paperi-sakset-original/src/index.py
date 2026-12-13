from pelitehdas import luo_peli


def main():
    while True:
        print("Valitse pelataanko"
              "\n (a) Ihminen vastaan ihminen"
              "\n (b) Ihminen vastaan yksinkertainen tekoäly"
              "\n (c) Ihminen vastaan parannettu tekoäly"
              "\nMuilla valinnoilla lopetetaan"
              )

        peli = luo_peli(input())
        if peli is None:
            break

        print(
            "Peli loppuu kun pelaaja antaa virheellisen siirron eli jonkun muun kuin k, p tai s"
        )
        peli.pelaa()


if __name__ == "__main__":
    main()
