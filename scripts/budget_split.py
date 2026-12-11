import json
import sys


def split_budget(data):
    if not isinstance(data, dict):
        return {"error": "Input payload must be a JSON object."}

    raw_members = data.get("members", [])
    if not isinstance(raw_members, list) or not raw_members:
        return {"error": "A non-empty 'members' list is required."}

    members = []
    for m in raw_members:
        name = str(m).strip()
        if name and name not in members:
            members.append(name)

    if not members:
        return {"error": "At least one valid member name is required."}

    expenses = data.get("expenses", [])
    if not isinstance(expenses, list):
        return {"error": "'expenses' must be a list."}

    paid = {m: 0.0 for m in members}
    owed = {m: 0.0 for m in members}
    skipped_expenses = []
    total = 0.0

    for idx, exp in enumerate(expenses):
        if not isinstance(exp, dict):
            skipped_expenses.append({"index": idx, "reason": "Expense entry is not an object."})
            continue

        try:
            amt = float(exp.get("amount", 0))
        except (TypeError, ValueError):
            skipped_expenses.append({"index": idx, "reason": "Invalid amount."})
            continue

        if amt <= 0:
            skipped_expenses.append({"index": idx, "reason": "Amount must be greater than 0."})
            continue

        payer = str(exp.get("paid_by", "")).strip()
        if payer not in paid:
            skipped_expenses.append({"index": idx, "reason": f"Unknown payer '{payer}'."})
            continue

        raw_group = exp.get("split_between", members)
        if not isinstance(raw_group, list) or not raw_group:
            skipped_expenses.append({"index": idx, "reason": "Empty 'split_between' list."})
            continue

        group = []
        for p in raw_group:
            p_name = str(p).strip()
            if p_name in owed and p_name not in group:
                group.append(p_name)

        if not group:
            skipped_expenses.append({"index": idx, "reason": "No valid members in 'split_between'."})
            continue

        total += amt
        paid[payer] += amt
        share = amt / len(group)

        for p in group:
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
            debtors.append([m, round(-net, 2)])
        elif net > 0.01:
            creditors.append([m, net])

    settlements = []
    i = 0
    j = 0
    while i < len(debtors) and j < len(creditors):
        d_name, d_amt = debtors[i]
        c_name, c_amt = creditors[j]

        transfer = round(min(d_amt, c_amt), 2)
        if transfer > 0:
            settlements.append({
                "from": d_name,
                "to": c_name,
                "amount": transfer,
            })

        debtors[i][1] = round(d_amt - transfer, 2)
        creditors[j][1] = round(c_amt - transfer, 2)

        if debtors[i][1] <= 0.01:
            i += 1
        if creditors[j][1] <= 0.01:
            j += 1

    result = {
        "total_trip_cost": round(total, 2),
        "member_summary": summary,
        "settlements": settlements,
    }
    if skipped_expenses:
        result["skipped_expenses"] = skipped_expenses
    return result


def _load_cli_payload(arg):
    if arg.endswith(".json"):
        with open(arg, "r", encoding="utf-8") as f:
            return json.load(f)
    return json.loads(arg)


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
        try:
            payload = _load_cli_payload(sys.argv[1])
            print(json.dumps(split_budget(payload), indent=2))
        except (OSError, json.JSONDecodeError) as exc:
            print(json.dumps({"error": f"Failed to load input: {exc}"}, indent=2))
            sys.exit(1)
