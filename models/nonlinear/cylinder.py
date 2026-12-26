"""Cylinder of given volume with the smallest surface (Pyomo-Workshop-December-2023.pdf, slide 79).

The slide gives no starting point; radius and height start at 1 here.
"""

import math

import gamspy as gp

VOLUME = 355


def solve():
    m = gp.Container()
    r = gp.Variable(m, "r", description="radius")
    h = gp.Variable(m, "h", description="height")
    r.l, h.l = 1, 1

    vol_con = gp.Equation(m, "vol_con")
    vol_con[...] = math.pi * h * gp.math.sqr(r) == VOLUME

    model = gp.Model(
        m, "cylinder", equations=[vol_con], problem="NLP", sense="min", objective=2 * math.pi * r * (r + h)
    )
    model.solve(solver="CONOPT")
    assert model.status in (gp.ModelStatus.OptimalLocal, gp.ModelStatus.OptimalGlobal)
    return {"objective": model.objective_value, "r": float(r.toValue()), "h": float(h.toValue())}


if __name__ == "__main__":
    print(solve())
