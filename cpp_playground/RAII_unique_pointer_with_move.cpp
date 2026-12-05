#include <iostream>
#include <memory>
#include <stdexcept>

using namespace std;

class Entity {
    public: 
    Entity()  { cout << "  Entity constructed\n";
        //  ++alive; 
        }
    ~Entity() { cout << "  Entity destroyed\n";   
        // --alive;
     }
    // static inline int alive = 0;
};


int main() {
    unique_ptr<Entity> e = make_unique<Entity>();
    cout<< (e ? "e" : "nullptr") << endl;
    // unique_ptr<Entity> c = move(e); // move ownership to c, e is now nullptr
    move(e); 
    cout<< (e ? "e" : "nullptr") << endl;
}