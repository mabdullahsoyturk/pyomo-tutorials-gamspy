# Slide 79 of Pyomo-Workshop-December-2023.pdf. The slide neither solves the model nor gives a starting point;
# both were added here.
import math

import pyomo.environ as pyo

model = pyo.ConcreteModel()
model.r = pyo.Var(initialize=1)
model.h = pyo.Var(initialize=1)


def surf_area_obj_rule(m):
    return 2 * math.pi * m.r * (m.r + m.h)


model.surf_area_obj = pyo.Objective(rule=surf_area_obj_rule)


def vol_con_rule(m):
    return math.pi * m.h * m.r**2 == 355


model.vol_con = pyo.Constraint(rule=vol_con_rule)

pyo.SolverFactory("ipopt").solve(model)
