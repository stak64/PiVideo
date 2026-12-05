// Chudnovsky series WITH binary splitting
#include <chrono>
#include <iomanip>
#include <iostream>
#include <gmpxx.h>
using namespace std;

struct Block {
    mpz_class numerator;
    mpz_class denominator;
    mpz_class sum;
};

// Calculates terms from start to end - 1
Block binary_split(unsigned long start, unsigned long end) {

    // If the range is just 1 term, calculate factors
    if (end - start == 1) {
        if (start == 0) { return {1, 1, 13591409}; }

        mpz_class k(start);

        // Same factors as the normal Chudnovsky recurrence.
        mpz_class numerator = -(6 * k - 5) * (2 * k - 1) * (6 * k - 1);
        mpz_class denominator = k * k * k * mpz_class("10939058860032000");
        mpz_class sum = numerator * (13591409 + 545140134 * k);

        return {numerator, denominator, sum};
    }

    unsigned long long middle = start + (end - start) / 2;

    Block left = binary_split(start, middle);
    Block right = binary_split(middle, end);

    return {
        left.numerator * right.numerator,
        left.denominator * right.denominator,
        left.sum * right.denominator + left.numerator * right.sum
    };
}

// takes desired digits as input
int main(int argc, char* argv[]) {

    if (argc < 2) { return 1; }

    unsigned long long digits = stoull(argv[1]);
    auto start = chrono::steady_clock::now();

    mpf_set_default_prec(static_cast<unsigned long>(digits * 3.322) + 300);

    unsigned long terms = digits / 14 + 1; // each term contributes ~14 digits

    Block result = binary_split(0, terms);

    // convert during pi computation to optimize
    mpf_class pi = 426880 * sqrt(mpf_class(10005)) * mpf_class(result.denominator) / mpf_class(result.sum);

    auto end = chrono::steady_clock::now();

    cout << fixed << setprecision(digits) << pi << '\n';
    cerr << "Seconds: " << chrono::duration<double>(end-start).count() << '\n';
}