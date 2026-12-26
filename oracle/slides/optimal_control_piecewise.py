# Slide 201 of Pyomo-Workshop-December-2023.pdf
import pyomo.environ as pyo
from optimalControl import m

m = m.clone()  # both control scripts import the same module object
# Discretize model using radau collocation
discretizer = pyo.TransformationFactory("dae.collocation")
discretizer.apply_to(m, nfe=7, ncp=6, scheme="LAGRANGE-RADAU")
# Control variable u made constant over each finite element
discretizer.reduce_collocation_points(m, var=m.u, ncp=1, contset=m.t)
# Solve algebraic model
results = pyo.SolverFactory("ipopt").solve(m)
