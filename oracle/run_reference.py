"""Run the original Pyomo exercises and slide examples and record their results in oracle/expected.json.

    python oracle/run_reference.py <checkout of Pyomo/pyomo-tutorials>

The exercise scripts are executed from the checkout; the examples that only exist on the slides are in
oracle/slides, copied from the PDF. `ipopt` has to be on the PATH. Patches applied while the scripts run:
  - SolverFactory("glpk") returns HiGHS with a zero gap (glpk is not needed then)
  - the transformation name gdp.chull, which Pyomo has since renamed, is mapped to gdp.hull
  - sum_generator_exercise.py lacks its imports and never solves its model; both are added
  - figures are drawn with a non-interactive backend
The schedule of slides 242-243 needs CP Optimizer; it is enumerated by brute force instead.
"""

import contextlib
import io
import itertools
import json
import logging
import os
import runpy
import sys
from pathlib import Path

os.environ["MPLBACKEND"] = "Agg"

import pyomo.environ as pyo  # noqa: E402
from pyomo.common.errors import ApplicationError  # noqa: E402
from pyomo.dae import Simulator  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
UPSTREAM = Path(sys.argv[1]).resolve()
SLIDES = ROOT / "oracle" / "slides"
FUNDAMENTALS = "exercises/PyomoFundamentals"
NONLINEAR = "exercises/Nonlinear/exercises-1"
DYNAMIC = "exercises/Dynamic/exercises-1"
PDF = "Pyomo-Workshop-December-2023.pdf"
STATUS = {"optimal": "OptimalLocal", "infeasible": "InfeasibleLocal", "unbounded": "Unbounded"}  # Ipopt in GAMS

solves = []  # one snapshot per solve of the running script
simulations = []  # (times, profiles, variable names) per Simulator run
original_factory = pyo.SolverFactory
original_transformation = pyo.TransformationFactory
original_simulate = Simulator.simulate


class RecordingSolver:
    def __init__(self, name):
        self.highs = name == "glpk"
        self.solver = original_factory("appsi_highs" if self.highs else name)
        self.options = self.solver.options
        if self.highs:
            self.options["mip_rel_gap"] = 0

    def solve(self, model, **kwargs):
        kwargs.pop("tee", None)
        with contextlib.redirect_stderr(io.StringIO()):
            results = self.solver.solve(model, **kwargs)
        objective = next(model.component_data_objects(pyo.Objective, active=True), None)
        solves.append(
            {
                "model": model,
                "status": str(results.solver.termination_condition),
                "objective": None if objective is None else pyo.value(objective, exception=False),
                "values": {v.name: v.value for v in model.component_data_objects(pyo.Var)},
            }
        )
        return results


def recording_simulate(self, *args, **kwargs):
    out = original_simulate(self, *args, **kwargs)
    simulations.append((*out, [str(v) for v in self.get_variable_order()]))
    return out


def transformation(name, *args, **kwargs):
    return original_transformation({"gdp.chull": "gdp.hull"}.get(name, name), *args, **kwargs)


def run(path):
    """Execute a script; `solves` and `simulations` hold what it did."""
    solves.clear()
    simulations.clear()
    os.chdir(path.parent)
    sys.path.insert(0, str(path.parent))
    init = {}
    if path.name == "sum_generator_exercise.py":
        init = {name: getattr(pyo, name) for name in ("ConcreteModel", "RangeSet", "Var", "Binary", "Constraint")}
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            namespace = runpy.run_path(str(path), init_globals=init)
            if init:
                namespace["m"].obj = pyo.Objective(expr=0)
                RecordingSolver("glpk").solve(namespace["m"])
        return namespace
    finally:
        sys.path.pop(0)


def value(name):
    return float(solves[-1]["values"][name])


def indexed(name):
    """Values of an indexed variable in the last solve, keyed by index."""
    prefix = name + "["
    return {k[len(prefix) : -1]: float(v) for k, v in solves[-1]["values"].items() if k.startswith(prefix)}


def objective():
    return {"objective": solves[-1]["objective"]}


def selected(name):
    return [k for k, v in indexed(name).items() if v > 0.5]


def xy():
    return objective() | {"x": value("x"), "y": value("y")}


def series(name, second=None):
    """Values over all points of a one-dimensional grid; with `second`, at that index of the second dimension."""
    return [v for k, v in indexed(name).items() if second is None or k.endswith("," + second)]


def at_breaks(var, time):
    model = solves[-1]["model"]
    return [pyo.value(getattr(model, var)[t]) for t in getattr(model, time).get_finite_elements()]


def simulation(column):
    return [float(v) for v in simulations[-1][1][:, column]]


def evaluation_error(path):
    """Upstream stops with halt_on_ampl_error; check that this is what happens."""
    log = io.StringIO()
    handler = logging.StreamHandler(log)
    logger = logging.getLogger("pyomo")
    propagate, logger.propagate = logger.propagate, False
    others, logger.handlers = logger.handlers, [handler]
    try:
        run(path)
    except ApplicationError:
        return {"evaluation_error": "can't evaluate sqrt(" in " ".join(log.getvalue().split())}
    finally:
        logger.handlers, logger.propagate = others, propagate
    return {"evaluation_error": False}


def mouse_schedules():
    """All feasible integer schedules of the constraint program on slides 242-243, by enumeration."""
    found = []
    for first, second, story, story_length in itertools.product(range(5), range(5, 21), range(15, 25), (2, 3)):
        if second < first + 8 or second + 8 > 24 or story + story_length > 24:
            continue
        # eating the first cookie implies num_crumbs = 5, which implies sweeping, after the second cookie
        for sweep, dishes in itertools.product(range(second + 8, 24), [None, *range(20)]):
            occupied = [
                (first <= t < first + 8)
                + (second <= t < second + 8)
                + (t >= story)
                + (t == sweep)
                - (dishes is not None and dishes <= t < dishes + 5)
                for t in range(24)
            ]
            if occupied == [1] * 24:
                starts = {"cookie_0": first, "cookie_1": second, "read_story": story, "sweep_crumbs": sweep}
                starts |= {} if dishes is None else {"do_dishes": dishes}
                if starts not in found:
                    found.append(starts)
    assert len(found) == 1
    return {"starts": found[0], "num_crumbs": 5}


def case(source, results, kind="executed", **extra):
    path = SLIDES / source if source.endswith(".py") and "/" not in source else UPSTREAM / source
    label = f"{PDF}, {extra.pop('slides')}" if "slides" in extra else source
    if results in (evaluation_error,):
        expected = evaluation_error(path)
    elif kind == "derived":
        expected = results()
    else:
        run(path)
        expected = results()
    print(label, expected if len(str(expected)) < 300 else f"{str(expected)[:300]}...")
    return {"source": label, "kind": kind, **extra, "expected": expected}


def knapsack():
    return objective() | {"x": indexed("x")}


def main():
    pyo.SolverFactory = RecordingSolver
    pyo.TransformationFactory = transformation
    Simulator.simulate = recording_simulate
    models = {}

    def add(name, *args, **kwargs):
        models[f"models/{name}.py"] = case(*args, **kwargs)

    one, two, three = (f"{FUNDAMENTALS}/exercises-{n}" for n in (1, 2, 3))
    fun = "pyomo_fundamentals"
    add(f"{fun}/exercises_1/knapsack", f"{one}/knapsack.py", knapsack)
    add(f"{fun}/exercises_1/knapsack_ipopt", f"{one}/knapsack_ipopt_soln.py", knapsack)
    add(f"{fun}/exercises_1/knapsack_pandas_excel", f"{one}/knapsack_pandas_excel_soln.py", knapsack)
    add(
        f"{fun}/exercises_1/knapsack_print",
        f"{one}/knapsack_print_soln.py",
        lambda: objective() | {"selected": selected("x")},
    )
    add(
        f"{fun}/exercises_1/knapsack_wrench",
        f"{one}/knapsack_wrench_soln.py",
        objective,
        note="Two optimal solutions, so only the objective is compared.",
    )
    add(
        f"{fun}/exercises_2/knapsack_integer",
        f"{two}/knapsack_integer_soln.py",
        knapsack,
    )
    add(f"{fun}/exercises_2/knapsack_rules", f"{two}/knapsack_rules_soln.py", knapsack)
    add(
        f"{fun}/exercises_2/warehouse_location",
        f"{two}/warehouse_location.py",
        lambda: objective() | {"open": selected("y")},
    )
    add(
        f"{fun}/exercises_3/knapsack_integer_cut",
        f"{three}/knapsack_integer_cut_soln.py",
        lambda: {
            "objectives": [s["objective"] for s in solves],
            "solutions": [sorted(k[2:-1] for k, v in s["values"].items() if v > 0.5) for s in solves],
        },
    )
    add(
        f"{fun}/exercises_3/knapsack_mutable_parameter",
        f"{three}/knapsack_mutable_parameter_soln.py",
        lambda: {
            "objectives": {str(n): s["objective"] for n, s in enumerate(solves, 1)},
            "wrench_selected": {str(n): round(s["values"]["x[wrench]"]) for n, s in enumerate(solves, 1) if n != 8},
        },
        note="With a benefit of 8 there are optimal solutions with and without the wrench.",
    )
    add(f"{fun}/exercises_3/lot_sizing", f"{three}/lot_sizing_soln.py", objective)
    add(
        f"{fun}/exercises_3/warehouse_location_decorator",
        f"{three}/warehouse_location_decorator_soln.py",
        lambda: objective() | {"open": selected("y")},
    )
    add(
        f"{fun}/abstract_p_median",
        "pmedian.py",
        lambda: objective() | {"open": selected("y")},
        slides="slides 70-72",
    )

    add(
        "nonlinear/evaluation_error",
        f"{NONLINEAR}/evaluation_error_soln.py",
        evaluation_error,
        note="Upstream stops with an evaluation error on purpose; the port has to do the same.",
    )
    add(
        "nonlinear/evaluation_error_bounds",
        f"{NONLINEAR}/evaluation_error_bounds_soln.py",
        evaluation_error,
        note="Upstream stops with an evaluation error on purpose; the port has to do the same with Ipopt. The optimum "
        "is derived: y^2 = x - 1 turns the objective into (x - 1.01)^2 + x - 1, which increases for x >= 1.",
    )
    models["models/nonlinear/evaluation_error_bounds.py"]["expected"] |= {"objective": (1 - 1.01) ** 2, "x": 1}
    add("nonlinear/evaluation_error_bounds2", f"{NONLINEAR}/evaluation_error_bounds2_soln.py", xy)
    for n in (1, 2, 3, 4):
        add(f"nonlinear/formulation_{n}", f"{NONLINEAR}/formulation_{n}_soln.py", xy)
    add(
        "nonlinear/reactor_design",
        f"{NONLINEAR}/reactor_design_soln.py",
        lambda: objective() | {k: value(k) for k in ("sv", "ca", "cb", "cc", "cd")},
    )
    add("nonlinear/rosenbrock", f"{NONLINEAR}/rosenbrock.py", xy)
    add(
        "nonlinear/rosenbrock_init",
        f"{NONLINEAR}/rosenbrock_init_soln.py",
        lambda: {
            "solutions": {
                str(n): {"objective": s["objective"], "x": s["values"]["x"], "y": s["values"]["y"]}
                for n, s in enumerate(solves, 2)
            }
        },
    )
    add("nonlinear/constrained_rosenbrock", "constrained_rosenbrock.py", xy, slides="slide 19")
    add(
        "nonlinear/cylinder",
        "cylinder.py",
        lambda: objective() | {"r": value("r"), "h": value("h")},
        slides="slide 79",
        note="The slide has no starting point; r = h = 1 on both sides.",
    )
    add(
        "nonlinear/ipopt_exit_conditions",
        "ipopt_exit_conditions.py",
        lambda: {
            name: {"status": STATUS[s["status"]]} | ({} if name == "unbounded" else {"x2": s["values"]["x2"]})
            for name, s in zip(("successful", "regularization", "infeasible", "unbounded"), solves)
        },
        slides="slides 103-110",
        note="The slides print min -x2 for the last two cases, which contradicts their own Ipopt logs; min x2 is used.",
    )

    add("dynamic/small_findiff", f"{DYNAMIC}/small_findiff_soln.py", lambda: {"z": series("z")})
    add(
        "dynamic/small_colloc",
        f"{DYNAMIC}/small_colloc_soln.py",
        lambda: {"time": series("time"), "z": series("z")},
    )
    add(
        "dynamic/small_dae",
        f"{DYNAMIC}/small_dae_soln.py",
        # the boundary point 0.5 is stored once in Pyomo and twice (end and start of an element) in the port
        lambda: {"z": series("z")[:4] + series("z")[3:]},
    )
    add(
        "dynamic/param_est1",
        f"{DYNAMIC}/param_est1_soln.py",
        lambda: objective() | {"p1": value("p1"), "p2": value("p2"), "x1_breaks": at_breaks("x1", "t")},
        atol=1e-8,
    )
    add(
        "dynamic/param_est2",
        f"{DYNAMIC}/param_est2_soln.py",
        lambda: objective() | {"k1": value("k1"), "k2": value("k2")},
        atol=1e-9,
    )
    add(
        "dynamic/sim",
        f"{DYNAMIC}/sim_soln.py",
        lambda: {"a": simulation(0), "b": simulation(1)},
        rtol=1e-5,
        note="The reference is a numerical integration whose own error is of the order of 1e-6.",
    )
    add(
        "dynamic/pendulum",
        "pendulum.py",
        lambda: {"theta_breaks": at_breaks("theta", "t")},
        slides="slides 215-217",
        note="The slides stop before the discretised model is solved; that solve was added to the reference.",
    )
    run(SLIDES / "optimal_control_piecewise.py")
    piecewise = {"objective_piecewise": solves[-1]["objective"], "u_piecewise": at_breaks("u", "t")[1:]}
    add(
        "dynamic/optimal_control",
        "optimal_control_collocated.py",
        lambda: objective() | piecewise,
        slides="slides 191-202",
    )
    add(
        "dynamic/pde",
        "pde.py",
        lambda: {"u_right": series_at(1), "u_middle": series_at(0.4)},
        slides="slides 211-214",
        atol=1e-8,
    )

    add("gdp/strip_packing", "exercises/GDP/exercises-1/strip_packing_soln.py", objective)
    add("python/strip_packing", "exercises/Python/stripPacking.py", objective)
    add(
        "python/sum_generator_exercise",
        "exercises/Python/sum_generator_exercise.py",
        lambda: {"selected": len(selected("x"))},
        note="The upstream script has no imports and no solve; both were added to the reference.",
    )
    add(
        "cp/mouse_schedule",
        PDF,
        mouse_schedules,
        kind="derived",
        slides="slides 242-243",
        note="CP Optimizer is not available; brute force over integer schedules finds exactly one choice of starts.",
    )
    (ROOT / "oracle" / "expected.json").write_text(json.dumps(models, indent=2) + "\n")


def series_at(position):
    model = solves[-1]["model"]
    return [pyo.value(model.u[position, t]) for t in model.t]


main()
