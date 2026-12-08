import json
import sys


def rank_destinations(data):
    destinations = data.get("destinations", [])
    voters = data.get("voters", [])

    if not destinations or not voters:
        return {"error": "Both 'destinations' and 'voters' lists are required."}

    n_dest = len(destinations)
    scores = {}
    warnings = {}

    for d in destinations:
        name = d["name"]
        scores[name] = 0
        warnings[name] = []

    for v in voters:
        v_name = v.get("name", "Traveler")
        ranks = v.get("rankings", [])
        cap = v.get("max_budget", None)

        for idx in range(len(ranks)):
            choice = ranks[idx]
            if choice in scores:
                pts = max(1, n_dest - idx)
                scores[choice] += pts

        if cap is not None:
            for d in destinations:
                d_name = d["name"]
                cost = d.get("estimated_cost_per_person", 0)
                if cost > cap:
                    scores[d_name] -= 2
                    warnings[d_name].append(
                        f"{v_name}'s budget ({cap}) is below estimated cost ({cost})"
                    )

    result = []
    for d in destinations:
        d_name = d["name"]
        result.append({
            "destination": d_name,
            "consensus_score": scores[d_name],
            "estimated_cost_per_person": d.get("estimated_cost_per_person", 0),
            "budget_warnings": warnings[d_name],
        })

    m = len(result)
    for i in range(m):
        best = i
        for j in range(i + 1, m):
            if result[j]["consensus_score"] > result[best]["consensus_score"]:
                best = j
        result[i], result[best] = result[best], result[i]

    return {
        "winner": result[0]["destination"],
        "rankings": result,
    }


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sample = {
            "destinations": [
                {"name": "Manali", "estimated_cost_per_person": 8000},
                {"name": "Jaipur", "estimated_cost_per_person": 6500},
                {"name": "Rishikesh", "estimated_cost_per_person": 5500},
            ],
            "voters": [
                {
                    "name": "Rimshi",
                    "rankings": ["Manali", "Rishikesh", "Jaipur"],
                    "max_budget": 9000,
                },
                {
                    "name": "Aman",
                    "rankings": ["Rishikesh", "Manali", "Jaipur"],
                    "max_budget": 7000,
                },
                {
                    "name": "Sneha",
                    "rankings": ["Rishikesh", "Jaipur", "Manali"],
                    "max_budget": 6000,
                },
            ],
        }
        print(json.dumps(rank_destinations(sample), indent=2))
    else:
        arg = sys.argv[1]
        if arg.endswith(".json"):
            with open(arg, "r", encoding="utf-8") as f:
                payload = json.load(f)
        else:
            payload = json.loads(arg)
        print(json.dumps(rank_destinations(payload), indent=2))
