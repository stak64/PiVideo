// Chudnovsky series term by term, no binary splitting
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

    mpf_class sum = 13591409; // first term
    mpf_class fraction = 1; // factorial and power part of each term
    const mpf_class base("10939058860032000");

    unsigned long i = 1; // change to long long and fix mpf_class k(i) if long isn't big enough
    while (true) {
        mpf_class k(i);

        // Using recurrence for computing terms
        fraction *= -(6 * k - 5) * (2 * k - 1) * (6 * k - 1);
        fraction /= k * k * k * base;

        mpf_class term = fraction * (13591409 + k * 545140134);

        if (abs(term) < tolerance) { break; } // abs() needed as alternating series
        sum += term;
        i++;
    }

    mpf_class pi = 426880 * sqrt(mpf_class(10005)) / sum;

    auto end = chrono::steady_clock::now();

    cout << fixed << setprecision(digits) << pi << '\n';
    cerr << "Seconds: " << chrono::duration<double>(end-start).count() << '\n';
}