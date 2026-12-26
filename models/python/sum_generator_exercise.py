"""Pick exactly one of 100 toucans (Python/sum_generator_exercise.py).

The exercise only asks for the constraint, so this is a feasibility problem.
"""

import gamspy as gp


def solve():
    m = gp.Container()
    toucans = gp.Set(m, "toucans", records=range(1, 101))
    x = gp.Variable(m, "x", type="binary", domain=toucans, description="toucan is selected")

    pick_one_toucan = gp.Equation(m, "pick_one_toucan")
    pick_one_toucan[...] = gp.Sum(toucans, x[toucans]) == 1

    model = gp.Model(m, "pet_store", equations=[pick_one_toucan], problem="MIP", sense="feasibility")
    model.solve()
    assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer)
    return {"selected": sum(level > 0.5 for level in x.toDict().values())}


if __name__ == "__main__":
    print(solve())
