import unittest

from matchers import QueryBuilder, parse
from player import Player
from statistics import Statistics


class ParseTest(unittest.TestCase):
    def test_parses_team_condition(self):
        matcher = parse("team = NYR")

        self.assertTrue(matcher.test(Player("Player", "NYR", 0, 0)))
        self.assertFalse(matcher.test(Player("Player", "BOS", 0, 0)))

    def test_parses_numeric_conditions_using_query_builder(self):
        matcher = parse("goals >= 10 and goals < 20")
        expected = QueryBuilder().has_at_least(10, "goals").has_fewer_than(20, "goals").build()

        for goals in (9, 10, 19, 20):
            player = Player("Player", "NYR", goals, 0)
            self.assertEqual(expected.test(player), matcher.test(player))

    def test_and_has_precedence_over_or(self):
        matcher = parse(
            "team = PHI and assists >= 10 and goals < 10 "
            "or team = EDM and points >= 50"
        )
        players = [
            Player("First", "PHI", 9, 10),
            Player("Second", "PHI", 10, 10),
            Player("Third", "EDM", 30, 20),
            Player("Fourth", "EDM", 30, 19),
            Player("Fifth", "NYR", 40, 20),
        ]

        self.assertEqual(
            ["First", "Third"],
            [player.name for player in players if matcher.test(player)],
        )

    def test_parsed_matcher_works_with_statistics_matches(self):
        players = [
            Player("A", "NYR", 10, 1),
            Player("B", "NYR", 19, 1),
            Player("C", "NYR", 20, 1),
            Player("D", "BOS", 12, 1),
        ]

        class Reader:
            def get_players(self):
                return players

        stats = Statistics(Reader())
        matcher = parse("team = NYR and goals >= 10 and goals < 20")

        self.assertEqual(["A", "B"], [player.name for player in stats.matches(matcher)])

    def test_rejects_empty_query(self):
        with self.assertRaises(ValueError):
            parse("   ")

    def test_rejects_unknown_field(self):
        with self.assertRaises(ValueError):
            parse("salary >= 10")

    def test_rejects_non_integer_numeric_value(self):
        with self.assertRaises(ValueError):
            parse("goals >= ten")

    def test_rejects_trailing_logical_operator(self):
        with self.assertRaises(ValueError):
            parse("team = NYR and")


if __name__ == "__main__":
    unittest.main()
