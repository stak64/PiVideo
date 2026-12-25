9 core algorithms were implemented across 14 different C++ files, including optimization variants of the same method. They were compiled, tested, and graphed with separate Python file.

Benchmark methodology:
1. Each digit input was timed three times, and the median was used
2. Correct digits checked were against mpmath's pi computation
3. Graph shows best observed precision in 1 second, meaning each curve is vertically extended to the 1-second budget from their endpoint (shouldn't be much of a difference though).

Reproduce the benchmark using python Benchmark/pi_benchmark.py from project root.

Dependencies: (for C++ files) C++17, GMP & (for benchmark) Python, Matplotlib, mpmath.

Run in the following environment:
- CPU: Intel i7-12700F
- RAM: 8GB
- OS: Windows 11
- Graphics Card: RTX 3060 (12GB)

Have fun! -DY (Steakmath)
