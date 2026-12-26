"""Simulate A -> B -> C with rate constants 5 and 1 (exercises-1/sim_soln.py).

    dA/dt = -k1 A,  dB/dt = k1 A - k2 B,  A(0) = 1,  B(0) = 0

Upstream integrates the equations with scipy (`pyomo.dae.Simulator`, vode) and
solves no optimization model. Here the same equations are solved as one square
linear system by Radau collocation, on the 99 intervals between the 100 output
points of the simulator with 3 collocation points each.
"""

import gamspy as gp
from _collocation import radau

N_ELEMENTS = 99
N_POINTS = 3
K1, K2 = 5, 1


def solve():
    m = gp.Container()
    e = gp.Set(m, "e", records=[f"e{n}" for n in range(1, N_ELEMENTS + 1)], description="finite elements")
    c = gp.Set(m, "c", records=range(N_POINTS + 1), description="collocation points, 0 is the start of the element")
    k = gp.Alias(m, "k", c)
    adot = gp.Parameter(m, "adot", domain=[k, c], records=radau(N_POINTS)[1])
    h = 1 / N_ELEMENTS

    a = gp.Variable(m, "a", domain=[e, c])
    b = gp.Variable(m, "b", domain=[e, c])

    da_con = gp.Equation(m, "da_con", domain=[e, c])
    da_con[e, c].where[~c.first] = gp.Sum(k, adot[k, c] * a[e, k]) == h * (-K1 * a[e, c])
    db_con = gp.Equation(m, "db_con", domain=[e, c])
    db_con[e, c].where[~c.first] = gp.Sum(k, adot[k, c] * b[e, k]) == h * (K1 * a[e, c] - K2 * b[e, c])

    a_start = gp.Equation(m, "a_start", domain=[e, c], description="initial condition and continuity")
    a_start[e, c].where[c.first] = a[e, c] == gp.Number(1).where[e.first] + gp.Sum(k.where[k.last], a[e.lag(1), k])
    b_start = gp.Equation(m, "b_start", domain=[e, c], description="initial condition and continuity")
    b_start[e, c].where[c.first] = b[e, c] == gp.Sum(k.where[k.last], b[e.lag(1), k])

    model = gp.Model(m, "sim", equations=[da_con, db_con, a_start, b_start], problem="CNS")
    model.solve(solver="CONOPT")
    assert model.status in (gp.ModelStatus.Solved, gp.ModelStatus.SolvedUnique)
    a_values, b_values = a.toDict(), b.toDict()
    points = [("e1", "0")] + [(el, str(N_POINTS)) for el in e.toList()]
    return {"a": [a_values[p] for p in points], "b": [b_values[p] for p in points]}


if __name__ == "__main__":
    print(solve())
