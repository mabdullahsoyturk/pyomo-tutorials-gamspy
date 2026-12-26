"""Small NLP whose solution path leaves the domain of sqrt(x - 1) (exercises-1/evaluation_error_soln.py).

The exercise is meant to fail: x has no lower bound, Ipopt steps below 1 and
upstream stops at the first evaluation error (`halt_on_ampl_error`). GAMS stops
at the first domain violation by default, so the same model ends with the solve
status EvaluationInterrupt. evaluation_error_bounds2 is the repaired model.
"""

import gamspy as gp


def solve():
    m = gp.Container()
    x = gp.Variable(m, "x")
    y = gp.Variable(m, "y")
    x.l = 5
    y.l = 5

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
    model.solve(solver="IPOPT")
    return {"evaluation_error": model.solve_status == gp.SolveStatus.EvaluationInterrupt}


if __name__ == "__main__":
    print(solve())
