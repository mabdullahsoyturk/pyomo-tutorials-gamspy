"""Small NLP with sqrt(x - 1), x at least 1.001 (exercises-1/evaluation_error_bounds2_soln.py)."""

import gamspy as gp


def solve():
    m = gp.Container()
    x = gp.Variable(m, "x")
    y = gp.Variable(m, "y")
    x.lo = 1.001
    x.l = 5
    y.l = 5

    con = gp.Equation(m, "con")
    con[...] = y == gp.math.sqrt(x - 1)

    model = gp.Model(
        m,
        "evaluation_error_bounds2",
        equations=[con],
        problem="NLP",
        sense="min",
        objective=gp.math.sqr(x - 1.01) + gp.math.sqr(y),
    )
    model.solve(solver="IPOPT")
    assert model.status in (gp.ModelStatus.OptimalLocal, gp.ModelStatus.OptimalGlobal)
    return {"objective": model.objective_value, "x": float(x.toValue()), "y": float(y.toValue())}


if __name__ == "__main__":
    print(solve())
