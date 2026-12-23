from pathlib import Path
import re
import statistics
import subprocess

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator, StrMethodFormatter
from mpmath import mp

HERE = Path(__file__).resolve().parent
CODE = HERE.parent
BIN = HERE / "bin"
GRAPHS = HERE / "graphs"
BIN.mkdir(exist_ok=True)
GRAPHS.mkdir(exist_ok=True)

# Filename, graph label, sample-based input, initial input
ALGORITHMS = [
    ("archimedes", "Archimedes", False, 10),
    ("newton_no_recursion_0to1", "Newton (quarter circle)", False, 1),
    ("newton_no_recursion", "Newton (direct terms)", False, 10),
    ("newton", "Newton (recurrence)", False, 10),
    ("leibniz", "Leibniz", True, 1000),
    ("euler", "Euler", False, 10),
    ("machin", "Machin", False, 10),
    ("euler_machin", "Euler + Machin", False, 10),
    ("monte_carlo", "Monte Carlo", True, 1000),
    ("monte_carlo_stratified_sample", "Stratified Monte Carlo", True, 1000),
    ("ramanujan", "Ramanujan", False, 10),
    ("gauss_legendre", "Gauss-Legendre", False, 10),
    ("chudnovsky", "Chudnovsky", False, 10),
    ("chudnovsky_binary_splitting", "Chudnovsky + binary splitting", False, 10),
]

REPEATS = 3
TIME_LIMIT = 1.0
TIMEOUT = 60
GROWTH_FACTOR = 1.035
REFINE_STEPS = 20
MAX_DIGITS = 5_000_000
MAX_SAMPLES = 2_000_000_000

COLORS = [
    "#d62728", "#1f77b4", "#2ca02c", "#9467bd",
    "#ff7f0e", "#000000", "#17becf", "#8c564b",
]


def compile_cpp(name):
    source = CODE / f"{name}.cpp"
    executable = BIN / f"{name}.exe"

    command = [
        "g++", "-std=c++17", "-O3", "-march=native",
        str(source), "-o", str(executable), "-lgmpxx", "-lgmp",
    ]

    print(f"Compiling {source.name} ...", flush=True)

    result = subprocess.run(
        command, capture_output=True, text=True
    )

    if result.returncode:
        raise RuntimeError(
            f"Compilation failed for {source.name}:\n{result.stderr}"
        )


def run_cpp(name, amount, timeout=TIMEOUT):
    try:
        result = subprocess.run(
            [str(BIN / f"{name}.exe"), str(amount)],
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        return None

    if result.returncode:
        raise RuntimeError(
            f"{name}.exe failed at {amount}:\n{result.stderr}"
        )

    match = re.search(r"Seconds:\s*([\d.eE+-]+)", result.stderr)
    output = result.stdout.strip().splitlines()

    if match is None or not output:
        raise RuntimeError(
            f"Missing timing or pi output from {name}.exe"
        )

    return float(match.group(1)), output[0].strip()


def benchmark(name, samples, start):
    measured = {}
    maximum = MAX_SAMPLES if samples else MAX_DIGITS

    def test(amount):
        if amount not in measured:
            runs = []

            # Repeat each measurement and use the median runtime.
            for _ in range(REPEATS):
                result = run_cpp(name, amount)

                if result is None:
                    return None

                runs.append(result)

            measured[amount] = (
                statistics.median(t for t, _ in runs),
                runs[-1][1]
            )

        return measured[amount][0]

    lower = None
    upper = None
    amount = start

    # Gradually increase the input until one second is exceeded.
    while amount <= maximum:
        seconds = test(amount)

        if seconds is None or seconds > TIME_LIMIT:
            upper = amount
            break

        print(
            f"  input {amount:,}: {seconds:.5f} sec",
            flush=True
        )

        lower = amount
        amount = max(amount + 1, int(amount * GROWTH_FACTOR))

    # Refine the one-second limit through binary search.
    if lower is not None and upper is not None:
        for _ in range(REFINE_STEPS):
            middle = (lower + upper) // 2

            if middle <= lower:
                break

            seconds = test(middle)

            if seconds is not None and seconds <= TIME_LIMIT:
                lower = middle
            else:
                upper = middle

    return measured


def matching_digits(value, reference):
    if not value.startswith("3."):
        return 0

    digits = 0

    for a, b in zip(value[2:], reference[2:]):
        if a != b:
            break
        digits += 1

    return digits


def make_frontier(measured, reference, monte_carlo=False):
    # Sort measurements by runtime and track the best accuracy.
    points = sorted(
        (seconds, matching_digits(output, reference))
        for seconds, output in measured.values()
        if seconds <= TIME_LIMIT
    )

    curve = []
    best = 0

    for seconds, digits in points:
        if digits > best:
            best = digits
            curve.append((digits, seconds))

    # Monte Carlo uses whole-digit thresholds.
    if monte_carlo and best:
        curve = [
            (
                digit,
                min(
                    seconds
                    for seconds, count in points
                    if count >= digit
                )
            )
            for digit in range(1, best + 1)
        ]

    # Extend to the one-second budget without claiming extra digits.
    if curve:
        curve.append((best, TIME_LIMIT))

    return curve, best


def save_graph(curves, number, filename):
    fig, ax = plt.subplots(figsize=(16, 9), dpi=120)

    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")

    # Reserve enough space for the larger legend and table.
    fig.subplots_adjust(
        left=0.105,
        right=0.575,
        bottom=0.145,
        top=0.94
    )

    max_digits = 5

    for i, (label, curve, best) in enumerate(curves):
        if not curve:
            continue

        x, y = zip(*curve)
        max_digits = max(max_digits, best)

        style = dict(
            color=COLORS[i % len(COLORS)],
            linewidth=5.5 if i == len(curves) - 1 else 4.5,
            alpha=1 if i == len(curves) - 1 else 0.90,
            label=label,
        )

        if label in ("Monte Carlo", "Stratified Monte Carlo"):
            ax.step(x, y, where="post", **style)
        else:
            ax.plot(x, y, **style)

    # Axis limits and tick marks.
    ax.set_xlim(1, max(5, max_digits * 1.05))
    ax.set_ylim(0, 1.00)

    if max_digits <= 12:
        ax.set_xticks(range(1, max(5, max_digits) + 1))
    else:
        ax.xaxis.set_major_locator(
            MaxNLocator(nbins=4, integer=True)
        )

        other_ticks = [
            t for t in ax.get_xticks()
            if 1 < t <= ax.get_xlim()[1]
        ]

        ax.set_xticks([1] + other_ticks)

    ax.xaxis.set_major_formatter(
        StrMethodFormatter("{x:,.0f}")
    )

    y_ticks = [0, 0.2, 0.4, 0.6, 0.8, 1.0]
    ax.set_yticks(y_ticks)
    ax.set_yticklabels([f"{t:.2f}" for t in y_ticks])

    # Axis styling.
    ax.set_xlabel(
        "Correct digits of pi",
        fontsize=30,
        labelpad=14
    )

    ax.set_ylabel(
        "Time (sec)",
        fontsize=30,
        labelpad=12
    )

    ax.tick_params(
        labelsize=23,
        width=2.2,
        length=7,
        pad=7
    )

    ax.grid(
        color="#B7BDC5",
        linewidth=1.1,
        alpha=0.60
    )

    ax.set_axisbelow(True)

    ax.spines["left"].set_linewidth(2.5)
    ax.spines["bottom"].set_linewidth(2.5)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    # Legend.
    handles, labels = ax.get_legend_handles_labels()

    legend = fig.legend(
        handles,
        labels,
        loc="upper left",
        bbox_to_anchor=(0.61, 0.965),
        fontsize=18,
        frameon=False,
        borderaxespad=0,
        labelspacing=0.12,
        handlelength=1.6,
        handletextpad=0.5
    )

    fig.canvas.draw()

    bottom_of_legend = legend.get_window_extent(
        renderer=fig.canvas.get_renderer()
    ).transformed(fig.transFigure.inverted()).y0

    # Results table below the legend.
    rows = [["Method", "Digits"]] + [
        [label, f"{best:,}"]
        for label, _, best in curves
    ]

    table_top = bottom_of_legend - 0.022

    table_height = min(
        0.036 * len(rows),
        table_top - 0.035
    )

    table_ax = fig.add_axes([
        0.61,
        table_top - table_height,
        0.38,
        table_height
    ])

    table_ax.axis("off")

    table = table_ax.table(
        cellText=rows,
        colWidths=[0.74, 0.26],
        cellLoc="left",
        bbox=[0, 0, 1, 1]
    )

    table.auto_set_font_size(False)
    table.set_fontsize(18)

    for (r, c), cell in table.get_celld().items():
        cell.set_edgecolor("#E3E7EC")
        cell.set_linewidth(1.0)
        cell.PAD = 0.025

        if r == 0:
            cell.set_facecolor("#EAF0F6")
        elif r % 2 == 0:
            cell.set_facecolor("#F7F9FC")
        else:
            cell.set_facecolor("white")

        cell.get_text().set_ha(
            "right" if c == 1 else "left"
        )

        if r == 0 or r == len(rows) - 1:
            cell.get_text().set_weight("bold")

    fig.savefig(
        GRAPHS / f"graph_{number:02d}_{filename}.png",
        dpi=120
    )

    plt.close(fig)


def main():
    print(f"C++ files: {CODE}")
    print(f"Executables: {BIN}")
    print(f"Graphs: {GRAPHS}\n")

    # Prevent missing implementations from changing graph numbering.
    missing = [
        f"{name}.cpp"
        for name, _, _, _ in ALGORITHMS
        if not (CODE / f"{name}.cpp").exists()
    ]

    if missing:
        raise FileNotFoundError(
            "Missing C++ files: " + ", ".join(missing)
        )

    for name, _, _, _ in ALGORITHMS:
        compile_cpp(name)

    # Benchmark every implementation.
    results = []

    for name, label, samples, start in ALGORITHMS:
        print(f"\nBenchmarking {label} ...", flush=True)

        measured = benchmark(name, samples, start)

        if not measured:
            raise RuntimeError(
                f"No successful measurements for {name}"
            )

        results.append((name, label, measured))

    # Compute reference digits for verification.
    longest = max(
        len(value.partition(".")[2])
        for _, _, records in results
        for _, value in records.values()
    )

    print(
        f"\nComputing {longest + 49:,} reference digits ...",
        flush=True
    )

    mp.dps = longest + 50
    reference = str(mp.pi)

    # Generate cumulative graphs in the specified order.
    curves = []

    for number, (name, label, records) in enumerate(
        results, start=1
    ):
        curve, best = make_frontier(
            records,
            reference,
            name in (
                "monte_carlo",
                "monte_carlo_stratified_sample"
            )
        )

        curves.append((label, curve, best))

        save_graph(curves, number, name)

        print(
            f"Graph {number:02d}: {label}: "
            f"{best:,} matching digits under 1 second"
        )

    print(f"\nFinished. Graphs saved in: {GRAPHS}")


if __name__ == "__main__":
    main()