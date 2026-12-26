"""Lot sizing with backlogging (exercises-3/lot_sizing_soln.py)."""

import gamspy as gp

INITIAL_INVENTORY = 5.0
SETUP_COST = 4.6
HOLDING_COST = 0.7
SHORTAGE_COST = 1.2
MAX_PRODUCTION = 5.0
DEMAND = {"1": 5.0, "2": 7.0, "3": 6.2, "4": 3.1, "5": 1.7}


def solve():
    m = gp.Container()
    t = gp.Set(m, "t", records=list(DEMAND), description="periods")
    d = gp.Parameter(m, "d", domain=t, records=list(DEMAND.items()))

    y = gp.Variable(m, "y", type="binary", domain=t, description="production takes place")
    x = gp.Variable(m, "x", type="positive", domain=t, description="amount produced")
    i = gp.Variable(m, "i", domain=t, description="net inventory")
    i_pos = gp.Variable(m, "i_pos", type="positive", domain=t, description="stock")
    i_neg = gp.Variable(m, "i_neg", type="positive", domain=t, description="backlog")

    inventory = gp.Equation(m, "inventory", domain=t)
    inventory[t] = i[t] == i[t.lag(1)] + gp.Number(INITIAL_INVENTORY).where[t.first] + x[t] - d[t]

    pos_neg = gp.Equation(m, "pos_neg", domain=t)
    pos_neg[t] = i[t] == i_pos[t] - i_neg[t]

    prod_indicator = gp.Equation(m, "prod_indicator", domain=t)
    prod_indicator[t] = x[t] <= MAX_PRODUCTION * y[t]

    model = gp.Model(
        m,
        "lot_sizing",
        equations=[inventory, pos_neg, prod_indicator],
        problem="MIP",
        sense="min",
        objective=gp.Sum(t, SETUP_COST * y[t] + HOLDING_COST * i_pos[t] + SHORTAGE_COST * i_neg[t]),
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value, "production": x.toDict()}


if __name__ == "__main__":
    print(solve())
