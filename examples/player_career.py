"""A player's career, season by season. Needs the Results plan.

Run: HANDBALL_API_KEY=... python examples/player_career.py "bruno levak"
"""

import sys

from handballapi import APIError, Client

name = sys.argv[1] if len(sys.argv) > 1 else "bruno levak"
with Client() as handball:
    try:
        found = handball.players.list(name)
        if not len(found):
            sys.exit(f"No player found for {name}")
        player = max(found, key=lambda x: x["matches"])
        seasons = handball.players.seasons(player["player_id"])
        total = handball.players.career(player["player_id"])["totals"]
    except APIError as e:
        sys.exit(str(e))
    print(f"{player['name']}: {total['matches']} matches, {total['goals']} goals\n")
    for s in seasons:
        print(f"  {s['season']:<10} {s['team']['name']:<28} {s['matches']:>3} matches {s['goals']:>4} goals  {s['competition']['name']}")
