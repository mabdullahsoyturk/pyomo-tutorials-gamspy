"""Collocation written out by hand for dz/dt = z^2 - 2z + 1, z(0) = -3 (exercises-1/small_colloc_soln.py).

Two finite elements with three Radau points. The collocation matrix is computed
from the rounded points as in exercises-1/colloc_matrix.py; upstream has its
output pasted in. Time is a variable that satisfies dt/dt = 1. The square system
is solved as CNS instead of an NLP with a dummy objective.
"""

import gamspy as gp
import numpy as np

N_ELEMENTS = 2
POINTS = [0, 0.155051, 0.644949, 1]


def collocation_matrix():
    """adot[k, j] is the derivative of the k-th Lagrange polynomial at point j."""
    adot = np.empty((len(POINTS), len(POINTS)))
    for k, point in enumerate(POINTS):
        others = np.array(POINTS[:k] + POINTS[k + 1 :])
        lagrange = np.polynomial.Polynomial.fromroots(others) / np.prod(point - others)
        adot[k] = lagrange.deriv()(np.array(POINTS))
    return adot


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=range(N_ELEMENTS), description="finite elements")
    j = gp.Set(m, "j", records=range(len(POINTS)), description="collocation points")
    k = gp.Alias(m, "k", j)
    adot = gp.Parameter(m, "adot", domain=[k, j], records=collocation_matrix())
    h = 1 / N_ELEMENTS

    z = gp.Variable(m, "z", domain=[i, j])
    dzdt = gp.Variable(m, "dzdt", domain=[i, j])
    time = gp.Variable(m, "time", domain=[i, j])

    zdot = gp.Equation(m, "zdot", domain=[i, j])
    zdot[i, j] = dzdt[i, j] == gp.math.sqr(z[i, j]) - 2 * z[i, j] + 1

    colloc_eq = gp.Equation(m, "colloc_eq", domain=[i, j])
    colloc_eq[i, j].where[~j.first] = h * dzdt[i, j] == gp.Sum(k, z[i, k] * adot[k, j])

    colloc_eq_t = gp.Equation(m, "colloc_eq_t", domain=[i, j])
    colloc_eq_t[i, j].where[~j.first] = h == gp.Sum(k, time[i, k] * adot[k, j])

    start_z = gp.Equation(m, "start_z", domain=[i, j], description="initial condition and continuity")
    start_z[i, j].where[j.first] = z[i, j] == gp.Number(-3).where[i.first] + gp.Sum(k.where[k.last], z[i.lag(1), k])

    start_t = gp.Equation(m, "start_t", domain=[i, j], description="initial condition and continuity")
    start_t[i, j].where[j.first] = time[i, j] == gp.Sum(k.where[k.last], time[i.lag(1), k])

    model = gp.Model(m, "small_colloc", equations=[zdot, colloc_eq, colloc_eq_t, start_z, start_t], problem="CNS")
    model.solve(solver="CONOPT")
    assert model.status in (gp.ModelStatus.Solved, gp.ModelStatus.SolvedUnique)
    return {"time": list(time.toDict().values()), "z": list(z.toDict().values())}


if __name__ == "__main__":
    print(solve())
