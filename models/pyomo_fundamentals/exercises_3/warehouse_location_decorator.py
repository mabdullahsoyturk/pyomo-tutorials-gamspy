"""Warehouse location in decorator notation (exercises-3/warehouse_location_decorator_soln.py).

The upstream exercise only changes how rules are attached to the model. The closest
GAMSPy counterpart is passing the definition when the equation is created.
"""

import gamspy as gp

CUSTOMERS = ["NYC", "LA", "Chicago", "Houston"]
DISTANCE = {
    "Harlingen": [1956, 1606, 1410, 330],
    "Memphis": [1096, 1792, 531, 567],
    "Ashland": [485, 2322, 324, 1236],
}
MAX_WAREHOUSES = 2


def solve():
    m = gp.Container()
    w = gp.Set(m, "w", records=list(DISTANCE), description="candidate warehouses")
    c = gp.Set(m, "c", records=CUSTOMERS, description="customers")
    d = gp.Parameter(
        m, "d", domain=[w, c], records=[(k, j, v) for k, row in DISTANCE.items() for j, v in zip(CUSTOMERS, row)]
    )

    x = gp.Variable(m, "x", type="positive", domain=[w, c], description="share of customer c served by w")
    x.up[w, c] = 1
    y = gp.Variable(m, "y", type="binary", domain=w)

    gp.Equation(m, "one_per_cust", domain=c, definition=gp.Sum(w, x[w, c]) == 1)
    gp.Equation(m, "warehouse_active", domain=[w, c], definition=x[w, c] <= y[w])
    gp.Equation(m, "num_warehouses", definition=gp.Sum(w, y[w]) <= MAX_WAREHOUSES)

    model = gp.Model(
        m,
        "warehouse_location",
        equations=m.getEquations(),
        problem="MIP",
        sense="min",
        objective=gp.Sum([w, c], d[w, c] * x[w, c]),
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value, "open": [k for k, v in y.toDict().items() if v > 0.5]}


if __name__ == "__main__":
    print(solve())
