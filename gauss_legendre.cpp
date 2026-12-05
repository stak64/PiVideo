#include <chrono>
#include <iomanip>
#include <iostream>
#include <gmpxx.h>
using namespace std;

// takes desired digits as input
int main(int argc, char* argv[]) {

    if (argc < 2) { return 1; }

    unsigned long long digits = stoull(argv[1]);
    auto start = chrono::steady_clock::now();

    mpf_set_default_prec(static_cast<unsigned long long>(digits * 3.322) + 300); // log_2(10) = 3.322, +300 for guard bits
    mpf_class tolerance("1e-" + to_string(digits));
    
    mpf_class arithmetic = 1; // a_0 = 1
    mpf_class geometric = 1 / sqrt(mpf_class(2)); // b_0 = 1/sqrt(2)
    mpf_class correction = mpf_class(1) / 4; // t_0 = 1/4
    mpf_class weight = 1; // p_0 = 1
    mpf_class pi = 0;
    mpf_class previous_pi = 0;

    while (true) { // skips approximation using the 0th step
        mpf_class next_arithmetic = (arithmetic + geometric) / 2; // a_{n+1} = (a_n + b_n) / 2
        mpf_class next_geometric = sqrt(arithmetic * geometric); // b_{n+1} = \sqrt(a_n * b_n)
        mpf_class change = arithmetic - next_arithmetic;
        correction -= weight * change * change; // t_{n+1} = t_n - p_n * (a_{n+1} - a_n)^2
        weight *= 2; // p_{n+1} = 2 * p_n
        arithmetic = next_arithmetic;
        geometric = next_geometric;

        pi = (arithmetic + geometric) * (arithmetic + geometric) / (4 * correction);

        if (previous_pi != 0 && abs(pi - previous_pi) < tolerance) { break; }
        previous_pi = pi;
    }


    auto end = chrono::steady_clock::now();

    cout << fixed << setprecision(digits) << pi << '\n';
    cerr << "Seconds: " << chrono::duration<double>(end-start).count() << '\n';
}