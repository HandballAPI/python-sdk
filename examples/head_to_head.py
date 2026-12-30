"""Two teams and every match between them. Needs the Results plan.

Run: HANDBALL_API_KEY=... python examples/head_to_head.py tm_ej6098fb tm_46mxfsed
"""

import sys

from handballapi import APIError, Client

one, two = sys.argv[1:3] if len(sys.argv) > 2 else ("tm_ej6098fb", "tm_46mxfsed")
with Client() as handball:
    try:
        a, b = handball.teams.get(one), handball.teams.get(two)
        meetings = handball.teams.head_to_head(one, two)
    except APIError as e:
        sys.exit(str(e))
    r = meetings.meta["summary"]
    print(f"{a['name']} against {b['name']}: {r['won']} won, {r['drawn']} drawn, {r['lost']} lost, goals {r['goals_for']}:{r['goals_against']}\n")
    for m in meetings.items(max=20):
        home, away = m["home"], m["away"]
        print(f"  {m['date_utc'][:10]}  {home['name']:>24} {home['goals']} - {away['goals']} {away['name']}")
