"""Estimate the initial state of a second order system (exercises-1/param_est1_soln.py).

    dx1/dt = x2,  dx2/dt = 1 - 2 x2 - x1,  x1(0) = p1,  x2(0) = p2

pyomo.dae places 8 finite elements such that the measurement times are element
boundaries; the same boundaries and 5 Radau points per element are used here.
The derivative at t = 0 is left out because nothing depends on it.
"""

import gamspy as gp
from _collocation import grid, radau

BREAKS = [0, 0.5, 1, 1.5, 2, 3, 4, 5, 6]
N_POINTS = 5
MEASUREMENTS = {1: 0.264, 2: 0.594, 3: 0.801, 5: 0.959}


def solve():
    m = gp.Container()
    e = gp.Set(m, "e", records=[f"e{n}" for n in range(1, len(BREAKS))], description="finite elements")
    c = gp.Set(m, "c", records=range(N_POINTS + 1), description="collocation points, 0 is the start of the element")
    k = gp.Alias(m, "k", c)
    measured = gp.Set(
        m,
        "measured",
        domain=e,
        records=[f"e{BREAKS.index(t)}" for t in MEASUREMENTS],
        description="measured at the end",
    )
    meas = gp.Parameter(m, "meas", domain=e, records=[(f"e{BREAKS.index(t)}", v) for t, v in MEASUREMENTS.items()])
    h = gp.Parameter(m, "h", domain=e, records=grid(BREAKS, N_POINTS)[0])
    adot = gp.Parameter(m, "adot", domain=[k, c], records=radau(N_POINTS)[1])

    x1 = gp.Variable(m, "x1", domain=[e, c])
    x2 = gp.Variable(m, "x2", domain=[e, c])
    x1dot = gp.Variable(m, "x1dot", domain=[e, c])
    x2dot = gp.Variable(m, "x2dot", domain=[e, c])
    p1 = gp.Variable(m, "p1")
    p2 = gp.Variable(m, "p2")
    p1.lo, p1.up = -1.5, 1.5
    p2.lo, p2.up = -1.5, 1.5

    gp.Equation(m, "x1dotcon", domain=[e, c])[e, c].where[~c.first] = x1dot[e, c] == x2[e, c]
    gp.Equation(m, "x2dotcon", domain=[e, c])[e, c].where[~c.first] = x2dot[e, c] == 1 - 2 * x2[e, c] - x1[e, c]

    # collocation, continuity and initial conditions
    for name, x, xdot, p in [("x1", x1, x1dot, p1), ("x2", x2, x2dot, p2)]:
        disc = gp.Equation(m, f"{name}_disc", domain=[e, c])
        disc[e, c].where[~c.first] = h[e] * xdot[e, c] == gp.Sum(k, adot[k, c] * x[e, k])
        start = gp.Equation(m, f"{name}_start", domain=[e, c])
        start[e, c].where[c.first] = x[e, c] == p.where[e.first] + gp.Sum(k.where[k.last], x[e.lag(1), k])

    model = gp.Model(
        m,
        "param_est1",
        equations=m.getEquations(),
        problem="QCP",
        sense="min",
        objective=gp.Sum(gp.Domain(measured[e], c).where[c.last], gp.math.sqr(x1[e, c] - meas[e])),
    )
    model.solve()
    assert model.status in (gp.ModelStatus.OptimalLocal, gp.ModelStatus.OptimalGlobal)
    x1_values = x1.toDict()
    return {
        "objective": model.objective_value,
        "p1": float(p1.toValue()),
        "p2": float(p2.toValue()),
        "x1_breaks": [x1_values["e1", "0"]] + [x1_values[el, str(N_POINTS)] for el in e.toList()],
    }


if __name__ == "__main__":
    print(solve())
