"""Rosenbrock function on the unit disc (Pyomo-Workshop-December-2023.pdf, slide 19)."""

import gamspy as gp


def solve():
    m = gp.Container()
    x = gp.Variable(m, "x")
    y = gp.Variable(m, "y")
    x.lo, x.up, x.l = -2, 2, -1.5
    y.lo, y.up, y.l = -2, 2, 1.5

    const = gp.Equation(m, "const")
    const[...] = gp.math.sqr(x) + gp.math.sqr(y) <= 1

    model = gp.Model(
        m,
        "constrained_rosenbrock",
        equations=[const],
        problem="NLP",
        sense="min",
        objective=gp.math.sqr(x - 1) + 100 * gp.math.sqr(y - gp.math.sqr(x)),
    )
    model.solve(solver="IPOPT")
    assert model.status in (gp.ModelStatus.OptimalLocal, gp.ModelStatus.OptimalGlobal)
    return {"objective": model.objective_value, "x": float(x.toValue()), "y": float(y.toValue())}


if __name__ == "__main__":
    print(solve())
