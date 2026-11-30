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
    mpf_class tolerance("1e-" + to_string(digits + 20));

    mpf_class pi = 6 - 3 * sqrt(mpf_class(3)) / 2; // first set pi to fixed terms 6-(3sqrt(3))/2, then add terms
    mpf_class term = mpf_class(1)/4;
    unsigned long i = 1;

    while (term > tolerance) { // use t_{k+1} = t_k (factor) to calculate successive terms and subtract
        pi -= term;
        mpf_class k(i);
        term *= (2 * k - 1) * (2 * k + 1);
        term /= 8 * (k + 1) * (2 * k + 3);
        i++;
    }

    auto end = chrono::steady_clock::now();

    cout << fixed << setprecision(digits) << pi << '\n';
    cerr << "Seconds: " << chrono::duration<double>(end-start).count() << '\n';
}