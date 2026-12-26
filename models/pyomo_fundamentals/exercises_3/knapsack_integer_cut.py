"""Five best knapsack solutions by integer cuts (exercises-3/knapsack_integer_cut_soln.py).

The model is defined once with a cut per iteration. The parameter `last` holds the
solutions found so far; the cut of an iteration that has not run yet is redundant.
"""

import gamspy as gp

ITEMS = {"hammer": (8, 5), "wrench": (3, 7), "screwdriver": (6, 4), "towel": (11, 3)}  # benefit, weight
MAX_WEIGHT = 14
N_SOLUTIONS = 5


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=list(ITEMS), description="items")
    k = gp.Set(m, "k", records=range(1, N_SOLUTIONS + 1), description="iterations")
    done = gp.Set(m, "done", domain=k, description="iterations with a stored solution")
    benefit = gp.Parameter(m, "benefit", domain=i, records=[(j, v[0]) for j, v in ITEMS.items()])
    weight = gp.Parameter(m, "weight", domain=i, records=[(j, v[1]) for j, v in ITEMS.items()])
    last = gp.Parameter(m, "last", domain=[k, i], description="solution found in iteration k")

    x = gp.Variable(m, "x", type="binary", domain=i)

    capacity = gp.Equation(m, "capacity")
    capacity[...] = gp.Sum(i, weight[i] * x[i]) <= MAX_WEIGHT

    int_cut = gp.Equation(m, "int_cut", domain=k, description="differ from solution k in at least one item")
    int_cut[k] = gp.Sum(i, last[k, i] * (1 - x[i]) + (1 - last[k, i]) * x[i]) >= gp.Number(1).where[done[k]]

    model = gp.Model(
        m,
        "knapsack",
        equations=[capacity, int_cut],
        problem="MIP",
        sense="max",
        objective=gp.Sum(i, benefit[i] * x[i]),
    )
    objectives, solutions = [], []
    for iteration in k.toList():
        model.solve(options=gp.Options(relative_optimality_gap=0))
        assert model.status == gp.ModelStatus.OptimalGlobal
        objectives.append(model.objective_value)
        solutions.append(sorted(j for j, level in x.toDict().items() if level > 0.5))
        last[iteration, i] = gp.math.Round(x.l[i])
        done[iteration] = True
    return {"objectives": objectives, "solutions": solutions}


if __name__ == "__main__":
    print(solve())
