"""Figures for the report: the environment, the rules, the traces, the scores.

Pure matplotlib, clean APA-friendly styling matched to the earlier projects
(150 dpi, no top/right spines, subtle grid). Everything is drawn from the same
`simple_reflex_agent` module the report is written about, so the figures cannot
drift from the code: run the scenarios, then plot exactly what happened.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

import simple_reflex_agent as sra

plt.rcParams.update({
    "figure.dpi": 150, "savefig.dpi": 150, "font.size": 10,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.alpha": 0.25, "grid.linewidth": 0.5,
})

INK = "#1b2a41"
DIRT = "#b5651d"          # a dirty square
FRESH = "#2c6fbb"         # a clean square
AGENT = "#c0392b"         # the agent
ACCENT = "#4d9078"
WARN = "#e0a458"
FIG_DIR = Path(__file__).resolve().parent.parent / "figures"


def _panel(ax, letter, title):
    ax.set_title(f"{letter}. {title}", loc="left", fontweight="bold", fontsize=10)


def _run_all():
    """Run every scenario silently and return (title, blurb, result) tuples."""
    out = []
    runs = list(sra.scenarios()) + [sra.strict_demo()]
    for title, blurb, make, rules, sense in runs:
        world = make()
        agent = sra.SimpleReflexAgent(rules=rules)
        result = sra.run_episode(world, agent, sense_completion=sense, verbose=False)
        out.append((title, blurb, result))
    return out


# ============================================ fig 1: the environment and its loop
def fig_environment(path):
    fig, axes = plt.subplots(1, 2, figsize=(11.6, 4.2))

    # -- Panel A: the two-square vacuum world -------------------------------- #
    ax = axes[0]
    ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis("off")
    ax.grid(False)
    for idx, (label, dirty) in enumerate([("A", True), ("B", False)]):
        x = 1.2 + idx * 4.2
        ax.add_patch(Rectangle((x, 1.6), 3.4, 2.8, facecolor="#f4f1ea",
                               edgecolor=INK, linewidth=1.6))
        ax.text(x + 1.7, 4.05, f"Room {label}", ha="center", fontsize=12,
                fontweight="bold", color=INK)
        if dirty:
            ax.add_patch(Rectangle((x + 0.4, 1.95), 2.6, 1.0, facecolor=DIRT,
                                   alpha=0.32, hatch="xxx", edgecolor=DIRT))
            ax.text(x + 1.7, 2.45, "Dirty", ha="center", fontsize=10, color=DIRT)
        else:
            ax.text(x + 1.7, 2.45, "Clean", ha="center", fontsize=10, color=FRESH)
    # the agent, sitting in Room A
    ax.add_patch(FancyBboxPatch((1.9, 3.0), 2.0, 0.8, boxstyle="round,pad=0.06",
                                facecolor=AGENT, edgecolor="white", linewidth=1.2))
    ax.text(2.9, 3.4, "agent", ha="center", va="center", color="white",
            fontsize=10, fontweight="bold")
    # movement between rooms: the top arrow points right (MoveRight), the
    # bottom arrow points left (MoveLeft), each labeled on its own side.
    ax.annotate("", xy=(6.0, 5.40), xytext=(3.9, 5.40),
                arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.5))
    ax.text(4.95, 5.60, "MoveRight", ha="center", fontsize=8.5, color=INK)
    ax.annotate("", xy=(3.9, 4.95), xytext=(6.0, 4.95),
                arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.5))
    ax.text(4.95, 4.60, "MoveLeft", ha="center", fontsize=8.5, color=INK)
    ax.annotate("Suck", xy=(2.9, 2.7), xytext=(2.9, 3.0),
                ha="center", fontsize=8.5, color=ACCENT,
                arrowprops=dict(arrowstyle="-|>", color=ACCENT, lw=1.5))
    _panel(ax, "A", "The vacuum world: two rooms, one agent")

    # -- Panel B: the sense-think-act cycle ---------------------------------- #
    ax = axes[1]
    ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis("off")
    ax.grid(False)
    boxes = {
        "env": (5.0, 5.0, "Environment\n(rooms + dirt)", "#e8edf3"),
        "agent": (5.0, 1.0, "Simple reflex agent\n(match rules)", "#f6e7e4"),
    }
    for key, (x, y, text, fc) in boxes.items():
        ax.add_patch(FancyBboxPatch((x - 2.0, y - 0.7), 4.0, 1.4,
                                    boxstyle="round,pad=0.08", facecolor=fc,
                                    edgecolor=INK, linewidth=1.4))
        ax.text(x, y, text, ha="center", va="center", fontsize=10, color=INK)
    # percept down the left, action up the right
    ax.add_patch(FancyArrowPatch((3.4, 4.5), (3.4, 1.5),
                 arrowstyle="-|>", mutation_scale=16, color=FRESH, lw=1.8))
    ax.text(2.0, 3.0, "percept\n(location, status,\n walls, all_clean)",
            ha="center", va="center", fontsize=8.5, color=FRESH)
    ax.add_patch(FancyArrowPatch((6.6, 1.5), (6.6, 4.5),
                 arrowstyle="-|>", mutation_scale=16, color=AGENT, lw=1.8))
    ax.text(8.0, 3.0, "action\n(Suck / Move /\n Stop)",
            ha="center", va="center", fontsize=8.5, color=AGENT)
    _panel(ax, "B", "One time step: percept in, action out, no memory")

    fig.tight_layout()
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)


# ============================================ fig 2: the condition-action rules
def fig_rules(path):
    fig, axes = plt.subplots(1, 2, figsize=(11.6, 4.0))

    # -- Panel A: the rule table -------------------------------------------- #
    ax = axes[0]
    ax.axis("off"); ax.grid(False)
    ax.set_xlim(0, 10); ax.set_ylim(0, 10)
    ax.text(0.2, 9.4, "If the current percept is...", fontsize=10,
            fontweight="bold", color=INK)
    ax.text(6.7, 9.4, "then act:", fontsize=10, fontweight="bold", color=INK)
    rows = [
        ("R1", "every square is clean", "Stop", FRESH),
        ("R2", "this square is dirty", "Suck", DIRT),
        ("R3", "this square is clean,\n     a square lies to the right", "MoveRight", INK),
        ("R4", "this square is clean,\n     this is the rightmost square", "MoveLeft", INK),
    ]
    y = 8.4
    for tag, cond, act, col in rows:
        ax.text(0.2, y, f"{tag}", fontsize=10, fontweight="bold", color=col)
        ax.text(1.1, y, cond, fontsize=9.5, color=INK, va="top")
        ax.annotate("", xy=(6.5, y), xytext=(5.9, y),
                    arrowprops=dict(arrowstyle="-|>", color=col, lw=1.4))
        ax.text(6.7, y, act, fontsize=10, color=col, fontweight="bold", va="top")
        y -= 2.0
    ax.text(0.2, 0.2, "Rules are tried top to bottom; the first match wins.",
            fontsize=8.5, style="italic", color="#5f6b7a")
    _panel(ax, "A", "Condition-action rule table")

    # -- Panel B: the decision flow ----------------------------------------- #
    ax = axes[1]
    ax.axis("off"); ax.grid(False)
    ax.set_xlim(0, 10); ax.set_ylim(0, 10)

    def node(x, y, text, fc):
        ax.add_patch(FancyBboxPatch((x - 1.6, y - 0.45), 3.2, 0.9,
                                    boxstyle="round,pad=0.06", facecolor=fc,
                                    edgecolor=INK, linewidth=1.2))
        ax.text(x, y, text, ha="center", va="center", fontsize=9, color=INK)

    node(5.0, 9.2, "Read percept", "#e8edf3")
    node(5.0, 7.1, "all squares clean?", "#eef3ee")
    node(5.0, 5.0, "this square dirty?", "#eef3ee")
    node(5.0, 2.9, "space to the right?", "#eef3ee")
    for (x, y, text, col) in [(8.7, 7.1, "Stop", FRESH),
                              (8.7, 5.0, "Suck", DIRT),
                              (8.7, 2.9, "MoveRight", INK),
                              (5.0, 0.8, "MoveLeft", INK)]:
        ax.text(x, y, text, ha="center", va="center", fontsize=9.5,
                fontweight="bold", color=col)
    arrows = [((5.0, 8.75), (5.0, 7.55)), ((5.0, 6.65), (5.0, 5.45)),
              ((5.0, 4.55), (5.0, 3.35)), ((5.0, 2.45), (5.0, 1.05)),
              ((6.6, 7.1), (7.9, 7.1)), ((6.6, 5.0), (7.9, 5.0)),
              ((6.6, 2.9), (7.9, 2.9))]
    for (x0, y0), (x1, y1) in arrows:
        ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                    arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.3))
    for y in (7.1, 5.0, 2.9):
        ax.text(7.2, y + 0.28, "yes", fontsize=8, color=ACCENT)
    for y in (6.1, 4.0, 1.9):
        ax.text(5.15, y, "no", fontsize=8, color="#5f6b7a")
    _panel(ax, "B", "The same rules as a decision cascade")

    fig.tight_layout()
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)


# ============================================ fig 3: the test-run traces
def fig_traces(path, results):
    fig, axes = plt.subplots(2, 3, figsize=(12.4, 6.2))
    letters = "ABCDEF"
    for ax, letter, (title, _blurb, res) in zip(axes.flat, letters, results[:6]):
        trace = res["trace"]
        cap = 12                                       # keep long oscillations legible
        shown = trace[:cap]
        n_sq = res["squares"]
        labels = [chr(ord("A") + i) for i in range(n_sq)]
        # reconstruct cleanliness and agent position from world_before snapshots
        for t, row in enumerate(shown):
            before = row["world_before"]
            for i, lab in enumerate(labels):
                dirty = f"[{lab}:*]" in before
                agent_here = f">[{lab}:" in before
                ax.add_patch(Rectangle((t, i), 1, 1,
                             facecolor=(DIRT if dirty else "#dce6f2"),
                             edgecolor="white", linewidth=1.0,
                             alpha=0.85 if dirty else 1.0))
                if agent_here:
                    ax.plot(t + 0.5, i + 0.5, "o", color=AGENT, markersize=8,
                            markeredgecolor="white", markeredgewidth=1.0)
        ax.set_xlim(0, min(len(trace), cap)); ax.set_ylim(0, n_sq)
        ax.set_yticks([i + 0.5 for i in range(n_sq)])
        ax.set_yticklabels(labels, fontsize=8)
        ax.set_xticks([]); ax.grid(False); ax.invert_yaxis()
        tag = res["status"]
        short = title.split(".", 1)[1].strip()
        short = (short[:34] + "...") if len(short) > 37 else short
        _panel(ax, letter, short)
        step_word = "step" if res["steps_taken"] == 1 else "steps"
        note = f"{tag} - {res['steps_taken']} {step_word}"
        if len(trace) > cap:
            note += f" (first {cap} shown)"
        ax.set_xlabel(note, fontsize=8, color="#5f6b7a")
    fig.suptitle("Agent position (red) and dirt (brown) at each time step",
                 fontsize=11, fontweight="bold", color=INK, y=1.01)
    fig.tight_layout()
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)


# ============================================ fig 4: the performance summary
def fig_performance(path, results):
    six = results[:6]
    names = [f"S{i+1}" for i in range(len(six))]
    sucks = [r["suck_actions"] for _, _, r in six]
    moves = [r["move_actions"] for _, _, r in six]
    scores = [r["performance_score"] for _, _, r in six]
    done = [r["status"] == "COMPLETE" for _, _, r in six]

    fig, axes = plt.subplots(1, 2, figsize=(11.6, 4.0))

    ax = axes[0]
    x = range(len(six))
    ax.bar(x, sucks, color=DIRT, label="Suck actions", edgecolor="white")
    ax.bar(x, moves, bottom=sucks, color=FRESH, label="Move actions",
           edgecolor="white")
    for xi, (s, m) in enumerate(zip(sucks, moves)):
        ax.text(xi, s + m + 0.6, str(s + m), ha="center", fontsize=8.5, color=INK)
    ax.set_xticks(list(x)); ax.set_xticklabels(names)
    ax.set_ylabel("Actions taken")
    ax.set_ylim(0, max(s + m for s, m in zip(sucks, moves)) * 1.18)
    ax.legend(frameon=False, fontsize=8.5, loc="upper left")
    _panel(ax, "A", "Work done per scenario")

    ax = axes[1]
    colors = [ACCENT if d else WARN for d in done]
    ax.bar(x, scores, color=colors, edgecolor="white")
    for xi, (sc, d) in enumerate(zip(scores, done)):
        ax.text(xi, sc + 3, "done" if d else "stuck", ha="center",
                fontsize=8, color=(ACCENT if d else WARN))
    ax.set_xticks(list(x)); ax.set_xticklabels(names)
    ax.set_ylabel("Performance score (clean-square-steps)")
    ax.set_ylim(0, max(scores) * 1.18)
    _panel(ax, "B", "Score over a 40-step horizon")

    fig.tight_layout()
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)


def main():
    FIG_DIR.mkdir(exist_ok=True)
    results = _run_all()
    fig_environment(FIG_DIR / "fig01_environment.png")
    fig_rules(FIG_DIR / "fig02_rules.png")
    fig_traces(FIG_DIR / "fig03_traces.png", results)
    fig_performance(FIG_DIR / "fig04_performance.png", results)
    print(f"Wrote 4 figures to {FIG_DIR}")


if __name__ == "__main__":
    main()
