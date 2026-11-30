#include <chrono>
#include <iomanip>
#include <iostream>
#include <gmpxx.h>
using namespace std;

// takes number of desired digits as input
int main(int argc, char* argv[]) {

    if (argc < 2) { return 1; }
    unsigned long long digits = stoull(argv[1]);
    auto start = chrono::steady_clock::now();
    mpf_set_default_prec(static_cast<unsigned long long>(digits * 3.322) + 300); // log_2(10) = 3.322, +300 for guard bits
    mpf_class tolerance("1e-" + to_string(digits + 20));
    mpf_class lower = 3.0;
    mpf_class upper = 2.0 * sqrt(mpf_class(3.0));

    while (upper - lower > tolerance) {
        mpf_class next_upper = 2 * lower * upper / (lower + upper); // O_{2k} = (2 * O_k * I_k)/(O_k + I_k)
        mpf_class next_lower = sqrt(lower * next_upper); // I_{2k}^2 = A_{2k} * B_k, which is why we compute next_upper first
        upper = next_upper;
        lower = next_lower;
    }

    // takes average of outer and inner perimeter for pi (works best for maximizing digits)
    mpf_class pi = (lower + upper) / 2; 
    auto end = chrono::steady_clock::now();

    cout << fixed << setprecision(digits) << pi << '\n';
    cerr << "Seconds: " << chrono::duration<double>(end-start).count() << '\n';
}