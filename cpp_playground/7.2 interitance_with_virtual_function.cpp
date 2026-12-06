#include <iostream>

using namespace std;

// * DEMO: Virtual function
//  * Parent poniter to child object, calls parent class members (but for virtual functions it calls child class members))
// * Child pointer to child object, calls child class members and fallsback to parent class members (if doesn't exist in child class)

class Animal {
    public: 
        void eat() {
            cout<<"Animal eating..."<<endl;
        }

        virtual void speak() {
            cout<<"Animal speaking..."<<endl;
        }
};

class Dog : public Animal {
    public:
        void eat() {
            cout<<"Dog eating..."<<endl;
        }

        void speak() override {
        // void speak() {
            cout<<"DOG: Bhow Bhow..."<<endl;
        }
};

int main() {

    Animal *a = new Dog();
    // Animal *a = new Animal();

    // * WRONG
    a->eat(); // Animal eating...
    a->speak(); // DOG: Bhow Bhow...

}