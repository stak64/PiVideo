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

    // Ramanujan: 1/pi = 2 * sqrt(2) / 9801 * SUM
    mpf_class sum = 1103; // first term 1103
    mpf_class fraction = 1; // stores (4k)! / ((k!)^4 * 396^(4k))
    const mpf_class base = mpf_class(396) * 396 * 396 * 396; // never changes

    unsigned long i = 1; // change to long long and fix mpf_class k(i) if long isn't big enough
    while (true) {
        mpf_class k(i);

        // Using f_k = f_{k-1} * (4k-3)(4k-2)(4k-1)(4k) / (k^4 * 396^4)
        fraction *= (4 * k - 3) * (4 * k - 2) * (4 * k - 1) * (4 * k);
        fraction /= k * k * k * k * base;

        mpf_class term = fraction * (1103 + 26390 * k); // S = \sum f_k (1103 + 26390k)

        if (term < tolerance) { break; }

        sum += term;
        i++;
    }

    mpf_class pi = 9801 / (2 * sqrt(mpf_class(2)) * sum); // computed such that no reciprocal is needed

    auto end = chrono::steady_clock::now();

    cout << fixed << setprecision(digits) << pi << '\n';
    cerr << "Seconds: " << chrono::duration<double>(end-start).count() << '\n';
}