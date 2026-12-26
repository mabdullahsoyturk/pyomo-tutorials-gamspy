"""Small NLP, quotient with y bounded below by zero (exercises-1/formulation_4_soln.py)."""

import gamspy as gp


def solve():
    m = gp.Container()
    x = gp.Variable(m, "x")
    y = gp.Variable(m, "y")
    y.lo = 0
    x.l = 5
    y.l = 5

    con = gp.Equation(m, "con")
    con[...] = (x - 1) / y == 1

    model = gp.Model(
        m,
        "formulation_4",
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
