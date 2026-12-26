"""One-dimensional heat equation by backward differences (Pyomo-Workshop-December-2023.pdf, slides 211-214).

    pi^2 du/dt = d2u/dx2,  u(x, 0) = sin(pi x),  u(0, t) = 0,  pi exp(-t) + du/dx(1, t) = 0

25 intervals in x and 20 in t. pyomo.dae also takes the second derivative
backwards. That difference does not exist at the first point after x = 0, where
the second derivative stays free; the PDE therefore has no effect there. The
model keeps this. It is a square linear system, solved as CNS.
"""

import gamspy as gp

NX, NT = 25, 20
PI = 3.1416  # as on the slide


def solve():
    m = gp.Container()
    x = gp.Set(m, "x", records=range(NX + 1), description="grid points in space")
    t = gp.Set(m, "t", records=range(NT + 1), description="grid points in time")
    hx, ht = 1 / NX, 2 / NT

    u = gp.Variable(m, "u", domain=[x, t])
    dudx = gp.Variable(m, "dudx", domain=[x, t])
    dudx2 = gp.Variable(m, "dudx2", domain=[x, t])
    dudt = gp.Variable(m, "dudt", domain=[x, t])

    pde = gp.Equation(m, "pde", domain=[x, t])
    pde[x, t].where[(~x.first) & (~t.first)] = PI**2 * dudt[x, t] == dudx2[x, t]
    initcon = gp.Equation(m, "initcon", domain=[x, t])
    initcon[x, t].where[t.first & (~x.first) & (~x.last)] = u[x, t] == gp.math.sin(PI * x.val * hx)
    lowerbound = gp.Equation(m, "lowerbound", domain=[x, t])
    lowerbound[x, t].where[x.first] = u[x, t] == 0
    upperbound = gp.Equation(m, "upperbound", domain=[x, t])
    upperbound[x, t].where[x.last] = PI * gp.math.exp(-t.val * ht) + dudx[x, t] == 0

    dudx_disc = gp.Equation(m, "dudx_disc", domain=[x, t])
    dudx_disc[x, t].where[~x.first] = dudx[x, t] == (u[x, t] - u[x.lag(1), t]) / hx
    dudx2_disc = gp.Equation(m, "dudx2_disc", domain=[x, t])
    dudx2_disc[x, t].where[(x.ord >= 3) & (~t.first)] = (
        dudx2[x, t] == (u[x, t] - 2 * u[x.lag(1), t] + u[x.lag(2), t]) / hx**2
    )
    dudt_disc = gp.Equation(m, "dudt_disc", domain=[x, t])
    dudt_disc[x, t].where[(~x.first) & (~t.first)] = dudt[x, t] == (u[x, t] - u[x, t.lag(1)]) / ht

    model = gp.Model(m, "pde_model", equations=m.getEquations(), problem="CNS")
    model.solve(solver="CONOPT")
    assert model.status in (gp.ModelStatus.Solved, gp.ModelStatus.SolvedUnique)
    values = u.toDict()
    return {
        "u_right": [values[str(NX), n] for n in t.toList()],
        "u_middle": [values["10", n] for n in t.toList()],
    }


if __name__ == "__main__":
    print(solve())
