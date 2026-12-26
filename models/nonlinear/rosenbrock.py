"""Rosenbrock function from x = y = 1.5 (exercises-1/rosenbrock.py).

Slide 112 solves the same problem from an unspecified starting point to show how
Ipopt options are set.
"""

import gamspy as gp


def solve():
    m = gp.Container()
    x = gp.Variable(m, "x")
    y = gp.Variable(m, "y")
    x.l, y.l = 1.5, 1.5

    rosenbrock = gp.math.sqr(1 - x) + 100 * gp.math.sqr(y - gp.math.sqr(x))
    model = gp.Model(m, "rosenbrock", equations=[], problem="NLP", sense="min", objective=rosenbrock)
    model.solve(solver="IPOPT")
    assert model.status in (gp.ModelStatus.OptimalLocal, gp.ModelStatus.OptimalGlobal)
    return {"objective": model.objective_value, "x": float(x.toValue()), "y": float(y.toValue())}


if __name__ == "__main__":
    print(solve())
