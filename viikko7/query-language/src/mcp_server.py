from mcp.server import MCPServer
from statistics import Statistics
from player_reader import PlayerReader
from matchers import parse
from pathlib import Path

LOG_FILE = Path(__file__).parent.parent / "mcp.log"


URL = "https://studies.cs.helsinki.fi/nhlstats/2024-25/players"
stats = Statistics(PlayerReader(URL))

mcp = MCPServer("NHL-tilastot")



@mcp.tool()
def log(message: str):
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        print(message, file=f)

def top_scorers(how_many: int) -> list[str]:
    """Return the players with the most points in the NHL 2024-25 season."""
    return [str(player) for player in stats.top_scorers(how_many)]


@mcp.tool()
def team_players(team: str) -> list[str]:
    """Return the players on the given team."""
    return [str(player) for player in stats.team(team)]


@mcp.tool()
def query_players(query: str) -> str:
    """Return the players matching a query as a newline-separated string."""
    return "\n".join(str(player) for player in stats.matches(parse(query)))


if __name__ == "__main__":
    mcp.run()
