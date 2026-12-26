"""Knapsack re-solved for a range of wrench values (exercises-3/knapsack_mutable_parameter_soln.py).

GAMSPy parameters are always mutable; assigning a new value and solving again is enough.
"""

import gamspy as gp

ITEMS = {"hammer": (8, 5), "wrench": (3, 7), "screwdriver": (6, 4), "towel": (11, 3)}  # benefit, weight
MAX_WEIGHT = 14


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=list(ITEMS), description="items")
    item_benefit = gp.Parameter(m, "item_benefit", domain=i, records=[(k, v[0]) for k, v in ITEMS.items()])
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
        objective=gp.Sum(i, item_benefit[i] * x[i]),
    )
    objectives, wrench_selected = {}, {}
    for wrench_benefit in range(1, 11):
        item_benefit["wrench"] = wrench_benefit
        model.solve(options=gp.Options(relative_optimality_gap=0))
        assert model.status == gp.ModelStatus.OptimalGlobal
        objectives[str(wrench_benefit)] = model.objective_value
        wrench_selected[str(wrench_benefit)] = round(x.toDict()["wrench"])
    return {"objectives": objectives, "wrench_selected": wrench_selected}


if __name__ == "__main__":
    print(solve())
