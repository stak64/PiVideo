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
    
    mpf_class arithmetic = 1;
    mpf_class geometric = 1 / sqrt(mpf_class(2));
    mpf_class correction = mpf_class(1) / 4;
    mpf_class weight = 1;
    mpf_class pi = 0;
    mpf_class previous_pi = 0;

    while (true) {
        mpf_class next_arithmetic = (arithmetic + geometric) / 2;
        mpf_class next_geometric = sqrt(arithmetic * geometric);
        mpf_class change = arithmetic - next_arithmetic;
        correction -= weight * change * change;
        weight *= 2;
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