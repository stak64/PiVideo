#include <chrono>
#include <iomanip>
#include <iostream>
using namespace std;

// takes desired terms/2 as input
int main(int argc, char* argv[]) {

    if (argc < 2) { return 1; }

    // Optimization by pairing terms (convergence speed constant) 
    // 4 / (4k + 1) - 4 / (4k + 3) = 8 / ( (4k + 1)(4k + 3) )
    unsigned long long pairs = stoull(argv[1]); 
    double pi = 0.0; // like Monte-Carlo, precision is low so double is fine
    auto start = chrono::steady_clock::now();

    for (unsigned long long i = 0; i < pairs; i++) {
        pi += 8.0 / ((4.0 * i + 1.0) * (4.0 * i + 3.0)); // adding 8 / ( (4k + 1)(4k + 3) )
    }

    auto end = chrono::steady_clock::now();
    cout << setprecision(15) << pi << '\n'; // setprecision(15) fine since type is double
    cerr << "Seconds: " << chrono::duration<double>(end - start).count() << '\n';
}