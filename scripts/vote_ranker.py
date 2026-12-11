import json
import sys


def _to_float(val, default=0.0):
    try:
        num = float(val)
        return num if num >= 0 else default
    except (TypeError, ValueError):
        return default


def rank_destinations(data):
    if not isinstance(data, dict):
        return {"error": "Input payload must be a JSON object."}

    destinations = data.get("destinations", [])
    voters = data.get("voters", [])

    if not isinstance(destinations, list) or not isinstance(voters, list):
        return {"error": "'destinations' and 'voters' must be lists."}

    if not destinations or not voters:
        return {"error": "Both 'destinations' and 'voters' lists are required."}

    n_dest = len(destinations)
    scores = {}
    warnings = {}
    costs = {}
    ordered_names = []

    for d in destinations:
        if not isinstance(d, dict) or not str(d.get("name", "")).strip():
            continue
        name = str(d["name"]).strip()
        if name not in scores:
            scores[name] = 0
            warnings[name] = []
            costs[name] = _to_float(d.get("estimated_cost_per_person", 0), 0.0)
            ordered_names.append(name)

    if not ordered_names:
        return {"error": "At least one valid destination with a 'name' is required."}

    for v in voters:
        if not isinstance(v, dict):
            continue
        v_name = str(v.get("name", "Traveler")).strip() or "Traveler"
        ranks = v.get("rankings", [])
        raw_cap = v.get("max_budget", None)

        seen_choices = set()
        if isinstance(ranks, list):
            for idx, raw_choice in enumerate(ranks):
                choice = str(raw_choice).strip()
                if choice in scores and choice not in seen_choices:
                    seen_choices.add(choice)
                    pts = max(1, n_dest - idx)
                    scores[choice] += pts

        if raw_cap is not None:
            try:
                cap = float(raw_cap)
                if cap >= 0:
                    for d_name in ordered_names:
                        cost = costs[d_name]
                        if cost > cap:
                            scores[d_name] -= 2
                            warnings[d_name].append(
                                f"{v_name}'s budget ({cap:g}) is below estimated cost ({cost:g})"
                            )
            except (TypeError, ValueError):
                pass

    result = []
    for d_name in ordered_names:
        result.append({
            "destination": d_name,
            "consensus_score": scores[d_name],
            "estimated_cost_per_person": round(costs[d_name], 2),
            "budget_warnings": warnings[d_name],
        })

    m = len(result)
    for i in range(m):
        best = i
        for j in range(i + 1, m):
            curr = result[j]
            top = result[best]
            if (
                curr["consensus_score"] > top["consensus_score"]
                or (
                    curr["consensus_score"] == top["consensus_score"]
                    and len(curr["budget_warnings"]) < len(top["budget_warnings"])
                )
                or (
                    curr["consensus_score"] == top["consensus_score"]
                    and len(curr["budget_warnings"]) == len(top["budget_warnings"])
                    and curr["estimated_cost_per_person"] < top["estimated_cost_per_person"]
                )
            ):
                best = j
        result[i], result[best] = result[best], result[i]

    return {
        "winner": result[0]["destination"],
        "rankings": result,
    }


def _load_cli_payload(arg):
    if arg.endswith(".json"):
        with open(arg, "r", encoding="utf-8") as f:
            return json.load(f)
    return json.loads(arg)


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
        try:
            payload = _load_cli_payload(sys.argv[1])
            print(json.dumps(rank_destinations(payload), indent=2))
        except (OSError, json.JSONDecodeError) as exc:
            print(json.dumps({"error": f"Failed to load input: {exc}"}, indent=2))
            sys.exit(1)
