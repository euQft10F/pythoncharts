import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def imports():
    import textwrap

    import marimo as mo
    import matplotlib.pyplot as plt
    import numpy as np

    return mo, np, plt, textwrap


@app.cell(hide_code=True)
def intro(mo):
    mo.md("""
    # Index performance radar

    Year-to-date performance of 10 **hypothetical** indices on a circular barplot.
    Bar length is the *absolute* return, so gains and losses share one scale.
    Colour and the signed label give the direction.
    """)


@app.cell
def data():
    # Hypothetical year-to-date returns, in percent
    performance = {
        "Nordic Tech 50": 24.6,
        "Pacific Robotics": 19.3,
        "Global Health Leaders": 14.8,
        "Alpine Dividend": 9.7,
        "Atlas Infrastructure": 5.4,
        "Metro Real Estate": -4.2,
        "Consumer Pulse": -8.1,
        "Deep Blue Shipping": -12.5,
        "Lithium & Metals": -17.9,
        "Solar Frontier": -22.3,
    }
    return (performance,)


@app.cell
def chart(np, performance, plt, textwrap):
    def plot_radar(returns):
        """Circular barplot of returns, best to worst, clockwise from 12 o'clock."""
        green, red, ink, muted = "#00a36c", "#b71c1c", "#1f1f1f", "#6b6b6b"

        names, values = zip(*sorted(returns.items(), key=lambda item: -item[1]))
        heights = np.abs(values)
        colors = [green if v >= 0 else red for v in values]

        step = 2 * np.pi / len(values)
        angles = (np.arange(len(values)) + 0.5) * step
        ring_step = 5
        r_max = ring_step * np.ceil((heights.max() + 3) / ring_step)
        hole = 0.35 * r_max

        with plt.rc_context({"font.family": ["Bell MT", "DejaVu Serif"], "text.color": ink}):
            fig = plt.figure(figsize=(9, 11), dpi=200, facecolor="white")
            ax = fig.add_axes((0.16, 0.17, 0.68, 0.64), projection="polar")
            ax.set_theta_zero_location("N")
            ax.set_theta_direction(-1)
            ax.set_ylim(-hole, r_max)
            ax.set_axis_off()

            # Reference rings, labelled in the gap at 12 o'clock
            circle = np.linspace(0, 2 * np.pi, 361)
            for ring in np.arange(0, r_max + 1, ring_step):
                ax.plot(circle, np.full_like(circle, ring), color="#efefef", lw=0.6, zorder=1)
                if ring:
                    ax.text(0, ring, f"{ring:.0f}%", ha="center", va="center", fontsize=9,
                            color=muted, zorder=5,
                            bbox={"facecolor": "white", "edgecolor": "none", "pad": 1})

            # Dashed guide from the centre ring to each index name
            ax.vlines(angles, 0, r_max, color=ink, lw=0.8, ls=(0, (4, 4)), alpha=0.35, zorder=2)

            ax.bar(angles, heights, width=step * 0.82, color=colors,
                   edgecolor="white", linewidth=1.5, zorder=3)

            for angle, name, value, height in zip(angles, names, values, heights):
                # Signed value just beyond the bar tip
                ax.text(angle, height + 2.2, f"{value:+.1f}%".replace("-", "\u2212"),
                        ha="center", va="center", fontsize=11, fontweight="bold", zorder=6,
                        bbox={"boxstyle": "round,pad=0.2", "facecolor": "white", "edgecolor": "none"})

                # Index name outside the outer ring, aligned away from the circle
                side = np.sin(angle)
                ha = "left" if side > 0.2 else "right" if side < -0.2 else "center"
                ax.text(angle, r_max * 1.09, textwrap.fill(name, 14, break_long_words=False),
                        ha=ha, va="center", fontsize=13)

            ax.text(0, -hole, "YTD\n2026", ha="center", va="center", fontsize=14, color=muted)

            fig.text(0.06, 0.945, "Winners and Losers", fontsize=26, fontweight="bold")
            fig.text(0.06, 0.885,
                     "Year-to-date performance of ten hypothetical indices.\n"
                     "Bar length shows the size of the move, colour shows its direction.",
                     fontsize=13, linespacing=1.6)
            fig.text(0.5, 0.085, "Illustrative data only \u2014 not real market figures.",
                     ha="center", fontsize=10, color=muted)
        return fig


    fig = plot_radar(performance)
    fig


@app.cell
def chart_minimal(np, performance, plt):
    def plot_radar_minimal(returns):
        """Same barplot without axis, rings or guides; each bar carries its own label."""
        green, red, ink, muted = "#00a36c", "#b71c1c", "#1f1f1f", "#6b6b6b"

        names, values = zip(*sorted(returns.items(), key=lambda item: -item[1]))
        heights = np.abs(values)
        colors = [green if v >= 0 else red for v in values]

        step = 2 * np.pi / len(values)
        angles = (np.arange(len(values)) + 0.5) * step
        r_max = heights.max()
        hole = 0.35 * r_max

        with plt.rc_context({"font.family": ["Bell MT", "DejaVu Serif"], "text.color": ink}):
            fig = plt.figure(figsize=(9, 7.4), dpi=200, facecolor="white")
            ax = fig.add_axes((0.18, -0.08, 0.64, 0.778), projection="polar")
            ax.set_theta_zero_location("N")
            ax.set_theta_direction(-1)
            ax.set_ylim(-hole, r_max)
            ax.set_axis_off()

            ax.bar(angles, heights, width=step * 0.82, color=colors,
                   edgecolor="white", linewidth=1.5)

            for angle, name, value, height in zip(angles, names, values, heights):
                # Two-line label just past the bar tip: name on top, figure below
                side = np.sin(angle)
                ha = "left" if side > 0.2 else "right" if side < -0.2 else "center"
                lift = np.cos(angle)
                # Drop the lowest labels further so they clear their neighbours
                offset = (10 * side, 24 * lift - (8 if lift < -0.8 else 0))
                for text, va, size, weight in [
                    (name, "bottom", 13, "normal"),
                    (f"{value:+.1f}%".replace("-", "\u2212"), "top", 12, "bold"),
                ]:
                    ax.annotate(text, xy=(angle, height), xytext=offset,
                                textcoords="offset points", ha=ha, va=va,
                                fontsize=size, fontweight=weight, annotation_clip=False)

            ax.text(0, -hole, "YTD\n2026", ha="center", va="center", fontsize=14, color=muted)

            fig.text(0.06, 0.915, "Winners and Losers", fontsize=26, fontweight="bold")
            fig.text(0.06, 0.825,
                     "Year-to-date performance of ten hypothetical indices.\n"
                     "Bar length shows the size of the move, colour shows its direction.",
                     fontsize=13, linespacing=1.6)
            fig.text(0.5, 0.03, "Illustrative data only \u2014 not real market figures.",
                     ha="center", fontsize=10, color=muted)
        return fig


    fig_minimal = plot_radar_minimal(performance)
    fig_minimal


@app.cell(hide_code=True)
def table(mo, performance):
    mo.ui.table(
        [{"Index": name, "YTD return (%)": value} for name, value in performance.items()],
        selection=None,
    )


if __name__ == "__main__":
    app.run()
