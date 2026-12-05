// void bad() {
//     std::mutex m;
//     m.lock();
//     process();          // throws → unlock() never runs → deadlock
//     if (err) return;    // early return → same leak
//     m.unlock();
// }

// void good() {
//     std::lock_guard<std::mutex> lk(m);   // lock in ctor
//     process();                            // throws? lk's dtor unlocks during stack unwinding
//     if (err) return;                      // returns? dtor unlocks
// }   


#include <iostream>
#include <memory>

using namespace std;

class Entity {
    public: 
        Entity() {
            cout << "Created Entity" << endl;
        }

        ~Entity() {
            cout << "Destroyed Entity" << endl;
        }
};

int main() {

    // * 1. ENTITY CREATED AND DESTROYED
    // Entity* e = new Entity();
    // delete e;

    // * 2. ENTITY CREATED BUT NOT DESTROYED
    // {
    //     Entity* e = new Entity();
    // }

    // * 3. ENTITY CREATED AND DESTROYED USING UNIQUE POINTER
    // {
    //     unique_ptr<Entity> e(new Entity());
    // }

    // * 4. ENTITY CREATED AND DESTROYED USING UNIQUE POINTER
    {
        unique_ptr<Entity> e = make_unique<Entity>();
    }


    return 0;
}
