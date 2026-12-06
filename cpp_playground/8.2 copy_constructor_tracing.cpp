#include <iostream>
#include <utility>
using namespace std;

class A {
    int x;
public:
    A(int v) : x(v)                 { cout << "constructor\n"; }
    A(const A& o) : x(o.x)          { cout << "copy constructor\n"; }
    A(A&& o) noexcept : x(o.x)      { cout << "move constructor\n"; }
    A& operator=(const A& o)        { x = o.x; cout << "copy assign\n"; return *this; }
    A& operator=(A&& o) noexcept    { x = o.x; cout << "move assign\n"; return *this; }
    ~A()                            { cout << "destructor\n"; }
};

A make() { return A(1); }

int main() {
    cout << "--1\n"; A a(1);
    cout << "--2\n"; A b = a;            // copy constructor
    cout << "--3\n"; A c(2); c = a;      // constructor, copy assign
    cout << "--4\n"; A d = std::move(a); // move constructor
    cout << "--5\n"; c = std::move(b);   // move assign
    cout << "--6\n"; A e = make();       // constructor only (elided)
    cout << "--7\n"; c = A(3);           // constructor, move assign, destructor (temporary)
    cout << "--end\n";
}