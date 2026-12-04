"""Figures from the model comparison table."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from src import config


def gap_chart(comp):
    labels = ["Race only", "+ Income", "+ DTI, LTV,\nloan size, type", "+ Race x\nincome"]
    fig, ax = plt.subplots(figsize=(8, 4.2), dpi=200)
    for col, name, color in [("black_white_gap", "Black and White", "#b2402c"),
                             ("hispanic_white_gap", "Hispanic and White", "#e0913a")]:
        ax.plot(labels, comp[col], marker="o", lw=2.2, color=color, label=name)
        for x, y in zip(labels, comp[col]):
            ax.annotate(f"{y:.1f}", (x, y), textcoords="offset points", xytext=(0, 8),
                        ha="center", fontsize=9, color=color)
    ax.set_ylim(0, max(comp["black_white_gap"]) + 2.5)
    ax.set_ylabel("Approval gap to White applicants\n(percentage points)")
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False)
    plt.tight_layout()
    plt.savefig(config.FIGURES / "gap_by_model.png")


def adjusted_chart(comp):
    raw = comp.iloc[0]
    adj = comp.iloc[2]
    races = config.RACE_ORDER[::-1]
    fig, ax = plt.subplots(figsize=(8, 3.8), dpi=200)
    for i, race in enumerate(races):
        ax.plot([raw[race], adj[race]], [i, i], color="#bbb", lw=2, zorder=1)
    ax.scatter([raw[r] for r in races], range(len(races)), color="#999",
               label="Raw (model 1)", zorder=2)
    ax.scatter([adj[r] for r in races], range(len(races)), color="#1f456e",
               label="Adjusted (model 3)", zorder=3)
    ax.set_yticks(range(len(races)))
    ax.set_yticklabels(races)
    ax.set_xlabel("Approval rate (%)")
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, 1.15), ncol=2)
    plt.tight_layout()
    plt.savefig(config.FIGURES / "adjusted_approval_by_race.png")


if __name__ == "__main__":
    comp = pd.read_csv(config.TABLES / "model_comparison.csv")
    gap_chart(comp)
    adjusted_chart(comp)
    print("Saved: outputs/figures/gap_by_model.png, outputs/figures/adjusted_approval_by_race.png")
