#include <chrono>
#include <iomanip>
#include <iostream>
#include <gmpxx.h>
using namespace std;


// Taylor series for arctan(1/d) using Euler's improved arctan series
mpf_class arctan_reciprocal_euler(unsigned long denominator, const mpf_class tolerance) {
    
    mpf_class sum = 0;
    mpf_class base = mpf_class(denominator) * denominator + 1; // d^2 + 1
    mpf_class term = mpf_class(denominator) / base; // initial term for recursive succesive term computation

    unsigned long i = 0;
    while (term > tolerance) {
        sum += term;
        mpf_class k(i);
        term *= 2 * (k+1);
        term /= (2 * k + 3) * base; // using t_{k+1} = t_k * 2(k+1)/((2k+3)(d^2+1))
        i++;
    }

    return sum;
}

// takes desired digits as input
int main(int argc, char* argv[]) {

    if (argc < 2) { return 1; }

    unsigned long long digits = stoull(argv[1]);
    auto start = chrono::steady_clock::now();

    mpf_set_default_prec(static_cast<unsigned long long>(digits * 3.322) + 300); // log_2(10) = 3.322, +300 for guard bits
    mpf_class tolerance("1e-" + to_string(digits));

    mpf_class arctan_5 = arctan_reciprocal_euler(5, tolerance);
    mpf_class arctan_239 = arctan_reciprocal_euler(239, tolerance);

    mpf_class pi = 16 * arctan_5 - 4 * arctan_239;

    auto end = chrono::steady_clock::now();

    cout << fixed << setprecision(digits) << pi << '\n';
    cerr << "Seconds: " << chrono::duration<double>(end-start).count() << '\n';
}