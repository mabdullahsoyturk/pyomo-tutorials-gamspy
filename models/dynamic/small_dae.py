"""dz/dt = z^2 - 2z + 1, z(0) = -3, discretised by pyomo.dae upstream (exercises-1/small_dae_soln.py).

The Radau collocation of `dae.collocation` (2 elements, 3 points) is written out
here. The derivative at t = 0 is left out because nothing depends on it. The
square system is solved as CNS instead of an NLP with a dummy objective. Slide
190 has the same model with one element.
"""

import gamspy as gp
from _collocation import radau

N_ELEMENTS = 2
N_POINTS = 3


def solve():
    m = gp.Container()
    e = gp.Set(m, "e", records=[f"e{n}" for n in range(1, N_ELEMENTS + 1)], description="finite elements")
    c = gp.Set(m, "c", records=range(N_POINTS + 1), description="collocation points, 0 is the start of the element")
    k = gp.Alias(m, "k", c)
    adot = gp.Parameter(m, "adot", domain=[k, c], records=radau(N_POINTS)[1])
    h = 1 / N_ELEMENTS

    z = gp.Variable(m, "z", domain=[e, c])
    dzdt = gp.Variable(m, "dzdt", domain=[e, c])

    zdot = gp.Equation(m, "zdot", domain=[e, c])
    zdot[e, c].where[~c.first] = dzdt[e, c] == gp.math.sqr(z[e, c]) - 2 * z[e, c] + 1

    dzdt_disc = gp.Equation(m, "dzdt_disc", domain=[e, c])
    dzdt_disc[e, c].where[~c.first] = h * dzdt[e, c] == gp.Sum(k, adot[k, c] * z[e, k])

    start = gp.Equation(m, "start", domain=[e, c], description="initial condition and continuity")
    start[e, c].where[c.first] = z[e, c] == gp.Number(-3).where[e.first] + gp.Sum(k.where[k.last], z[e.lag(1), k])

    model = gp.Model(m, "small_dae", equations=[zdot, dzdt_disc, start], problem="CNS")
    model.solve(solver="CONOPT")
    assert model.status in (gp.ModelStatus.Solved, gp.ModelStatus.SolvedUnique)
    return {"z": list(z.toDict().values())}


if __name__ == "__main__":
    print(solve())
