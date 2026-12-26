# Slide 19 of Pyomo-Workshop-December-2023.pdf
import pyomo.environ as pyo

m = pyo.ConcreteModel()
m.x = pyo.Var(initialize=-1.5, bounds=(-2, 2))
m.y = pyo.Var(initialize=1.5, bounds=(-2, 2))
m.obj = pyo.Objective(expr=(m.x - 1) ** 2 + 100 * (m.y - m.x**2) ** 2)
m.const = pyo.Constraint(expr=m.x**2 + m.y**2 <= 1)
pyo.SolverFactory("ipopt").solve(m)
print(f"x={pyo.value(m.x)}, y={pyo.value(m.y)}")
