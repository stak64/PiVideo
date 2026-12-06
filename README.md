9 core algorithms implemented across 14 different C++ files, including optimization variants of the same method. Compiled, tested, and graphed with separate Python file.

All hand-coded except for pi_benchmark.py (matplotlib was too hard - still manually verified).

Benchmkar methodology:
1. Each digit input is timed three times; median is used
2. Correct digits checked against mpmath's pi computation
3. Graph shows best observed precision in 1 second; each curve is vertically extended to the 1-second budget, which is not necessarily additional runtime.

Reproduce the benchmark using python Benchmark/pi_benchmark.py from project root.

Dependencies: (for C++ files) C++17, GMP & (for benchmark) Python, Matplotlib, mpmath.