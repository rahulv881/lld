#include <iostream>
#include <memory>

using namespace std;

struct Base {
    Base()          { 
        init(); 
    }              // virtual call during construction
    // virtual void init() { std::cout << "Base::init\n"; }
    // virtual ~Base() { cleanup(); }
    // virtual void init() { std::cout << "Base::init\n"; }
    virtual void cleanup() { std::cout << "Base::cleanup\n"; }
    virtual ~Base() { cleanup(); }
    // virtual void init() { std::cout << "Base::init\n"; }
    void init() { std::cout << "Base::init\n"; }
};

struct Derived : Base {
    std::string name = "derived";
    Derived()       { init(); }
    void init()    { std::cout << "Derived::init " << name << "\n"; }
    void cleanup()  { std::cout << "Derived::cleanup\n"; }
    ~Derived()  { cleanup(); }
};

int main() { 
    {
        // Base *b = new Derived(); 
        unique_ptr<Base> b = make_unique<Derived>();
        b->init();
        // * OUTPUT
        // * Base::int
        // * Derived::init derived
        // * Base::init
        // * Derived::cleanup
        // * Derived::cleanup ❌ Base::cleanup () ✅
        // * Note: Destrutors also choose class members even for virtual functions

        // Base b;
    }
}