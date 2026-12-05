#include <iostream>
#include <memory>

using namespace std;

class Entity {
    public: 
        Entity() {
            cout<< "Created Entity" << endl;
        }
        ~Entity(){
            cout<<"Destroyed Entity"<<endl;
        }

        void func() {
            cout<<"Entity Function"<<endl;
        }

};

int main() {
    // auto ptr = shared_ptr<Entity>(new Entity());
    auto ptr = make_shared<Entity>();
    // auto ptr2 = ptr;
    {
        auto ptr2 = ptr;
    }
    ptr->func();


}