# Slides 215-217 of Pyomo-Workshop-December-2023.pdf. The slides stop after initialize_model(); the solve of the
# discretised model was added.
import pyomo.environ as pyo
from pyomo.dae import ContinuousSet, DerivativeVar, Simulator

m = model = pyo.ConcreteModel()

m.t = ContinuousSet(bounds=(0.0, 10.0))

m.b = pyo.Param(initialize=0.25)
m.c = pyo.Param(initialize=5.0)

m.theta = pyo.Var(m.t)
m.omega = pyo.Var(m.t)

m.dthetadt = DerivativeVar(m.theta, wrt=m.t)
m.domegadt = DerivativeVar(m.omega, wrt=m.t)

m.theta[0].fix(3.14 - 0.1)
m.omega[0].fix(0.0)


def _diffeq1(m, t):
    return m.dthetadt[t] == m.omega[t]


m.diffeq1 = pyo.Constraint(m.t, rule=_diffeq1)


def _diffeq2(m, t):
    return m.domegadt[t] == -m.b * m.omega[t] - m.c * pyo.sin(m.theta[t])


m.diffeq2 = pyo.Constraint(m.t, rule=_diffeq2)

mysim = Simulator(model, package="scipy")
tsim, profiles = mysim.simulate(integrator="vode", numpoints=100)

discretizer = pyo.TransformationFactory("dae.collocation")
discretizer.apply_to(model, nfe=8, ncp=5)
mysim.initialize_model()

m.obj = pyo.Objective(expr=1)
pyo.SolverFactory("ipopt").solve(m)
