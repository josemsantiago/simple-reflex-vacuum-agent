# A Simple Reflex Agent in the Vacuum World

A memoryless agent that cleans a row of rooms by looking only at the square it
is standing on. Four condition-action rules, the classic two-room world of
Russell and Norvig, and six test runs — four that succeed and two written to
fail, because where a reflex agent breaks is the more instructive half.

## What this does

Implements the textbook **simple reflex agent**: on every time step it reads one
percept, matches it against a fixed table of condition-action rules, and returns
the action the first matching rule names. It keeps no memory, builds no model of
the world, and never learns. The environment is a one-dimensional vacuum world —
two rooms in the classic case, a longer corridor when we want to push on the
design — where each square is Clean or Dirty and the agent may `Suck`,
`MoveLeft`, `MoveRight`, or `Stop`.

The whole of the agent's behavior is four rules, tried top to bottom:

| # | If the current percept is… | then act |
|---|---|---|
| R1 | every square is clean | **Stop** |
| R2 | this square is dirty | **Suck** |
| R3 | this square is clean, and a square lies to the right | **MoveRight** |
| R4 | this square is clean, and this is the rightmost square | **MoveLeft** |

R1 depends on an *all-clean* sensor the environment supplies; the rest read only
the agent's own square. That single sensor is what lets a memoryless agent know
it is finished — the report explains why, and scenario 7 shows what happens
without it.

## Quick start

```bash
python3 src/simple_reflex_agent.py     # runs all scenarios, prints traces, writes outputs/
pip install -r requirements.txt        # only needed for the figures (matplotlib)
python3 src/plots.py                   # redraws the four figures from the same run
```

The agent file is **standard library only**, so the six scenarios run and print
their step-by-step traces on a bare Python install. Only the figures need
matplotlib.

## Layout

```
├── src/
│   ├── simple_reflex_agent.py   # environment, rules, agent, harness, six scenarios (the submission)
│   └── plots.py                 # the four figures, drawn from the same run
├── figures/                     # fig01 environment · fig02 rules · fig03 traces · fig04 performance
├── outputs/                     # run_log.txt (full traces) + results.json (per-scenario summary)
├── requirements.txt
└── README.md
```

## The six test runs

Performance is the standard vacuum-world score — one point per clean square per
step over a 40-step horizon — so cleaning early and holding still scores highest,
and doing nothing on a clean world is optimal.

| # | World and start | Outcome | Steps | Sucks | Moves | Score |
|---|---|---|--:|--:|--:|--:|
| 1 | Two rooms, both dirty, start A | complete | 4 | 2 | 1 | 78 |
| 2 | Two rooms, A clean / B dirty, start A | complete | 3 | 1 | 1 | 79 |
| 3 | Two rooms, both clean, start A | complete | 1 | 0 | 0 | 80 |
| 4 | Two rooms, both dirty, start B | complete | 4 | 2 | 1 | 78 |
| 5 | Four-room corridor, all dirty, start at left wall | complete | 8 | 4 | 3 | 148 |
| 6 | Four-room corridor, dirt at far left, start on the right | **incomplete** | 40 | 0 | 40 | 120 |

The two-room world is solved from any start and any dirt configuration
(scenarios 1–4). The design even generalizes to a corridor **when the agent
begins at the wall** (scenario 5): it sweeps right and cleans everything.

## Where it breaks

**Scenario 6 is the point of the project.** Drop the same agent into a
four-room corridor with the dirt behind it and it is lost: with no memory of
which way it was heading, it moves right to the wall, turns left once, immediately
turns right again at the next clean square, and oscillates between the two
rightmost rooms forever. The dirt at the far end is never reached. A model-based
agent that remembers a heading, or the set of rooms it has visited, would sweep
the corridor; a purely reactive one provably cannot.

**Scenario 7** (an extra run) removes the all-clean sensor to show the classic
shortcoming directly: a strictly local agent on an already-clean two-room world
never chooses to stop, because no local percept ever tells it the job is done.

## Note on the written report

The full written report and its supporting reference material are kept private
and are intentionally **not** part of this repository (see `.gitignore`). This
repo tracks only the code and the reproducible run artifacts (figures, outputs).
