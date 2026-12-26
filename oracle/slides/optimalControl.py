# Slides 191-198 of Pyomo-Workshop-December-2023.pdf
import pyomo.environ as pyo
from pyomo.dae import ContinuousSet, DerivativeVar

model = m = pyo.ConcreteModel()

m.tf = pyo.Param(initialize=1)
m.t = ContinuousSet(bounds=(0, m.tf))

m.u = pyo.Var(m.t, initialize=0)
m.x1 = pyo.Var(m.t)
m.x2 = pyo.Var(m.t)
m.x3 = pyo.Var(m.t)

m.dx1dt = DerivativeVar(m.x1, wrt=m.t)
m.dx2dt = DerivativeVar(m.x2, wrt=m.t)
m.dx3dt = DerivativeVar(m.x3, wrt=m.t)

m.obj = pyo.Objective(expr=m.x3[m.tf])


def _x1dot(m, t):
    return m.dx1dt[t] == m.x2[t]


m.x1dot = pyo.Constraint(m.t, rule=_x1dot)


def _x2dot(m, t):
    return m.dx2dt[t] == -m.x2[t] + m.u[t]


m.x2dot = pyo.Constraint(m.t, rule=_x2dot)


def _x3dot(m, t):
    return m.dx3dt[t] == m.x1[t] ** 2 + m.x2[t] ** 2 + 0.005 * m.u[t] ** 2


m.x3dot = pyo.Constraint(m.t, rule=_x3dot)


def _con(m, t):
    return m.x2[t] - 8 * (t - 0.5) ** 2 + 0.5 <= 0


m.con = pyo.Constraint(m.t, rule=_con)


def _init(m):
    yield m.x1[0] == 0
    yield m.x2[0] == -1
    yield m.x3[0] == 0


m.init_conditions = pyo.ConstraintList(rule=_init)
