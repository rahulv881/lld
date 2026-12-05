#include <iostream>

using namespace std;

class A {
    public:
        void show() {
            std::cout << "A" << std::endl;}
};

class B : virtual public A {
    public:
        void show() {
            std::cout << "B" << std::endl;
        }
};

class C: virtual public A {
    public:
        void show() {
            std::cout << "C" << std::endl;
        }
};

class D: public B, public C {
    public:
        void show() {
            std::cout << "D" << std::endl;
        }
};

int main() {
    D d;
    d.show(); // D
    d.B::show(); // B
    d.C::show(); // C
    d.A::show(); // A

    return 0;
}