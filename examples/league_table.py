"""The table and top scorers of a league. Needs the Results plan.

Run: HANDBALL_API_KEY=... python examples/league_table.py cp_xnsh47qz
"""

import sys

from handballapi import APIError, Client

competition_id = sys.argv[1] if len(sys.argv) > 1 else "cp_xnsh47qz"
with Client() as handball:
    try:
        competition = handball.competitions.get(competition_id)
        season = competition["latest_season"]
        table = handball.competitions.table(competition_id, season)
        scorers = handball.competitions.scorers(competition_id, season, limit=10)
    except APIError as e:
        sys.exit(str(e))
    print(f"{competition['name']} {season}\n\n     {'':<30}  P   W   D   L   Goals    Pts")
    for r in table:
        print(f"{r['rank']:>3}  {r['name'][:30]:<30} {r['played']:>2} {r['won']:>3} {r['drawn']:>3} {r['lost']:>3} {r['goals_for']:>4}:{r['goals_against']:<4} {r['points']:>3}")
    print("\nTop scorers")
    for r in scorers:
        print(f"{r['rank']:>3}  {r['name']:<28} {r['team']:<28} {r['goals']}")
