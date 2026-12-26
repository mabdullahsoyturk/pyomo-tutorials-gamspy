# Slides 103-110 of Pyomo-Workshop-December-2023.pdf give the four problems as formulas. For the infeasible and the
# unbounded case the slide prints `min -x2`, but the Ipopt logs next to them (objective equal to x2, -1e20 in the
# unbounded case) and the arrows in the figures belong to `min x2`, which is used here.
import logging

import pyomo.environ as pyo

logging.getLogger("pyomo").setLevel(logging.ERROR)

CASES = [  # start, bounds of x1, lower bound of x2
    ((0.5, 0.5), (-1, 1), None),
    ((0.0, 2.0), (-1, 1), None),
    ((0.5, 0.5), (-1, 1), 2),
    ((0.5, 0.5), (-1, None), None),
]
for (x1, x2), bounds, lower in CASES:
    model = pyo.ConcreteModel()
    model.x1 = pyo.Var(initialize=x1, bounds=bounds)
    model.x2 = pyo.Var(initialize=x2, bounds=(lower, None))
    model.obj = pyo.Objective(expr=model.x2)
    model.con = pyo.Constraint(expr=-model.x2 == model.x1**2 - 1)
    pyo.SolverFactory("ipopt").solve(model)
