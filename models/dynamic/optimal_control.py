"""Optimal control with a path constraint, Jacobson and Lele (Pyomo-Workshop-December-2023.pdf, slides 191-202).

    min x3(1)
    dx1/dt = x2,  dx2/dt = -x2 + u,  dx3/dt = x1^2 + x2^2 + 0.005 u^2
    x2 <= 8 (t - 0.5)^2 - 0.5,  x(0) = (0, -1, 0)

Radau collocation with 7 elements and 6 points. The control is first free at
every collocation point (slide 199) and then constant on each element (slide
201). The derivatives and the control at t = 0 are left out because nothing
depends on them. pyomo.dae rounds all grid points to 6 decimals, which moves the
control in the 6th digit; the grid is rounded in the same way here.
"""

import gamspy as gp
from _collocation import grid, radau

N_ELEMENTS = 7
N_POINTS = 6


def solve():
    breaks = [round(n / N_ELEMENTS, 6) for n in range(N_ELEMENTS + 1)]
    m = gp.Container()
    e = gp.Set(m, "e", records=[f"e{n}" for n in range(1, N_ELEMENTS + 1)], description="finite elements")
    c = gp.Set(m, "c", records=range(N_POINTS + 1), description="collocation points, 0 is the start of the element")
    k = gp.Alias(m, "k", c)
    t = gp.Parameter(m, "t", domain=[e, c], records=grid(breaks, N_POINTS)[1].round(6))
    adot = gp.Parameter(m, "adot", domain=[k, c], records=radau(N_POINTS)[1])
    s = gp.Set(m, "s", records=["x1", "x2", "x3"], description="states")
    x0 = gp.Parameter(m, "x0", domain=s, records=[("x2", -1)])
    h = gp.Parameter(m, "h", domain=e, records=grid(breaks, N_POINTS)[0])

    x = gp.Variable(m, "x", domain=[s, e, c])
    dxdt = gp.Variable(m, "dxdt", domain=[s, e, c])
    u = gp.Variable(m, "u", domain=[e, c])

    x1dot = gp.Equation(m, "x1dot", domain=[e, c])
    x1dot[e, c].where[~c.first] = dxdt["x1", e, c] == x["x2", e, c]
    x2dot = gp.Equation(m, "x2dot", domain=[e, c])
    x2dot[e, c].where[~c.first] = dxdt["x2", e, c] == -x["x2", e, c] + u[e, c]
    x3dot = gp.Equation(m, "x3dot", domain=[e, c])
    x3dot[e, c].where[~c.first] = dxdt["x3", e, c] == (
        gp.math.sqr(x["x1", e, c]) + gp.math.sqr(x["x2", e, c]) + 0.005 * gp.math.sqr(u[e, c])
    )

    con = gp.Equation(m, "con", domain=[e, c], description="path constraint")
    con[e, c] = x["x2", e, c] - 8 * gp.math.sqr(t[e, c] - 0.5) + 0.5 <= 0

    disc = gp.Equation(m, "disc", domain=[s, e, c], description="collocation")
    disc[s, e, c].where[~c.first] = h[e] * dxdt[s, e, c] == gp.Sum(k, adot[k, c] * x[s, e, k])
    start = gp.Equation(m, "start", domain=[s, e, c], description="initial condition and continuity")
    start[s, e, c].where[c.first] = x[s, e, c] == x0[s].where[e.first] + gp.Sum(k.where[k.last], x[s, e.lag(1), k])

    u_constant = gp.Equation(m, "u_constant", domain=[e, c], description="one control value per element")
    u_constant[e, c].where[(~c.first) & (~c.last)] = u[e, c] == gp.Sum(k.where[k.last], u[e, k])

    dynamics = [x1dot, x2dot, x3dot, con, disc, start]
    objective = gp.Sum(gp.Domain(e, c).where[e.last & c.last], x["x3", e, c])

    collocated = gp.Model(m, "collocated", equations=dynamics, problem="NLP", sense="min", objective=objective)
    collocated.solve(solver="IPOPT")
    assert collocated.status in (gp.ModelStatus.OptimalLocal, gp.ModelStatus.OptimalGlobal)

    piecewise = gp.Model(
        m, "piecewise", equations=[*dynamics, u_constant], problem="NLP", sense="min", objective=objective
    )
    piecewise.solve(solver="IPOPT")
    assert piecewise.status in (gp.ModelStatus.OptimalLocal, gp.ModelStatus.OptimalGlobal)
    controls = u.toDict()
    return {
        "objective": collocated.objective_value,
        "objective_piecewise": piecewise.objective_value,
        "u_piecewise": [controls[el, str(N_POINTS)] for el in e.toList()],
    }


if __name__ == "__main__":
    print(solve())
