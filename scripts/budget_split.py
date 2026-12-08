import json
import sys


def split_budget(data):
    members = data.get("members", [])
    expenses = data.get("expenses", [])

    if not members:
        return {"error": "A 'members' list is required."}

    paid = {}
    owed = {}
    for m in members:
        paid[m] = 0.0
        owed[m] = 0.0

    total = 0.0

    for exp in expenses:
        amt = float(exp.get("amount", 0))
        payer = exp.get("paid_by")
        group = exp.get("split_between", members)

        if payer not in paid or not group:
            continue

        total += amt
        paid[payer] += amt
        share = amt / len(group)

        for p in group:
            if p in owed:
                owed[p] += share

    summary = []
    debtors = []
    creditors = []

    for m in members:
        net = round(paid[m] - owed[m], 2)
        summary.append({
            "member": m,
            "total_paid": round(paid[m], 2),
            "fair_share": round(owed[m], 2),
            "net_balance": net,
        })
        if net < -0.01:
            debtors.append([m, -net])
        elif net > 0.01:
            creditors.append([m, net])

    settlements = []
    i = 0
    j = 0
    while i < len(debtors) and j < len(creditors):
        d_name, d_amt = debtors[i]
        c_name, c_amt = creditors[j]

        t = round(min(d_amt, c_amt), 2)
        if t > 0:
            settlements.append({
                "from": d_name,
                "to": c_name,
                "amount": t,
            })

        debtors[i][1] = round(d_amt - t, 2)
        creditors[j][1] = round(c_amt - t, 2)

        if debtors[i][1] <= 0.01:
            i += 1
        if creditors[j][1] <= 0.01:
            j += 1

    return {
        "total_trip_cost": round(total, 2),
        "member_summary": summary,
        "settlements": settlements,
    }


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sample = {
            "members": ["Rimshi", "Aman", "Sneha"],
            "expenses": [
                {
                    "item": "Hotel",
                    "amount": 6000,
                    "paid_by": "Rimshi",
                    "split_between": ["Rimshi", "Aman", "Sneha"],
                },
                {
                    "item": "Cab",
                    "amount": 1500,
                    "paid_by": "Aman",
                    "split_between": ["Rimshi", "Aman", "Sneha"],
                },
                {
                    "item": "River Rafting",
                    "amount": 2000,
                    "paid_by": "Sneha",
                    "split_between": ["Rimshi", "Sneha"],
                },
            ],
        }
        print(json.dumps(split_budget(sample), indent=2))
    else:
        arg = sys.argv[1]
        if arg.endswith(".json"):
            with open(arg, "r", encoding="utf-8") as f:
                payload = json.load(f)
        else:
            payload = json.loads(arg)
        print(json.dumps(split_budget(payload), indent=2))
