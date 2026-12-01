from statistics import Statistics
from player_reader import PlayerReader
from matchers import QueryBuilder, parse

def main():
    url = "https://studies.cs.helsinki.fi//nhlstats/2024-25/players.txt"
    reader = PlayerReader(url)
    stats = Statistics(reader)

    query = QueryBuilder()
    matcher = parse("team = NYR and goals >= 10 and goals < 20")

    for player in stats.matches(matcher):
        print(player)


if __name__ == "__main__":
    main()
