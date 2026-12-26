"""Knapsack with a formatted report (exercises-1/knapsack_print_soln.py)."""

import gamspy as gp

ITEMS = {"hammer": (8, 5), "wrench": (3, 7), "screwdriver": (6, 4), "towel": (11, 3)}  # benefit, weight
MAX_WEIGHT = 14


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=list(ITEMS), description="items")
    benefit = gp.Parameter(m, "benefit", domain=i, records=[(k, v[0]) for k, v in ITEMS.items()])
    weight = gp.Parameter(m, "weight", domain=i, records=[(k, v[1]) for k, v in ITEMS.items()])

    x = gp.Variable(m, "x", type="binary", domain=i)

    capacity = gp.Equation(m, "capacity")
    capacity[...] = gp.Sum(i, weight[i] * x[i]) <= MAX_WEIGHT

    model = gp.Model(
        m,
        "knapsack",
        equations=[capacity],
        problem="MIP",
        sense="max",
        objective=gp.Sum(i, benefit[i] * x[i]),
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {
        "objective": model.objective_value,
        "total_weight": gp.Sum(i, weight[i] * x.l[i]).toValue(),
        "selected": [item for item, level in x.toDict().items() if level > 0.5],
    }


def report(result):
    print("Total Weight:", result["total_weight"])
    print("Total Benefit:", result["objective"])
    print(f"{'Item':>12} {'Selected':>12}")
    for item in ITEMS:
        print(f"{item:>12} {'Yes' if item in result['selected'] else 'No':>12}")


if __name__ == "__main__":
    report(solve())
