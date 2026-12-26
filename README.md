# Pyomo tutorials in GAMSPy

GAMSPy translations of the exercises in
[Pyomo/pyomo-tutorials](https://github.com/Pyomo/pyomo-tutorials) and of the
models that only appear on the slides of the Pyomo workshop
(`Pyomo-Workshop-December-2023.pdf` in that repository): knapsack variants,
warehouse location, lot sizing, small nonlinear programs, reactor design, strip
packing as a disjunctive program, parameter estimation, optimal control and a PDE.

Translated from commit `2a4d680820af39e5e416779b5959ce1690d5d912`. This is an
independent adaptation, not affiliated with the Pyomo developers.

## Usage

```sh
uv sync
uv run gamspy install solver ipopt knitro --use-uv
uv run python models/pyomo_fundamentals/exercises_1/knapsack.py   # run one model
uv run pytest -n 4                                                # compare every model with its reference value
```

CPLEX and CONOPT come with GAMSPy; the second command adds IPOPT and KNITRO.

## Layout

The folders under `models/` follow `exercises/` upstream; the level
`exercises-1` is left out where it is the only one, and the suffix `_soln` is
dropped. Slide models are in the folder of their topic, with the slide numbers in
the docstring. The `_incomplete` files upstream are the starting points of the
exercises and are covered by their solutions.

Models written with `pyomo.dae` are discretised explicitly, with the scheme, the
number of elements and the collocation points used upstream
(`models/dynamic/_collocation.py`). Disjunctions are written as the big-M or hull
reformulation that upstream applies.

## How the translations are checked

Each model defines `solve()`, which returns its results. The test suite compares
them with `oracle/expected.json`, which was recorded by running the original
Pyomo scripts:

```sh
uv run --group oracle python oracle/run_reference.py <checkout of Pyomo/pyomo-tutorials>
```

This needs an `ipopt` executable on the PATH. HiGHS with a zero gap takes the
place of glpk. The slide models were copied into `oracle/slides`; what had to be
added to run them (a starting point, a solve statement) is stated there. The
constraint program of slides 242-243 needs CP Optimizer and is checked by
enumeration instead. Nonconvex models are solved to local optimality on both
sides.

## Models

| Model | Description | Translated from | Reference value |
|---|---|---|---|
| [cp/mouse_schedule](models/cp/mouse_schedule.py) | Scheduling two cookies, a story and some chores (Pyomo-Workshop-December-2023.pdf, slides 242-243). | `Pyomo-Workshop-December-2023.pdf, slides 242-243` | derived |
| [dynamic/optimal_control](models/dynamic/optimal_control.py) | Optimal control with a path constraint, Jacobson and Lele (Pyomo-Workshop-December-2023.pdf, slides 191-202). | `Pyomo-Workshop-December-2023.pdf, slides 191-202` | executed |
| [dynamic/param_est1](models/dynamic/param_est1.py) | Estimate the initial state of a second order system (exercises-1/param_est1_soln.py). | `exercises/Dynamic/exercises-1/param_est1_soln.py` | executed |
| [dynamic/param_est2](models/dynamic/param_est2.py) | Estimate the rate constants of A -> B -> C from concentrations (exercises-1/param_est2_soln.py). | `exercises/Dynamic/exercises-1/param_est2_soln.py` | executed |
| [dynamic/pde](models/dynamic/pde.py) | One-dimensional heat equation by backward differences (Pyomo-Workshop-December-2023.pdf, slides 211-214). | `Pyomo-Workshop-December-2023.pdf, slides 211-214` | executed |
| [dynamic/pendulum](models/dynamic/pendulum.py) | Damped pendulum by collocation (Pyomo-Workshop-December-2023.pdf, slides 215-217). | `Pyomo-Workshop-December-2023.pdf, slides 215-217` | executed |
| [dynamic/sim](models/dynamic/sim.py) | Simulate A -> B -> C with rate constants 5 and 1 (exercises-1/sim_soln.py). | `exercises/Dynamic/exercises-1/sim_soln.py` | executed |
| [dynamic/small_colloc](models/dynamic/small_colloc.py) | Collocation written out by hand for dz/dt = z^2 - 2z + 1, z(0) = -3 (exercises-1/small_colloc_soln.py). | `exercises/Dynamic/exercises-1/small_colloc_soln.py` | executed |
| [dynamic/small_dae](models/dynamic/small_dae.py) | dz/dt = z^2 - 2z + 1, z(0) = -3, discretised by pyomo.dae upstream (exercises-1/small_dae_soln.py). | `exercises/Dynamic/exercises-1/small_dae_soln.py` | executed |
| [dynamic/small_findiff](models/dynamic/small_findiff.py) | Backward finite differences for dz/dt = z^2 - 2z + 1, z(0) = -3 (exercises-1/small_findiff_soln.py). | `exercises/Dynamic/exercises-1/small_findiff_soln.py` | executed |
| [gdp/strip_packing](models/gdp/strip_packing.py) | Strip packing as a disjunctive program, big-M reformulation (GDP/exercises-1/strip_packing_soln.py). | `exercises/GDP/exercises-1/strip_packing_soln.py` | executed |
| [nonlinear/constrained_rosenbrock](models/nonlinear/constrained_rosenbrock.py) | Rosenbrock function on the unit disc (Pyomo-Workshop-December-2023.pdf, slide 19). | `Pyomo-Workshop-December-2023.pdf, slide 19` | executed |
| [nonlinear/cylinder](models/nonlinear/cylinder.py) | Cylinder of given volume with the smallest surface (Pyomo-Workshop-December-2023.pdf, slide 79). | `Pyomo-Workshop-December-2023.pdf, slide 79` | executed |
| [nonlinear/evaluation_error](models/nonlinear/evaluation_error.py) | Small NLP whose solution path leaves the domain of sqrt(x - 1) (exercises-1/evaluation_error_soln.py). | `exercises/Nonlinear/exercises-1/evaluation_error_soln.py` | executed |
| [nonlinear/evaluation_error_bounds](models/nonlinear/evaluation_error_bounds.py) | Small NLP with sqrt(x - 1) and x at least 1 (exercises-1/evaluation_error_bounds_soln.py). | `exercises/Nonlinear/exercises-1/evaluation_error_bounds_soln.py` | executed |
| [nonlinear/evaluation_error_bounds2](models/nonlinear/evaluation_error_bounds2.py) | Small NLP with sqrt(x - 1), x at least 1.001 (exercises-1/evaluation_error_bounds2_soln.py). | `exercises/Nonlinear/exercises-1/evaluation_error_bounds2_soln.py` | executed |
| [nonlinear/formulation_1](models/nonlinear/formulation_1.py) | Small NLP, constraint as a quotient (exercises-1/formulation_1_soln.py). | `exercises/Nonlinear/exercises-1/formulation_1_soln.py` | executed |
| [nonlinear/formulation_2](models/nonlinear/formulation_2.py) | Small NLP, quotient with a shifted denominator (exercises-1/formulation_2_soln.py). | `exercises/Nonlinear/exercises-1/formulation_2_soln.py` | executed |
| [nonlinear/formulation_3](models/nonlinear/formulation_3.py) | Small NLP, constraint in linear form (exercises-1/formulation_3_soln.py). | `exercises/Nonlinear/exercises-1/formulation_3_soln.py` | executed |
| [nonlinear/formulation_4](models/nonlinear/formulation_4.py) | Small NLP, quotient with y bounded below by zero (exercises-1/formulation_4_soln.py). | `exercises/Nonlinear/exercises-1/formulation_4_soln.py` | executed |
| [nonlinear/ipopt_exit_conditions](models/nonlinear/ipopt_exit_conditions.py) | Four ways an Ipopt run can end, on one parabola (Pyomo-Workshop-December-2023.pdf, slides 103-110). | `Pyomo-Workshop-December-2023.pdf, slides 103-110` | executed |
| [nonlinear/reactor_design](models/nonlinear/reactor_design.py) | Reactor volume that maximizes the yield of B in the Van de Vusse reaction (exercises-1/reactor_design_soln.py). | `exercises/Nonlinear/exercises-1/reactor_design_soln.py` | executed |
| [nonlinear/rosenbrock](models/nonlinear/rosenbrock.py) | Rosenbrock function from x = y = 1.5 (exercises-1/rosenbrock.py). | `exercises/Nonlinear/exercises-1/rosenbrock.py` | executed |
| [nonlinear/rosenbrock_init](models/nonlinear/rosenbrock_init.py) | Rosenbrock function from several starting points (exercises-1/rosenbrock_init_soln.py). | `exercises/Nonlinear/exercises-1/rosenbrock_init_soln.py` | executed |
| [pyomo_fundamentals/abstract_p_median](models/pyomo_fundamentals/abstract_p_median.py) | p-median problem from the section on abstract models (Pyomo-Workshop-December-2023.pdf, slides 70-72). | `Pyomo-Workshop-December-2023.pdf, slides 70-72` | executed |
| [pyomo_fundamentals/exercises_1/knapsack](models/pyomo_fundamentals/exercises_1/knapsack.py) | Knapsack problem (exercises-1/knapsack.py). | `exercises/PyomoFundamentals/exercises-1/knapsack.py` | executed |
| [pyomo_fundamentals/exercises_1/knapsack_ipopt](models/pyomo_fundamentals/exercises_1/knapsack_ipopt.py) | Knapsack handed to a continuous solver (exercises-1/knapsack_ipopt_soln.py). | `exercises/PyomoFundamentals/exercises-1/knapsack_ipopt_soln.py` | executed |
| [pyomo_fundamentals/exercises_1/knapsack_pandas_excel](models/pyomo_fundamentals/exercises_1/knapsack_pandas_excel.py) | Knapsack with the data read from an Excel sheet (exercises-1/knapsack_pandas_excel_soln.py). | `exercises/PyomoFundamentals/exercises-1/knapsack_pandas_excel_soln.py` | executed |
| [pyomo_fundamentals/exercises_1/knapsack_print](models/pyomo_fundamentals/exercises_1/knapsack_print.py) | Knapsack with a formatted report (exercises-1/knapsack_print_soln.py). | `exercises/PyomoFundamentals/exercises-1/knapsack_print_soln.py` | executed |
| [pyomo_fundamentals/exercises_1/knapsack_wrench](models/pyomo_fundamentals/exercises_1/knapsack_wrench.py) | Knapsack with the benefit of the wrench raised to 8 (exercises-1/knapsack_wrench_soln.py). | `exercises/PyomoFundamentals/exercises-1/knapsack_wrench_soln.py` | executed |
| [pyomo_fundamentals/exercises_2/knapsack_integer](models/pyomo_fundamentals/exercises_2/knapsack_integer.py) | Knapsack with several copies per item in binary expansion (exercises-2/knapsack_integer_soln.py). | `exercises/PyomoFundamentals/exercises-2/knapsack_integer_soln.py` | executed |
| [pyomo_fundamentals/exercises_2/knapsack_rules](models/pyomo_fundamentals/exercises_2/knapsack_rules.py) | Knapsack written with rules (exercises-2/knapsack_rules_soln.py). | `exercises/PyomoFundamentals/exercises-2/knapsack_rules_soln.py` | executed |
| [pyomo_fundamentals/exercises_2/warehouse_location](models/pyomo_fundamentals/exercises_2/warehouse_location.py) | Warehouse location problem (exercises-2/warehouse_location.py). | `exercises/PyomoFundamentals/exercises-2/warehouse_location.py` | executed |
| [pyomo_fundamentals/exercises_3/knapsack_integer_cut](models/pyomo_fundamentals/exercises_3/knapsack_integer_cut.py) | Five best knapsack solutions by integer cuts (exercises-3/knapsack_integer_cut_soln.py). | `exercises/PyomoFundamentals/exercises-3/knapsack_integer_cut_soln.py` | executed |
| [pyomo_fundamentals/exercises_3/knapsack_mutable_parameter](models/pyomo_fundamentals/exercises_3/knapsack_mutable_parameter.py) | Knapsack re-solved for a range of wrench values (exercises-3/knapsack_mutable_parameter_soln.py). | `exercises/PyomoFundamentals/exercises-3/knapsack_mutable_parameter_soln.py` | executed |
| [pyomo_fundamentals/exercises_3/lot_sizing](models/pyomo_fundamentals/exercises_3/lot_sizing.py) | Lot sizing with backlogging (exercises-3/lot_sizing_soln.py). | `exercises/PyomoFundamentals/exercises-3/lot_sizing_soln.py` | executed |
| [pyomo_fundamentals/exercises_3/warehouse_location_decorator](models/pyomo_fundamentals/exercises_3/warehouse_location_decorator.py) | Warehouse location in decorator notation (exercises-3/warehouse_location_decorator_soln.py). | `exercises/PyomoFundamentals/exercises-3/warehouse_location_decorator_soln.py` | executed |
| [python/strip_packing](models/python/strip_packing.py) | Strip packing as a disjunctive program, convex hull reformulation (Python/stripPacking.py). | `exercises/Python/stripPacking.py` | executed |
| [python/sum_generator_exercise](models/python/sum_generator_exercise.py) | Pick exactly one of 100 toucans (Python/sum_generator_exercise.py). | `exercises/Python/sum_generator_exercise.py` | executed |

## Notes on the originals

- `evaluation_error_soln.py` and `evaluation_error_bounds_soln.py` end with an Ipopt error on purpose. The ports
  reproduce that and check it.
- Slides 107 and 109 print `min -x2` for the infeasible and the unbounded problem. The Ipopt logs on slides 108 and 110
  belong to `min x2`; with `min -x2` the second problem is bounded.
- `Python/stripPacking.py` uses the transformation name `gdp.chull`, which current Pyomo calls `gdp.hull`.
- `Python/sum_generator_exercise.py` has no import statement and stops with a NameError when run.

## Not translated

- `exercises/Python/dict`, `fcn`, `forloop`, `lists` and `pandas` (`_incomplete` and `_soln`): plain Python exercises
  without a model.
- `Dynamic/exercises-1/colloc_matrix.py`: computes the collocation matrix with numpy; the computation is part of
  `models/dynamic/small_colloc.py`.
- `Dynamic/exercises-1/start_param_est2.py` and `GDP/exercises-1/strip_packing.py`: starting points of exercises whose
  solutions are translated.
- Slides 73-75 (abstract knapsack), 112 (Rosenbrock with Ipopt options), 175 and 190 (small differential equation with
  other grids), 203-206 (parameter estimation) and 234-235 (strip packing): same models as the exercises.
- Slides 129-133 (multi-period DC optimal power flow): the module and the data file it imports are not in the repository.
- Slides 207-209 (disease transmission): only results are shown.
- Slide 210 (distillation column): only a fragment of the model is shown, without data.
- Slides 219-225 (farm layout): no plot areas or bounds are given.
- Slide 135 (IDAES flash unit): built from the IDAES model library; the equations are not on the slide.
- Slides 60-61, 124-127, 151, 160-162 and 228-230: syntax or reformulation snippets without an objective or data.
- `references/CPAIOR07InfeasibilityTutorial.pdf`: archived slides by J. W. Chinneck on infeasibility analysis, not Pyomo
  models.

## License

3-clause BSD style license of the original, kept in [LICENSE](LICENSE). The
models were rewritten for GAMSPy; data and problem statements come from the
Pyomo tutorials.
