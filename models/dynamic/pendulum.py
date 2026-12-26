"""Damped pendulum by collocation (Pyomo-Workshop-December-2023.pdf, slides 215-217).

    d theta/dt = omega,  d omega/dt = -b omega - c sin(theta),  theta(0) = 3.14 - 0.1,  omega(0) = 0

The slides simulate the model with scipy, discretise it (8 elements, 5 Radau
points) and initialise the discretised model with the simulation. The same is
done here, with a Runge-Kutta integration in place of scipy, and the square
system is then solved as CNS. The starting point matters: from the initial state
repeated at every point CONOPT does not find a solution.
"""

import gamspy as gp
import numpy as np
from _collocation import grid, radau

N_ELEMENTS = 8
N_POINTS = 5
HORIZON = 10
B, C = 0.25, 5.0
THETA_0 = 3.14 - 0.1


def simulate(times, step=1e-3):
    """Integrate the pendulum with the classical Runge-Kutta method; one state (theta, omega) per time."""

    def rhs(state):
        return np.array([state[1], -B * state[1] - C * np.sin(state[0])])

    states, state, now = [], np.array([THETA_0, 0.0]), 0.0
    for time in times:
        n_steps = int(np.ceil((time - now) / step))
        for _ in range(n_steps):
            dt = (time - now) / n_steps
            s1 = rhs(state)
            s2 = rhs(state + dt / 2 * s1)
            s3 = rhs(state + dt / 2 * s2)
            s4 = rhs(state + dt * s3)
            state = state + dt / 6 * (s1 + 2 * s2 + 2 * s3 + s4)
        now = time
        states.append(state)
    return np.array(states)


def solve():
    m = gp.Container()
    e = gp.Set(m, "e", records=[f"e{n}" for n in range(1, N_ELEMENTS + 1)], description="finite elements")
    c = gp.Set(m, "c", records=range(N_POINTS + 1), description="collocation points, 0 is the start of the element")
    k = gp.Alias(m, "k", c)
    adot = gp.Parameter(m, "adot", domain=[k, c], records=radau(N_POINTS)[1])
    h = HORIZON / N_ELEMENTS

    theta = gp.Variable(m, "theta", domain=[e, c])
    omega = gp.Variable(m, "omega", domain=[e, c])
    times = grid(np.linspace(0, HORIZON, N_ELEMENTS + 1), N_POINTS)[1]
    start = simulate(times.ravel())
    theta0 = gp.Parameter(m, "theta0", domain=[e, c], records=start[:, 0].reshape(times.shape))
    omega0 = gp.Parameter(m, "omega0", domain=[e, c], records=start[:, 1].reshape(times.shape))
    theta.l[e, c] = theta0[e, c]
    omega.l[e, c] = omega0[e, c]

    diffeq1 = gp.Equation(m, "diffeq1", domain=[e, c])
    diffeq1[e, c].where[~c.first] = gp.Sum(k, adot[k, c] * theta[e, k]) == h * omega[e, c]
    diffeq2 = gp.Equation(m, "diffeq2", domain=[e, c])
    diffeq2[e, c].where[~c.first] = gp.Sum(k, adot[k, c] * omega[e, k]) == h * (
        -B * omega[e, c] - C * gp.math.sin(theta[e, c])
    )

    theta_start = gp.Equation(m, "theta_start", domain=[e, c], description="initial condition and continuity")
    theta_start[e, c].where[c.first] = theta[e, c] == gp.Number(THETA_0).where[e.first] + gp.Sum(
        k.where[k.last], theta[e.lag(1), k]
    )
    omega_start = gp.Equation(m, "omega_start", domain=[e, c], description="initial condition and continuity")
    omega_start[e, c].where[c.first] = omega[e, c] == gp.Sum(k.where[k.last], omega[e.lag(1), k])

    model = gp.Model(m, "pendulum", equations=[diffeq1, diffeq2, theta_start, omega_start], problem="CNS")
    model.solve(solver="CONOPT")
    assert model.status in (gp.ModelStatus.Solved, gp.ModelStatus.SolvedUnique)
    theta_values = theta.toDict()
    return {"theta_breaks": [theta_values["e1", "0"]] + [theta_values[el, str(N_POINTS)] for el in e.toList()]}


if __name__ == "__main__":
    print(solve())
