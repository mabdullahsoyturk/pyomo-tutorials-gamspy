"""Knapsack with several copies per item in binary expansion (exercises-2/knapsack_integer_soln.py)."""

import gamspy as gp

ITEMS = {"hammer": (8, 5), "wrench": (3, 7), "screwdriver": (6, 4), "towel": (11, 3)}  # benefit, weight
MAX_WEIGHT = 14
MAX_COPIES = 5


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=list(ITEMS), description="items")
    n = gp.Set(m, "n", records=range(MAX_COPIES + 1), description="number of copies")
    benefit = gp.Parameter(m, "benefit", domain=i, records=[(k, v[0]) for k, v in ITEMS.items()])
    weight = gp.Parameter(m, "weight", domain=i, records=[(k, v[1]) for k, v in ITEMS.items()])

    x = gp.Variable(m, "x", domain=i)
    q = gp.Variable(m, "q", type="binary", domain=[i, n])

    capacity = gp.Equation(m, "capacity")
    capacity[...] = gp.Sum(i, weight[i] * x[i]) <= MAX_WEIGHT

    x_integer = gp.Equation(m, "x_integer", domain=i)
    x_integer[i] = x[i] == gp.Sum(n, n.val * q[i, n])

    model = gp.Model(
        m,
        "knapsack_integer",
        equations=[capacity, x_integer],
        problem="MIP",
        sense="max",
        objective=gp.Sum(i, benefit[i] * x[i]),
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value, "x": x.toDict()}


if __name__ == "__main__":
    print(solve())
