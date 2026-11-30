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

    mpf_class pi = 0;
    mpf_class term = 2; // initial term for recursive successive term generation
    
    unsigned long i = 0; // long long isn't necessary (I think); makes assignment to mpf_class easier
    while (term > tolerance) {
        pi += term;
        mpf_class k(i);
        term *= k + 1;
        term /= 2 * k + 3; // use recurrance t_{k+1} = t_k * (k+1) / (2k+3)
        i++;
    }

    auto end = chrono::steady_clock::now();

    cout << fixed << setprecision(digits) << pi << '\n';
    cerr << "Seconds: " << chrono::duration<double>(end-start).count() << '\n';
}