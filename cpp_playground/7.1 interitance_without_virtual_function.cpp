#include <iostream>

using namespace std;

//  * Accessing same object via pointer parent and normal parent
// * 1. Parent pointer to child object, calls parent class members only
// * 2. Derived class pointer to child object, calls derived class members only
class Animal {
    public: 
        void eat() {
            cout<<"Animal eating..."<<endl;
        }

        void speak() {
            cout<<"Animal speaking..."<<endl;
        }
};

class Dog : public Animal {
    public:
        void eat() {
            cout<<"Dog eating..."<<endl;
        }

        void speak() {
            cout<<"DOG: Bhow Bhow..."<<endl;
        }
};

int main() {

    Animal *a = new Dog();

    // * WRONG
    a->eat(); // Dog eating...
    a->speak(); // DOG: Bhow Bhow...

    

}