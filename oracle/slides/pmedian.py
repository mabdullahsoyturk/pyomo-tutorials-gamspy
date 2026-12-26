# Slides 70-72 of Pyomo-Workshop-December-2023.pdf; the last two lines replace the `pyomo solve` command
from pathlib import Path

import pyomo.environ as pyo

model = pyo.AbstractModel()

model.N = pyo.Param(within=pyo.PositiveIntegers)
model.P = pyo.Param(within=pyo.RangeSet(model.N))
model.M = pyo.Param(within=pyo.PositiveIntegers)

model.Locations = pyo.RangeSet(model.N)
model.Customers = pyo.RangeSet(model.M)

model.d = pyo.Param(model.Locations, model.Customers)
model.x = pyo.Var(model.Locations, model.Customers, bounds=(0.0, 1.0))
model.y = pyo.Var(model.Locations, within=pyo.Binary)


def obj_rule(model):
    return sum(model.d[n, m] * model.x[n, m] for n in model.Locations for m in model.Customers)


model.obj = pyo.Objective(rule=obj_rule)


def single_x_rule(model, m):
    return sum(model.x[n, m] for n in model.Locations) == 1.0


model.single_x = pyo.Constraint(model.Customers, rule=single_x_rule)


def bound_y_rule(model, n, m):
    return model.x[n, m] - model.y[n] <= 0.0


model.bound_y = pyo.Constraint(model.Locations, model.Customers, rule=bound_y_rule)


def num_facilities_rule(model):
    return sum(model.y[n] for n in model.Locations) == model.P


model.num_facilities = pyo.Constraint(rule=num_facilities_rule)

instance = model.create_instance(str(Path(__file__).with_name("pmedian.dat")))
pyo.SolverFactory("glpk").solve(instance)
