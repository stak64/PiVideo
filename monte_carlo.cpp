#include <chrono>
#include <iomanip>
#include <iostream>
#include <random>
#include <gmpxx.h>
using namespace std;

// takes number of samples as input
int main(int argc, char* argv[]) {

    if (argc < 2) { return 1; }

    unsigned long long samples = stoull(argv[1]);
    mt19937_64 generator(123); // fixed seed so run is reproducible
    uniform_real_distribution<double> random(0.0, 1.0);
    unsigned long long inside_circle = 0;

    auto start = chrono::steady_clock::now();

    for (unsigned long long i = 0; i < samples; i++) {
        double x = random(generator); // generates 2 random (x,y) in [0,1]^2
        double y = random(generator);
        if (x * x + y * y <= 1.0) {
            inside_circle++; // points inside quarter-circle (points s.t. x^2 + y^2 <= 1)
        }
    }

    auto end = chrono::steady_clock::now();
    mpf_class pi = 4.0 * inside_circle / samples; // could also define with double

    cout << setprecision(15) << pi << '\n';
    cerr << "Seconds: " << chrono::duration<double>(end-start).count() << '\n';
}