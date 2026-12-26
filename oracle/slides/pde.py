# Slides 211-214 of Pyomo-Workshop-December-2023.pdf
import pyomo.environ as pyo
from pyomo.dae import ContinuousSet, DerivativeVar

m = pyo.ConcreteModel()
m.pi = pyo.Param(initialize=3.1416)
m.t = ContinuousSet(bounds=(0, 2))
m.x = ContinuousSet(bounds=(0, 1))
m.u = pyo.Var(m.x, m.t)

m.dudx = DerivativeVar(m.u, wrt=m.x)
m.dudx2 = DerivativeVar(m.u, wrt=(m.x, m.x))
m.dudt = DerivativeVar(m.u, wrt=m.t)


def _pde(m, i, j):
    if i == 0 or j == 0:
        return pyo.Constraint.Skip
    return m.pi**2 * m.dudt[i, j] == m.dudx2[i, j]


m.pde = pyo.Constraint(m.x, m.t, rule=_pde)


def _initcon(m, i):
    if i == 0 or i == 1:
        return pyo.Constraint.Skip
    return m.u[i, 0] == pyo.sin(m.pi * i)


m.initcon = pyo.Constraint(m.x, rule=_initcon)


def _lowerbound(m, j):
    return m.u[0, j] == 0


m.lowerbound = pyo.Constraint(m.t, rule=_lowerbound)


def _upperbound(m, j):
    return m.pi * pyo.exp(-j) + m.dudx[1, j] == 0


m.upperbound = pyo.Constraint(m.t, rule=_upperbound)

# Discretize using Finite Difference Method
discretizer = pyo.TransformationFactory("dae.finite_difference")
discretizer.apply_to(m, nfe=25, wrt=m.x, scheme="BACKWARD")
discretizer.apply_to(m, nfe=20, wrt=m.t, scheme="BACKWARD")

m.obj = pyo.Objective(expr=1)  # added: a solver needs an objective
solver = pyo.SolverFactory("ipopt")
solver.solve(m, tee=True)
