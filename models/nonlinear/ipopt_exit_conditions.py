"""Four ways an Ipopt run can end, on one parabola (Pyomo-Workshop-December-2023.pdf, slides 103-110).

    min x2  s.t.  -x2 = x1^2 - 1,  -1 <= x1 <= 1

  successful      ends at the minimum x1 = 1
  regularization  starts at x1 = 0 and stays at that stationary point, the maximum of the parabola
  infeasible      additionally requires x2 >= 2
  unbounded       drops the upper bound of x1

For the last two cases the slides print `min -x2`. That does not fit the Ipopt
logs and figures next to them, and `min -x2` would not be unbounded, so `min x2`
is used throughout.
"""

import gamspy as gp

CASES = {  # start of x1 and x2, upper bound of x1, lower bound of x2
    "successful": (0.5, 0.5, 1, None),
    "regularization": (0.0, 2.0, 1, None),
    "infeasible": (0.5, 0.5, 1, 2),
    "unbounded": (0.5, 0.5, None, None),
}


def solve():
    results = {}
    for case, (start_1, start_2, upper_1, lower_2) in CASES.items():
        m = gp.Container()
        x1 = gp.Variable(m, "x1")
        x2 = gp.Variable(m, "x2")
        x1.l, x2.l = start_1, start_2
        x1.lo = -1
        if upper_1 is not None:
            x1.up = upper_1
        if lower_2 is not None:
            x2.lo = lower_2

        con = gp.Equation(m, "con")
        con[...] = -x2 == gp.math.sqr(x1) - 1

        model = gp.Model(m, "parabola", equations=[con], problem="NLP", sense="min", objective=x2)
        model.solve(solver="IPOPT")
        assert model.solve_status == gp.SolveStatus.NormalCompletion
        results[case] = {"status": model.status.name, "x1": float(x1.toValue()), "x2": float(x2.toValue())}
    return results


if __name__ == "__main__":
    print(solve())
