"""Backward finite differences for dz/dt = z^2 - 2z + 1, z(0) = -3 (exercises-1/small_findiff_soln.py).

A square system without degrees of freedom, solved as CNS instead of an NLP with
a dummy objective. Slide 175 has the same model with 11 points.
"""

import gamspy as gp

N_POINTS = 5


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=range(N_POINTS), description="grid points")
    h = 1 / (N_POINTS - 1)

    z = gp.Variable(m, "z", domain=i)
    dzdt = gp.Variable(m, "dzdt", domain=i)

    zdot = gp.Equation(m, "zdot", domain=i)
    zdot[i] = dzdt[i] == gp.math.sqr(z[i]) - 2 * z[i] + 1

    back_diff = gp.Equation(m, "back_diff", domain=i)
    back_diff[i].where[~i.first] = dzdt[i] == (z[i] - z[i.lag(1)]) / h

    init_con = gp.Equation(m, "init_con", domain=i)
    init_con[i].where[i.first] = z[i] == -3

    model = gp.Model(m, "small_findiff", equations=[zdot, back_diff, init_con], problem="CNS")
    model.solve(solver="CONOPT")
    assert model.status in (gp.ModelStatus.Solved, gp.ModelStatus.SolvedUnique)
    return {"z": list(z.toDict().values())}


if __name__ == "__main__":
    print(solve())
