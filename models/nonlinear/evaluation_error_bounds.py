"""Small NLP with sqrt(x - 1) and x at least 1 (exercises-1/evaluation_error_bounds_soln.py).

The bound is not enough for Ipopt, which relaxes bounds slightly and still
evaluates sqrt at a negative number; upstream stops there. The optimum lies on
that bound (x = 1, y = 0). KNITRO respects the bound and finds it, so the model
is solved with both.
"""

import gamspy as gp


def solve():
    m = gp.Container()
    x = gp.Variable(m, "x")
    y = gp.Variable(m, "y")
    x.lo = 1

    con = gp.Equation(m, "con")
    con[...] = y == gp.math.sqrt(x - 1)

    model = gp.Model(
        m,
        "evaluation_error",
        equations=[con],
        problem="NLP",
        sense="min",
        objective=gp.math.sqr(x - 1.01) + gp.math.sqr(y),
    )
    x.l, y.l = 5, 5
    model.solve(solver="IPOPT")
    evaluation_error = model.solve_status == gp.SolveStatus.EvaluationInterrupt

    x.l, y.l = 5, 5
    model.solve(solver="KNITRO")
    assert model.status in (gp.ModelStatus.OptimalLocal, gp.ModelStatus.OptimalGlobal)
    return {"evaluation_error": evaluation_error, "objective": model.objective_value, "x": float(x.toValue())}


if __name__ == "__main__":
    print(solve())
