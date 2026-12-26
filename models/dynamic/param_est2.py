"""Estimate the rate constants of A -> B -> C from concentrations (exercises-1/param_est2_soln.py).

    dA/dt = -k1 A,  dB/dt = k1 A - k2 B,  A(0) = 1,  B(0) = 0

Discretised as upstream with 10 elements and 3 Radau points. The derivatives at
t = 0 are left out because nothing depends on them.
"""

import gamspy as gp
from _collocation import radau

N_POINTS = 3
A_CONC = [0.606, 0.368, 0.223, 0.135, 0.082, 0.05, 0.03, 0.018, 0.011, 0.007]  # at 0.1, 0.2, ..., 1.0
B_CONC = [0.373, 0.564, 0.647, 0.669, 0.656, 0.624, 0.583, 0.539, 0.494, 0.451]


def solve():
    m = gp.Container()
    e = gp.Set(
        m,
        "e",
        records=[f"e{n}" for n in range(1, len(A_CONC) + 1)],
        description="finite elements, measurement at the end",
    )
    c = gp.Set(m, "c", records=range(N_POINTS + 1), description="collocation points, 0 is the start of the element")
    k = gp.Alias(m, "k", c)
    ameas = gp.Parameter(m, "ameas", domain=e, records=[(f"e{n}", v) for n, v in enumerate(A_CONC, 1)])
    bmeas = gp.Parameter(m, "bmeas", domain=e, records=[(f"e{n}", v) for n, v in enumerate(B_CONC, 1)])
    adot = gp.Parameter(m, "adot", domain=[k, c], records=radau(N_POINTS)[1])
    h = 1 / len(A_CONC)

    a = gp.Variable(m, "a", domain=[e, c])
    b = gp.Variable(m, "b", domain=[e, c])
    for conc in (a, b):
        conc.lo[e, c] = 0
        conc.up[e, c] = 1
    dadt = gp.Variable(m, "dadt", domain=[e, c])
    dbdt = gp.Variable(m, "dbdt", domain=[e, c])
    k1 = gp.Variable(m, "k1")
    k2 = gp.Variable(m, "k2")

    a_diffeq = gp.Equation(m, "a_diffeq", domain=[e, c])
    a_diffeq[e, c].where[~c.first] = dadt[e, c] == -k1 * a[e, c]
    b_diffeq = gp.Equation(m, "b_diffeq", domain=[e, c])
    b_diffeq[e, c].where[~c.first] = dbdt[e, c] == k1 * a[e, c] - k2 * b[e, c]

    a_disc = gp.Equation(m, "a_disc", domain=[e, c], description="collocation")
    a_disc[e, c].where[~c.first] = h * dadt[e, c] == gp.Sum(k, adot[k, c] * a[e, k])
    b_disc = gp.Equation(m, "b_disc", domain=[e, c], description="collocation")
    b_disc[e, c].where[~c.first] = h * dbdt[e, c] == gp.Sum(k, adot[k, c] * b[e, k])

    a_start = gp.Equation(m, "a_start", domain=[e, c], description="initial condition and continuity")
    a_start[e, c].where[c.first] = a[e, c] == gp.Number(1).where[e.first] + gp.Sum(k.where[k.last], a[e.lag(1), k])
    b_start = gp.Equation(m, "b_start", domain=[e, c], description="initial condition and continuity")
    b_start[e, c].where[c.first] = b[e, c] == gp.Sum(k.where[k.last], b[e.lag(1), k])

    error = gp.math.sqr(a[e, c] - ameas[e]) + gp.math.sqr(b[e, c] - bmeas[e])
    model = gp.Model(
        m,
        "param_est2",
        equations=m.getEquations(),
        problem="NLP",
        sense="min",
        objective=gp.Sum(gp.Domain(e, c).where[c.last], error),
    )
    model.solve(solver="IPOPT")
    assert model.status in (gp.ModelStatus.OptimalLocal, gp.ModelStatus.OptimalGlobal)
    return {"objective": model.objective_value, "k1": float(k1.toValue()), "k2": float(k2.toValue())}


if __name__ == "__main__":
    print(solve())
