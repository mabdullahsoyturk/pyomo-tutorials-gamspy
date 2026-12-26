"""Rosenbrock function from several starting points (exercises-1/rosenbrock_init_soln.py)."""

import gamspy as gp


def solve():
    m = gp.Container()
    x = gp.Variable(m, "x")
    y = gp.Variable(m, "y")

    rosenbrock = gp.math.sqr(1 - x) + 100 * gp.math.sqr(y - gp.math.sqr(x))
    model = gp.Model(m, "rosenbrock", equations=[], problem="NLP", sense="min", objective=rosenbrock)

    solutions = {}
    for x_init in range(2, 6):
        x.l, y.l = x_init, 5
        model.solve(solver="IPOPT")
        assert model.status in (gp.ModelStatus.OptimalLocal, gp.ModelStatus.OptimalGlobal)
        solutions[str(x_init)] = {"objective": model.objective_value, "x": float(x.toValue()), "y": float(y.toValue())}
    return {"solutions": solutions}


if __name__ == "__main__":
    print(solve())
