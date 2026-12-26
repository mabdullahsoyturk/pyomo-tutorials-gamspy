"""Strip packing as a disjunctive program, big-M reformulation (GDP/exercises-1/strip_packing_soln.py).

Rectangles are packed without rotation into a strip of width 10 and minimal
length. The disjunction "i before j, j before i, i below j or j below i" gets one
binary per term. Every term has its own big-M, computed from the bounds of the
variables as `gdp.bigm` does.
"""

import gamspy as gp

RECTANGLES = {"0": (6, 6), "1": (3, 8), "2": (4, 5), "3": (2, 3)}  # width, length
STRIP_WIDTH = 10


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=list(RECTANGLES), description="rectangles")
    j = gp.Alias(m, "j", i)
    pair = gp.Set(m, "pair", domain=[i, j])
    pair[i, j] = i.ord < j.ord
    d = gp.Set(m, "d", records=["i_before_j", "j_before_i", "i_below_j", "j_below_i"], description="terms")
    width = gp.Parameter(m, "width", domain=i, records=[(k, v[0]) for k, v in RECTANGLES.items()])
    length = gp.Parameter(m, "length", domain=i, records=[(k, v[1]) for k, v in RECTANGLES.items()])
    length_ub = sum(v[1] for v in RECTANGLES.values())

    x = gp.Variable(m, "x", type="positive", domain=i, description="position along the strip")
    x.up[i] = length_ub
    y = gp.Variable(m, "y", type="positive", domain=i, description="position across the strip")
    y.up[i] = STRIP_WIDTH - width[i]
    max_length = gp.Variable(m, "max_length", type="positive")
    active = gp.Variable(m, "active", type="binary", domain=[i, j, d], description="term d holds for the pair")

    ends_after = gp.Equation(m, "ends_after", domain=i)
    ends_after[i] = max_length >= x[i] + length[i]

    one_term = gp.Equation(m, "one_term", domain=[i, j])
    one_term[pair[i, j]] = gp.Sum(d, active[i, j, d]) == 1

    i_before_j = gp.Equation(m, "i_before_j", domain=[i, j])
    i_before_j[pair[i, j]] = x[i] + length[i] - x[j] <= (x.up[i] + length[i]) * (1 - active[i, j, "i_before_j"])
    j_before_i = gp.Equation(m, "j_before_i", domain=[i, j])
    j_before_i[pair[i, j]] = x[j] + length[j] - x[i] <= (x.up[j] + length[j]) * (1 - active[i, j, "j_before_i"])
    i_below_j = gp.Equation(m, "i_below_j", domain=[i, j])
    i_below_j[pair[i, j]] = y[i] + width[i] - y[j] <= (y.up[i] + width[i]) * (1 - active[i, j, "i_below_j"])
    j_below_i = gp.Equation(m, "j_below_i", domain=[i, j])
    j_below_i[pair[i, j]] = y[j] + width[j] - y[i] <= (y.up[j] + width[j]) * (1 - active[i, j, "j_below_i"])

    model = gp.Model(m, "strip_packing", equations=m.getEquations(), problem="MIP", sense="min", objective=max_length)
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value, "x": x.toDict(), "y": y.toDict()}


if __name__ == "__main__":
    print(solve())
