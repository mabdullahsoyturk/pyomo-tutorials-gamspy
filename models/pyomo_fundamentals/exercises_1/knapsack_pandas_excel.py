"""Knapsack with the data read from an Excel sheet (exercises-1/knapsack_pandas_excel_soln.py)."""

from pathlib import Path

import gamspy as gp
import pandas as pd

DATA = Path(__file__).resolve().parents[3] / "data" / "knapsack_data.xlsx"
MAX_WEIGHT = 14


def solve():
    items = pd.read_excel(DATA, sheet_name="data", index_col=0)

    m = gp.Container()
    i = gp.Set(m, "i", records=items.index, description="items")
    benefit = gp.Parameter(m, "benefit", domain=i, records=items["Benefit"])
    weight = gp.Parameter(m, "weight", domain=i, records=items["Weight"])

    x = gp.Variable(m, "x", type="binary", domain=i)

    capacity = gp.Equation(m, "capacity")
    capacity[...] = gp.Sum(i, weight[i] * x[i]) <= MAX_WEIGHT

    model = gp.Model(
        m,
        "knapsack",
        equations=[capacity],
        problem="MIP",
        sense="max",
        objective=gp.Sum(i, benefit[i] * x[i]),
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value, "x": x.toDict()}


if __name__ == "__main__":
    print(solve())
