"""p-median problem from the section on abstract models (Pyomo-Workshop-December-2023.pdf, slides 70-72)."""

import gamspy as gp

N_FACILITIES = 2
DISTANCE = [  # location (row) to customer (column)
    [1.7, 7.2, 9.0, 8.3],
    [2.9, 6.3, 9.8, 0.7],
    [4.5, 4.8, 4.2, 9.3],
]


def solve():
    m = gp.Container()
    n = gp.Set(m, "n", records=range(1, len(DISTANCE) + 1), description="locations")
    c = gp.Set(m, "c", records=range(1, len(DISTANCE[0]) + 1), description="customers")
    d = gp.Parameter(
        m,
        "d",
        domain=[n, c],
        records=[(a, b, v) for a, row in enumerate(DISTANCE, 1) for b, v in enumerate(row, 1)],
    )

    x = gp.Variable(m, "x", type="positive", domain=[n, c])
    x.up[n, c] = 1
    y = gp.Variable(m, "y", type="binary", domain=n)

    single_x = gp.Equation(m, "single_x", domain=c)
    single_x[c] = gp.Sum(n, x[n, c]) == 1

    bound_y = gp.Equation(m, "bound_y", domain=[n, c])
    bound_y[n, c] = x[n, c] - y[n] <= 0

    num_facilities = gp.Equation(m, "num_facilities")
    num_facilities[...] = gp.Sum(n, y[n]) == N_FACILITIES

    model = gp.Model(
        m,
        "p_median",
        equations=[single_x, bound_y, num_facilities],
        problem="MIP",
        sense="min",
        objective=gp.Sum([n, c], d[n, c] * x[n, c]),
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value, "open": [k for k, v in y.toDict().items() if v > 0.5]}


if __name__ == "__main__":
    print(solve())
