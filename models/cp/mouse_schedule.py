"""Scheduling two cookies, a story and some chores (Pyomo-Workshop-December-2023.pdf, slides 242-243).

The slides state this as a constraint program for CP Optimizer with interval
variables, precedences and a cumulative function that has to be exactly 1 from
hour 0 to 24. All data are integer, so it becomes a time-indexed MIP here:
start[a, t] = 1 if activity a starts at hour t. The length of the story does not
enter the cumulative function (it is a step at the start of the story) and only
has to be chosen such that the story ends by hour 24. There is no objective.

  "after"            starts at or after the end of the other activity
  crumbs             the first cookie implies num_crumbs = 5, and 3 or more crumbs imply sweeping
"""

import gamspy as gp

HORIZON = 24
ACTIVITIES = {  # earliest start, latest start, length, optional
    "cookie_0": (0, 4, 8, False),
    "cookie_1": (5, 16, 8, False),  # start bound 20, but it has to end by 24
    "sweep_crumbs": (0, 23, 1, True),
    "do_dishes": (0, 19, 5, True),
}
STORY_LENGTHS = (2, 3)


def solve():
    m = gp.Container()
    t = gp.Set(m, "t", records=range(HORIZON), description="hours")
    s = gp.Alias(m, "s", t)
    a = gp.Set(m, "a", records=[*ACTIVITIES, "read_story"], description="activities")
    n = gp.Set(m, "n", records=STORY_LENGTHS, description="possible lengths of the story")
    allowed = gp.Set(
        m,
        "allowed",
        domain=[a, t],
        records=[(k, h) for k, (first, last, *_) in ACTIVITIES.items() for h in range(first, last + 1)]
        + [("read_story", h) for h in range(15, HORIZON - min(STORY_LENGTHS) + 1)],
        description="possible starts",
    )
    mandatory = gp.Set(
        m, "mandatory", domain=a, records=[k for k, v in ACTIVITIES.items() if not v[3]] + ["read_story"]
    )
    length = gp.Parameter(m, "length", domain=a, records=[(k, v[2]) for k, v in ACTIVITIES.items()])
    # +1 while active, -1 while the dishes are done, +1 from the start of the story on
    height = gp.Parameter(
        m, "height", domain=a, records=[("cookie_0", 1), ("cookie_1", 1), ("sweep_crumbs", 1), ("do_dishes", -1)]
    )

    start = gp.Variable(m, "start", type="binary", domain=[a, t])
    start.fx[a, t].where[~allowed[a, t]] = 0
    present = gp.Variable(m, "present", type="binary", domain=a)
    story_length = gp.Variable(m, "story_length", type="binary", domain=n)
    num_crumbs = gp.Variable(m, "num_crumbs", type="integer")
    num_crumbs.up = 100

    present.fx[mandatory[a]] = 1

    starts_once = gp.Equation(m, "starts_once", domain=a)
    starts_once[a] = gp.Sum(t, start[a, t]) == present[a]

    one_length = gp.Equation(m, "one_length")
    one_length[...] = gp.Sum(n, story_length[n]) == 1
    story_ends = gp.Equation(m, "story_ends")
    story_ends[...] = gp.Sum(t, t.val * start["read_story", t]) + gp.Sum(n, n.val * story_length[n]) <= HORIZON

    cookies = gp.Equation(m, "cookies", description="the second cookie comes after the first")
    cookies[...] = gp.Sum(t, t.val * start["cookie_1", t]) >= (
        gp.Sum(t, t.val * start["cookie_0", t]) + length["cookie_0"]
    )

    # the first cookie is always eaten, so its implication num_crumbs = 5 always holds
    cookies_imply_crumbs = gp.Equation(m, "cookies_imply_crumbs")
    cookies_imply_crumbs[...] = num_crumbs == 5
    good_mouse = gp.Equation(m, "good_mouse", description="3 or more crumbs imply sweeping")
    good_mouse[...] = num_crumbs <= 2 + 98 * present["sweep_crumbs"]

    sweep_after = gp.Equation(m, "sweep_after", description="sweep after the second cookie")
    sweep_after[...] = gp.Sum(t, t.val * start["sweep_crumbs", t]) >= (
        gp.Sum(t, t.val * start["cookie_1", t]) + length["cookie_1"] - HORIZON * (1 - present["sweep_crumbs"])
    )

    occupied = gp.Equation(m, "occupied", domain=t, description="exactly one mouse is occupied in every hour")
    occupied[t] = (
        gp.Sum(gp.Domain(a, s).where[(s.ord <= t.ord) & (s.ord > t.ord - length[a])], height[a] * start[a, s])
        + gp.Sum(s.where[s.ord <= t.ord], start["read_story", s])
        == 1
    )

    model = gp.Model(m, "mouse_schedule", equations=m.getEquations(), problem="MIP", sense="feasibility")
    model.solve()
    assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer)
    return {
        "starts": {k: int(h) for (k, h), level in start.toDict().items() if level > 0.5},
        "num_crumbs": float(num_crumbs.toValue()),
    }


if __name__ == "__main__":
    print(solve())
