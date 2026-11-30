// uses direct computation to calculate terms in the sum as opposed to recurrence, as in newton.cpp - should be slower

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

    for (unsigned long i = 1; true; i++) {

        mpz_class binomial; // mpz_class since binomial is an integer
        mpz_bin_uiui(binomial.get_mpz_t(), 2 * i, i);
        
        mpz_class power; // mpz_class since power is an integer
        mpz_ui_pow_ui(power.get_mpz_t(), 16, i);
    
        mpf_class k(i);
        mpf_class term = 6 * mpf_class(binomial) / (mpf_class(power) * (2 * k - 1) * (2 * k + 1));
        
        if (term <= tolerance) { break; }

        pi -= term;
    }

    auto end = chrono::steady_clock::now();

    cout << fixed << setprecision(digits) << pi << '\n';
    cerr << "Seconds: " << chrono::duration<double>(end-start).count() << '\n';
}