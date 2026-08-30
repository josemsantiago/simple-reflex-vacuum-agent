#!/usr/bin/env python3
"""A simple reflex agent in the classic vacuum world.

A simple reflex agent chooses its next action from the *current percept alone*.
It keeps no memory of where it has been, builds no model of the world, and never
learns from experience; every action is a direct lookup in a fixed table of
condition-action rules. This file is self-contained and uses only the Python
standard library, so it runs anywhere with `python3 simple_reflex_agent.py`.

The three moving parts are kept deliberately separate:

  * `VacuumWorld`        -- the environment: a row of squares, each Clean or
                            Dirty, an agent sitting on one of them, and the
                            sensors and actuators that connect the two.
  * `RULES` / `rule_match` -- the condition-action rules, written as an ordered
                            table so the mapping from percept to action is the
                            whole of the agent's "intelligence" and can be read
                            off directly.
  * `SimpleReflexAgent`  -- the agent program, which is nothing more than
                            "match the current percept against the rules and
                            return the action." It stores no state between calls.

Running the file executes six scenarios (Part 3) plus one strict-local
demonstration, prints a step-by-step trace of each, and writes the traces and a
machine-readable summary to `../outputs/`.
"""
from __future__ import annotations

import json
from collections import namedtuple
from pathlib import Path

# --------------------------------------------------------------------------- #
# Environment vocabulary
# --------------------------------------------------------------------------- #
# Two square states and the four things an agent can do. Keeping these as named
# constants means a typo becomes an error instead of a silently wrong action.
CLEAN, DIRTY = "Clean", "Dirty"
SUCK, MOVE_LEFT, MOVE_RIGHT, STOP = "Suck", "MoveLeft", "MoveRight", "Stop"

# A percept is the complete snapshot the agent is handed on a single time step.
# A simple reflex agent may look at *only* these fields and nothing else -- no
# history, no counters, no memory of earlier percepts.
#
#   location       label of the square the agent is on (e.g. "A")
#   status         Clean or Dirty at that square, from the dirt sensor
#   at_left_wall   True if there is no square to the left  (bump sensor)
#   at_right_wall  True if there is no square to the right (bump sensor)
#   all_clean      True if every square is clean, from a task-completion sensor
#
# `all_clean` is a deliberate modeling choice discussed in the report: it is a
# global sensor the environment supplies, not something the agent remembers.
# Without it a memoryless agent cannot know the job is finished (see the strict
# scenario below), so the assignment's "all locations are clean -> stop" rule
# needs it.
Percept = namedtuple(
    "Percept", ["location", "status", "at_left_wall", "at_right_wall", "all_clean"]
)


class VacuumWorld:
    """A one-dimensional vacuum world: squares laid out left to right.

    Two squares reproduce Russell and Norvig's classic Room A / Room B world;
    more than two squares turn it into a corridor, which the report uses to show
    where a memoryless agent stops being reliable. The environment owns the
    world state; the agent only ever sees it through `percept()`.
    """

    def __init__(self, layout, agent_index=0, labels=None):
        # `layout` is a list of square states, e.g. [DIRTY, DIRTY]. The agent
        # starts on square `agent_index`. Squares are labeled A, B, C, ...
        self.squares = list(layout)
        self.n = len(self.squares)
        self.agent_index = agent_index
        self.labels = labels or [chr(ord("A") + i) for i in range(self.n)]
        assert 0 <= agent_index < self.n, "agent must start on an existing square"

    # -- sensing ----------------------------------------------------------- #
    def percept(self, sense_completion=True):
        """Build the percept for the square the agent currently occupies.

        `sense_completion` toggles the global all-clean sensor. Turning it off
        models a strictly local agent that can feel only its own square.
        """
        i = self.agent_index
        return Percept(
            location=self.labels[i],
            status=self.squares[i],
            at_left_wall=(i == 0),
            at_right_wall=(i == self.n - 1),
            all_clean=self.is_all_clean() if sense_completion else False,
        )

    def is_all_clean(self):
        return all(s == CLEAN for s in self.squares)

    # -- acting ------------------------------------------------------------ #
    def apply(self, action):
        """Carry out one action and report what changed, in plain words."""
        i = self.agent_index
        if action == SUCK:
            if self.squares[i] == DIRTY:
                self.squares[i] = CLEAN
                return f"cleaned square {self.labels[i]}"
            return f"square {self.labels[i]} was already clean"
        if action == MOVE_RIGHT:
            self.agent_index = min(self.n - 1, i + 1)
            return f"moved right to {self.labels[self.agent_index]}"
        if action == MOVE_LEFT:
            self.agent_index = max(0, i - 1)
            return f"moved left to {self.labels[self.agent_index]}"
        if action == STOP:
            return "stopped"
        return "did nothing"

    # -- display ----------------------------------------------------------- #
    def snapshot(self):
        """A compact ASCII picture: '*' dirty, '.' clean, '>' marks the agent."""
        cells = []
        for i, state in enumerate(self.squares):
            mark = "*" if state == DIRTY else "."
            cell = f"[{self.labels[i]}:{mark}]"
            cells.append((">" if i == self.agent_index else " ") + cell)
        return " ".join(cells)


# --------------------------------------------------------------------------- #
# Condition-action rules
# --------------------------------------------------------------------------- #
# A rule pairs a *condition* on the current percept with the *action* to take
# when it holds. The rules are tried in order and the first match wins, so their
# order encodes their priority: finishing beats cleaning, cleaning beats moving.
# This ordered table IS the agent's policy -- there is nothing else to it.
Rule = namedtuple("Rule", ["name", "condition", "action", "description"])

RULES = [
    Rule(
        "task-complete",
        lambda p: p.all_clean,
        STOP,
        "Every square is clean: report completion and halt.",
    ),
    Rule(
        "clean-dirt",
        lambda p: p.status == DIRTY,
        SUCK,
        "Current square is dirty: suck up the dirt.",
    ),
    Rule(
        "sweep-right",
        lambda p: not p.at_right_wall,
        MOVE_RIGHT,
        "Current square is clean and a square lies to the right: move right to look for dirt.",
    ),
    Rule(
        "turn-at-wall",
        lambda p: p.at_right_wall,
        MOVE_LEFT,
        "Current square is clean and this is the rightmost square: move left.",
    ),
]

# The same table with the completion rule removed: a strictly local agent that
# has no way to sense that the whole world is clean. It is used once, on a
# spotless two-square world, to show that such an agent never stops -- the
# textbook shortcoming of a purely reactive design.
STRICT_RULES = [r for r in RULES if r.name != "task-complete"]


def rule_match(percept, rules):
    """Return the first rule whose condition is true for this percept.

    This is the entire decision procedure. If nothing matched (it always does,
    given the table above) the agent stops rather than crashes.
    """
    for rule in rules:
        if rule.condition(percept):
            return rule
    return Rule("no-match", lambda p: True, STOP, "No rule matched: stop.")


class SimpleReflexAgent:
    """The agent program: percept in, action out, and no memory in between.

    The object holds a fixed rule table and a name. It deliberately keeps *no*
    attribute that changes from one call to the next -- no step counter, no
    trail of visited squares, no learned statistics. Everything the agent
    "knows" on a given step arrives in that step's percept.
    """

    def __init__(self, rules=RULES, name="simple-reflex"):
        self.rules = rules
        self.name = name

    def program(self, percept):
        """Map the current percept to an action via the condition-action rules."""
        rule = rule_match(percept, self.rules)
        return rule.action, rule


# --------------------------------------------------------------------------- #
# Simulation harness
# --------------------------------------------------------------------------- #
def run_episode(world, agent, max_steps=40, sense_completion=True, verbose=True):
    """Run one agent in one world until it stops or the step budget runs out.

    Returns a dict of results: the full percept-action trace, whether the world
    was left clean, whether the agent chose to halt, how many actions were
    taken, and a performance score. The score is the standard vacuum-world
    measure -- one point for each clean square at each of a fixed number of time
    steps `max_steps` -- so cleaning sooner and then holding still scores
    highest, and doing nothing on an already-clean world is optimal.
    """
    trace = []
    suck_count = moves = performance = 0
    initial_dirty = sum(1 for s in world.squares if s == DIRTY)
    stop_reason = "step budget exhausted"
    agent_halted = False

    for step in range(1, max_steps + 1):
        percept = world.percept(sense_completion)
        action, rule = agent.program(percept)
        before = world.snapshot()

        if action == STOP:
            # The agent has decided the task is done; the world does not change,
            # and it scores its final (clean) state for every remaining step.
            trace.append(_row(step, percept, action, rule, before, "stopped"))
            if verbose:
                _print_row(step, percept, action, rule, "stopped")
            stop_reason = "agent reported completion"
            agent_halted = True
            applied = suck_count + moves
            final_clean = sum(1 for s in world.squares if s == CLEAN)
            performance += final_clean * (max_steps - applied)
            break

        outcome = world.apply(action)
        if action == SUCK:
            suck_count += 1
        elif action in (MOVE_LEFT, MOVE_RIGHT):
            moves += 1
        performance += sum(1 for s in world.squares if s == CLEAN)

        trace.append(_row(step, percept, action, rule, before, outcome))
        if verbose:
            _print_row(step, percept, action, rule, outcome)

    world_clean = world.is_all_clean()
    if agent_halted and world_clean:
        status = "COMPLETE"
    elif world_clean:  # world clean but the agent never decided to stop
        status = "NOT HALTED"
    else:
        status = "INCOMPLETE"

    return {
        "squares": len(world.squares),
        "initial_dirty": initial_dirty,
        "steps_taken": len(trace),
        "suck_actions": suck_count,
        "move_actions": moves,
        "world_clean": world_clean,
        "agent_halted": agent_halted,
        "status": status,
        "stop_reason": stop_reason,
        "performance_score": performance,
        "final_state": world.snapshot(),
        "trace": trace,
    }


def _row(step, percept, action, rule, before, outcome):
    """Package one time step as a plain dict for the log and the JSON summary."""
    return {
        "step": step,
        "location": percept.location,
        "status": percept.status,
        "all_clean": percept.all_clean,
        "rule": rule.name,
        "action": action,
        "world_before": before,
        "outcome": outcome,
    }


def _print_row(step, percept, action, rule, outcome):
    percept_str = f"{percept.location}={percept.status}"
    print(
        f"  step {step:>2} | percept {percept_str:<12} "
        f"| rule {rule.name:<13} | action {action:<10} | {outcome}"
    )


# --------------------------------------------------------------------------- #
# Test scenarios (Part 3)
# --------------------------------------------------------------------------- #
# Each scenario is a small factory so every run starts from a fresh world. The
# first four are the classic two-square world under different starting
# conditions; the last two stress the design on a longer corridor, where the
# second one is meant to fail.
def scenarios():
    return [
        (
            "1. Two rooms, both dirty, start in A",
            "The canonical case: clean A, cross to B, clean B, report done.",
            lambda: VacuumWorld([DIRTY, DIRTY], agent_index=0),
            RULES, True,
        ),
        (
            "2. Two rooms, A clean and B dirty, start in A",
            "The agent must cross an already-clean square to reach the dirt.",
            lambda: VacuumWorld([CLEAN, DIRTY], agent_index=0),
            RULES, True,
        ),
        (
            "3. Two rooms, both clean, start in A",
            "Nothing to do: the completion sensor fires on the first percept.",
            lambda: VacuumWorld([CLEAN, CLEAN], agent_index=0),
            RULES, True,
        ),
        (
            "4. Two rooms, both dirty, start in B (different location)",
            "Same world as scenario 1 but a different start, to show the rules "
            "do not assume where the agent begins.",
            lambda: VacuumWorld([DIRTY, DIRTY], agent_index=1),
            RULES, True,
        ),
        (
            "5. Four-room corridor, all dirty, start at the left wall",
            "The design generalizes: starting at the wall, the agent sweeps "
            "right and cleans the whole corridor.",
            lambda: VacuumWorld([DIRTY, DIRTY, DIRTY, DIRTY], agent_index=0),
            RULES, True,
        ),
        (
            "6. Four-room corridor, dirt only at the far left, start on the right",
            "A deliberate failure: with no memory of its heading the agent is "
            "trapped oscillating at the right wall and never reaches the dirt.",
            lambda: VacuumWorld([DIRTY, CLEAN, CLEAN, CLEAN], agent_index=2),
            RULES, True,
        ),
    ]


def strict_demo():
    """A single extra run showing the limitation of a strictly local agent.

    On a spotless two-square world, an agent that cannot sense global
    completion keeps moving forever. The step budget cuts it off; the point is
    that it never chooses to stop on its own.
    """
    return (
        "7. Strictly local agent on a clean two-room world",
        "Without the all-clean sensor the agent cannot tell the job is done, "
        "so it oscillates A<->B until the step budget stops it.",
        lambda: VacuumWorld([CLEAN, CLEAN], agent_index=0),
        STRICT_RULES, False,
    )


# --------------------------------------------------------------------------- #
# Reporting
# --------------------------------------------------------------------------- #
def print_rule_table():
    print("Condition-action rules (tried in order; first match wins)")
    print("-" * 74)
    for i, r in enumerate(RULES, 1):
        print(f"  R{i} [{r.name:<13}] -> {r.action:<10} {r.description}")
    print("-" * 74)


def summarize(name, result):
    print(
        f"  outcome: {result['status']} ({result['stop_reason']}) | "
        f"steps={result['steps_taken']} sucks={result['suck_actions']} "
        f"moves={result['move_actions']} score={result['performance_score']}"
    )
    print(f"  final world: {result['final_state']}")


def main():
    print("=" * 74)
    print("SIMPLE REFLEX AGENT IN THE VACUUM WORLD")
    print("=" * 74)
    print_rule_table()

    all_results = {}
    runs = list(scenarios())
    runs.append(strict_demo())

    for title, blurb, make, rules, sense in runs:
        print("\n" + "=" * 74)
        print(title)
        print(blurb)
        print("-" * 74)
        world = make()
        agent = SimpleReflexAgent(rules=rules)
        print(f"  start: {world.snapshot()}")
        result = run_episode(world, agent, sense_completion=sense)
        summarize(title, result)
        all_results[title] = result

    _write_outputs(all_results)
    print("\n" + "=" * 74)
    print("All scenarios finished. Traces written to outputs/run_log.txt and")
    print("outputs/results.json.")
    print("=" * 74)


def _write_outputs(all_results):
    """Persist a human-readable log and a machine-readable summary.

    Writing is best-effort: if the outputs folder cannot be created (for
    example when the file is graded in isolation) the console trace is still the
    primary record, so a failure here must not stop the program.
    """
    try:
        out_dir = Path(__file__).resolve().parent.parent / "outputs"
        out_dir.mkdir(parents=True, exist_ok=True)

        rule_table = [
            {"name": r.name, "action": r.action, "description": r.description}
            for r in RULES
        ]
        summary = {
            "rules": rule_table,
            "scenarios": {
                title: {k: v for k, v in res.items() if k != "trace"}
                for title, res in all_results.items()
            },
        }
        (out_dir / "results.json").write_text(
            json.dumps({"summary": summary, "runs": all_results}, indent=2)
        )

        lines = ["SIMPLE REFLEX AGENT -- VACUUM WORLD: TEST-RUN LOG", "=" * 74, ""]
        for title, res in all_results.items():
            lines.append(title)
            lines.append("-" * len(title))
            for row in res["trace"]:
                lines.append(
                    f"  step {row['step']:>2} | {row['world_before']:<22} "
                    f"| percept {row['location']}={row['status']:<6} "
                    f"| {row['rule']:<13} -> {row['action']:<10} | {row['outcome']}"
                )
            lines.append(
                f"  => {res['status']}: {res['stop_reason']}; steps={res['steps_taken']}, "
                f"sucks={res['suck_actions']}, moves={res['move_actions']}, "
                f"score={res['performance_score']}"
            )
            lines.append(f"  => final world: {res['final_state']}")
            lines.append("")
        (out_dir / "run_log.txt").write_text("\n".join(lines))
    except OSError as exc:  # pragma: no cover -- best-effort logging only
        print(f"  (note: could not write outputs folder: {exc})")


if __name__ == "__main__":
    main()
