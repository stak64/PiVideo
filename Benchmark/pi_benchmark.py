from pathlib import Path
import re
import statistics
import subprocess

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpmath import mp

# PiVideo contains the C++ files; Benchmark contains this script.
HERE = Path(__file__).resolve().parent
CODE = HERE.parent
BIN = HERE / "bin"
GRAPHS = HERE / "graphs"
BIN.mkdir(exist_ok=True)
GRAPHS.mkdir(exist_ok=True)

# Filename, graph label, sample-based input, initial input.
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
GROWTH_FACTOR = 1.035  # More input sizes for smoother curves
REFINE_STEPS = 20  # More measurements near the one-second limit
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

    try:
        result = subprocess.run(
            command, capture_output=True, text=True
        )
    except FileNotFoundError as error:
        raise RuntimeError(
            "g++ not found. Use the terminal where your C++ compiler works."
        ) from error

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
            f"{name}.exe failed at {amount}:\n{result.stderr[:2000]}"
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

            # Repeat each measurement and use the median time.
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

    # Test increasingly large inputs until one second is exceeded.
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

    # Refine the one-second limit using binary search.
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
    # Sort measurements by runtime and track the best accuracy so far.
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

    if monte_carlo and best:
        # Plot every WHOLE-digit threshold using its earliest observed time.
        # An output matching 5 digits also meets the 1-, 2-, 3-, and 4-digit targets.
        curve = [
            (digit, min(seconds for seconds, count in points if count >= digit))
            for digit in range(1, best + 1)
        ]

    # Keep the endpoint at the one-second budget; the dense search makes
    # this extension tiny for methods that gain digits continuously.
    # This endpoint is not an additional timed measurement.
    if curve:
        curve.append((best, TIME_LIMIT))

    return curve, best


def save_graph(curves, number, filename):
    # 1920 x 1080 image for YouTube.
    fig, ax = plt.subplots(figsize=(16, 9), dpi=120)

    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")

    # Leave room on the right for the legend and results table.
    fig.subplots_adjust(
        left=0.09, right=0.70, bottom=0.13, top=0.95
    )

    max_digits = 5

    # Each new graph retains every previous algorithm.
    for i, (label, curve, best) in enumerate(curves):
        if not curve:
            continue

        x, y = zip(*curve)
        max_digits = max(max_digits, best)

        style = dict(
            color=COLORS[i % len(COLORS)],
            linewidth=4.5 if i == len(curves) - 1 else 3.5,
            alpha=1 if i == len(curves) - 1 else 0.90,
            label=label,
        )

        if label in ("Monte Carlo", "Stratified Monte Carlo"):
            ax.step(x, y, where="post", **style)
        else:
            ax.plot(x, y, **style)

    # Axes start at (1, 0.00) and end at y = 1.00.
    ax.set_xlim(1, max(5, max_digits * 1.05))

    # Show only integer digit counts on the small Monte Carlo graphs.
    if max_digits <= 12:
        ax.set_xticks(range(1, max(5, max_digits) + 1))
    else:
        other_ticks = [
            t for t in ax.get_xticks()
            if 1 < t <= ax.get_xlim()[1]
        ]
        ax.set_xticks([1] + other_ticks)

    ax.set_ylim(0, 1.00)
    ax.set_xlabel(
        "Correct digits of pi", fontsize=18, labelpad=12
    )
    ax.set_ylabel(
        "Time (sec)", fontsize=18, labelpad=12
    )

    y_ticks = [0, 0.2, 0.4, 0.6, 0.8, 1.0]
    ax.set_yticks(y_ticks)
    ax.set_yticklabels([f"{t:.2f}" for t in y_ticks])

    ax.tick_params(labelsize=13)
    ax.ticklabel_format(style="plain", axis="x")
    ax.grid(alpha=0.17)

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    # Place the legend in the right-hand column.
    handles, labels = ax.get_legend_handles_labels()

    legend = fig.legend(
        handles, labels,
        loc="upper left",
        bbox_to_anchor=(0.725, 0.96),
        fontsize=10.5,
        frameon=False,
        labelspacing=0.4,
        handlelength=2.5,
    )

    # Find the bottom of the legend so the table fits beneath it.
    fig.canvas.draw()

    bottom_of_legend = legend.get_window_extent(
        renderer=fig.canvas.get_renderer()
    ).transformed(fig.transFigure.inverted()).y0

    # The table gains one row with each new algorithm.
    rows = [["Method", "Digits"]] + [
        [label, f"{best:,}"]
        for label, _, best in curves
    ]

    table_height = 0.027 * len(rows)
    table_top = bottom_of_legend - 0.04

    table_ax = fig.add_axes([
        0.74,
        table_top - table_height,
        0.245,
        table_height
    ])
    table_ax.axis("off")

    table = table_ax.table(
        cellText=rows,
        colWidths=[0.76, 0.24],
        cellLoc="left",
        bbox=[0, 0, 1, 1],
    )

    table.auto_set_font_size(False)
    table.set_fontsize(9.5)

    for (r, c), cell in table.get_celld().items():
        cell.set_edgecolor("#E3E7EC")
        cell.set_linewidth(0.6)

        if r == 0:
            cell.set_facecolor("#EAF0F6")
        elif r % 2 == 0:
            cell.set_facecolor("#F7F9FC")
        else:
            cell.set_facecolor("white")

        cell.get_text().set_ha(
            "right" if c == 1 else "left"
        )

        # Emphasize the header and newest algorithm.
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

    available = [
        item for item in ALGORITHMS
        if (CODE / f"{item[0]}.cpp").exists()
    ]

    if not available:
        raise FileNotFoundError(
            f"No listed .cpp files found in {CODE}"
        )

    # Step 1: Compile every available C++ implementation.
    for name, _, _, _ in available:
        compile_cpp(name)

    # Step 2: Benchmark each implementation.
    results = []

    for name, label, samples, start in available:
        print(f"\nBenchmarking {label} ...", flush=True)

        measured = benchmark(name, samples, start)

        if not measured:
            raise RuntimeError(
                f"No successful measurements for {name}"
            )

        results.append((name, label, measured))

    # Step 3: Compute enough reference digits for every result.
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

    # Step 4: Save one cumulative graph per implementation.
    curves = []

    for number, (name, label, records) in enumerate(results, start=1):
        curve, best = make_frontier(
            records, reference, name in ("monte_carlo", "monte_carlo_stratified_sample")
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