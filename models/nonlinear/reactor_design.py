"""Reactor volume that maximizes the yield of B in the Van de Vusse reaction (exercises-1/reactor_design_soln.py)."""

import gamspy as gp

K1 = 5 / 6  # 1/min
K2 = 5 / 3  # 1/min
K3 = 1 / 6000  # m^3/(gmol min)
CAF = 10000  # gmol/m^3


def solve():
    m = gp.Container()
    sv = gp.Variable(m, "sv", type="positive", description="space velocity F/V")
    ca = gp.Variable(m, "ca", type="positive", description="concentration of A")
    cb = gp.Variable(m, "cb", type="positive", description="concentration of B")
    cc = gp.Variable(m, "cc", type="positive", description="concentration of C")
    cd = gp.Variable(m, "cd", type="positive", description="concentration of D")
    sv.l, ca.l, cb.l, cc.l, cd.l = 1, 5000, 2000, 2000, 1000

    ca_bal = gp.Equation(m, "ca_bal", description="mole balance of A")
    ca_bal[...] = 0 == sv * CAF - sv * ca - K1 * ca - 2 * K3 * gp.math.sqr(ca)
    cb_bal = gp.Equation(m, "cb_bal", description="mole balance of B")
    cb_bal[...] = 0 == -sv * cb + K1 * ca - K2 * cb
    cc_bal = gp.Equation(m, "cc_bal", description="mole balance of C")
    cc_bal[...] = 0 == -sv * cc + K2 * cb
    cd_bal = gp.Equation(m, "cd_bal", description="mole balance of D")
    cd_bal[...] = 0 == -sv * cd + K3 * gp.math.sqr(ca)

    model = gp.Model(
        m, "reactor_design", equations=[ca_bal, cb_bal, cc_bal, cd_bal], problem="NLP", sense="max", objective=cb
    )
    model.solve(solver="CONOPT")
    assert model.status in (gp.ModelStatus.OptimalLocal, gp.ModelStatus.OptimalGlobal)
    return {"objective": model.objective_value} | {v.name: float(v.toValue()) for v in (sv, ca, cb, cc, cd)}


if __name__ == "__main__":
    print(solve())
