"""Strip packing as a disjunctive program, convex hull reformulation (Python/stripPacking.py).

The same problem as gdp/strip_packing.py. Upstream applies `gdp.chull` (now
`gdp.hull`): every coordinate is split into one copy per term of the disjunction,
each copy is bounded by the binary of its term and has to satisfy the constraint
of that term.
"""

import gamspy as gp

RECTANGLES = {"0": (6, 6), "1": (3, 8), "2": (4, 5), "3": (2, 3)}  # width, length
STRIP_WIDTH = 10


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=list(RECTANGLES), description="rectangles")
    j = gp.Alias(m, "j", i)
    r = gp.Alias(m, "r", i)
    pair = gp.Set(m, "pair", domain=[i, j])
    pair[i, j] = i.ord < j.ord
    a = gp.Set(m, "a", records=["along", "across"], description="axes")
    o = gp.Set(m, "o", records=["i_first", "j_first"], description="order on the axis")
    size = gp.Parameter(
        m,
        "size",
        domain=[a, i],
        records=[("across", k, v[0]) for k, v in RECTANGLES.items()]
        + [("along", k, v[1]) for k, v in RECTANGLES.items()],
    )
    length_ub = sum(v[1] for v in RECTANGLES.values())

    x = gp.Variable(m, "x", type="positive", domain=[a, i], description="corner of the rectangle")
    x.up["along", i] = length_ub
    x.up["across", i] = STRIP_WIDTH - size["across", i]
    max_length = gp.Variable(m, "max_length", type="positive")
    active = gp.Variable(m, "active", type="binary", domain=[i, j, a, o], description="term (a, o) holds for the pair")
    part = gp.Variable(
        m, "part", type="positive", domain=[i, j, a, o, a, i], description="copy of x[a, r] for a term of the pair"
    )
    b = gp.Alias(m, "b", a)
    member = gp.Set(m, "member", domain=[i, j, i], description="r is one of the two rectangles")
    member[i, j, r] = pair[i, j] & (gp.math.same_as(r, i) | gp.math.same_as(r, j))

    ends_after = gp.Equation(m, "ends_after", domain=i)
    ends_after[i] = max_length >= x["along", i] + size["along", i]

    one_term = gp.Equation(m, "one_term", domain=[i, j])
    one_term[pair[i, j]] = gp.Sum([a, o], active[i, j, a, o]) == 1

    split = gp.Equation(m, "split", domain=[i, j, b, i], description="x is the sum of its copies")
    split[i, j, b, r].where[member[i, j, r]] = x[b, r] == gp.Sum([a, o], part[i, j, a, o, b, r])

    bound = gp.Equation(m, "bound", domain=[i, j, a, o, b, i], description="copies vanish unless the term is active")
    bound[i, j, a, o, b, r].where[member[i, j, r]] = part[i, j, a, o, b, r] <= x.up[b, r] * active[i, j, a, o]

    i_first = gp.Equation(m, "i_first", domain=[i, j, a])
    i_first[pair[i, j], a] = (
        part[i, j, a, "i_first", a, i] + size[a, i] * active[i, j, a, "i_first"] <= part[i, j, a, "i_first", a, j]
    )
    j_first = gp.Equation(m, "j_first", domain=[i, j, a])
    j_first[pair[i, j], a] = (
        part[i, j, a, "j_first", a, j] + size[a, j] * active[i, j, a, "j_first"] <= part[i, j, a, "j_first", a, i]
    )

    model = gp.Model(m, "strip_packing", equations=m.getEquations(), problem="MIP", sense="min", objective=max_length)
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value, "x": x.toDict()}


if __name__ == "__main__":
    print(solve())
