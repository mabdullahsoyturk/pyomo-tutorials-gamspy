# Slide 199 of Pyomo-Workshop-December-2023.pdf
import pyomo.environ as pyo
from optimalControl import m

m = m.clone()  # both control scripts import the same module object
# Discretize model using radau collocation
pyo.TransformationFactory("dae.collocation").apply_to(m, nfe=7, ncp=6, scheme="LAGRANGE-RADAU")
# Solve algebraic model
results = pyo.SolverFactory("ipopt").solve(m)
