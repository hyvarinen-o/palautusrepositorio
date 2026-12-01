
import re


class QueryBuilder:
    def __init__(self, matchers=None):
        self._matchers = list(matchers) if matchers is not None else []

    def plays_in(self, team):
        return QueryBuilder(self._matchers + [PlaysIn(team)])

    def has_at_least(self, value, attr):
        return QueryBuilder(self._matchers + [HasAtLeast(value, attr)])

    def has_fewer_than(self, value, attr):
        return QueryBuilder(self._matchers + [HasFewerThan(value, attr)])

    def _with(self, matcher):
        return QueryBuilder(self._matchers + [matcher])

    def one_of(self, *queries):
        alternatives = [query.build() for query in queries]
        return self._with(Or(*alternatives))

    def build(self):
        if not self._matchers:
            return All()
        return And(*self._matchers)


def parse(query):
    """Parse a query string into a matcher built with QueryBuilder.

    Supported conditions are ``team = NAME``, ``FIELD >= NUMBER`` and
    ``FIELD < NUMBER``. ``and`` has higher precedence than ``or``.
    """
    tokens = query.split()
    if not tokens:
        raise ValueError("Query must not be empty")

    alternatives = []
    builder = QueryBuilder()
    position = 0

    while position < len(tokens):
        if position + 2 >= len(tokens):
            raise ValueError("Expected a field, operator, and value")

        field, operator, value = tokens[position:position + 3]
        if field == "team" and operator == "=":
            builder = builder.plays_in(value)
        elif field in {"goals", "assists", "points"} and operator in {">=", "<"}:
            if re.fullmatch(r"-?\d+", value) is None:
                raise ValueError(f"Expected an integer value for {field}: {value}")
            number = int(value)
            if operator == ">=":
                builder = builder.has_at_least(number, field)
            else:
                builder = builder.has_fewer_than(number, field)
        else:
            raise ValueError(f"Unsupported condition: {field} {operator} {value}")

        position += 3
        if position == len(tokens):
            alternatives.append(builder)
            break

        logical_operator = tokens[position]
        if logical_operator not in {"and", "or"}:
            raise ValueError(f"Expected 'and' or 'or', got: {logical_operator}")
        position += 1
        if position == len(tokens):
            raise ValueError(f"Expected a condition after '{logical_operator}'")

        if logical_operator == "or":
            alternatives.append(builder)
            builder = QueryBuilder()

    if len(alternatives) == 1:
        return alternatives[0].build()

    return QueryBuilder().one_of(*alternatives).build()






class And:
    def __init__(self, *matchers):
        self._matchers = matchers

    def test(self, player):
        for matcher in self._matchers:
            if not matcher.test(player):
                return False

        return True


class PlaysIn:
    def __init__(self, team):
        self._team = team

    def test(self, player):
        return player.team == self._team


class HasAtLeast:
    def __init__(self, value, attr):
        self._value = value
        self._attr = attr

    def test(self, player):
        player_value = getattr(player, self._attr)

        return player_value >= self._value

class All:
    def __init__(self):
        pass

    def test(self, player):
        return True

class Not:
    def __init__(self, condition):
        self._condition = condition
    
    def test(self, player):
        return not self._condition.test(player)

class HasFewerThan:
    def __init__(self, value, attribute):
        self._value = value
        self._attribute = attribute

    def test(self, player):
        player_value = getattr(player, self._attribute)

        return player_value < self._value

class Or:
    def __init__(self, *matchers):
        self._matchers = matchers

    def test(self, player):
        status = False
        for matcher in self._matchers:
            if matcher.test(player):
                status = True
        return status
