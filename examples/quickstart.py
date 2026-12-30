"""The latest handball results and the next fixtures. Works on the free key.

Run: HANDBALL_API_KEY=... python examples/quickstart.py
"""

from handballapi import Client


def show(matches: list) -> None:
    by_competition = {}
    for m in matches:
        by_competition.setdefault((m["competition"]["country"], m["competition"]["name"]), []).append(m)
    for (country, name), found in sorted(by_competition.items()):
        print(f"{country}  {name}")
        for m in found:
            home, away = m["home"], m["away"]
            score = f"{home['goals']} - {away['goals']}" if home["goals"] is not None else "v"
            print(f"  {home['name']:>32} {score:^9} {away['name']}")


with Client() as handball:
    results = list(handball.results.yesterday().items())
    print("Yesterday" if results else "No matches were finished yesterday.")
    show(results)
    print("\nNext")
    show(list(handball.fixtures.list(14).items(max=30)))
