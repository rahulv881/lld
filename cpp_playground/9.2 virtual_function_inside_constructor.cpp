#include <iostream>
using namespace std;

class base{
 private:
  int value;
 public:
  base(int x){
   value=x;
  }
  virtual void fun(){
    cout<<"fun inside base class"<<endl;
  }
};

class derived : base {
 private:
  int a;
 public:
  derived(int x, int y):base(x){
   base *b;
   b=this;
   b->fun();
  }
  void fun(){
   cout<<"fun inside derived class"<<endl;
  }
};

int main(){
 derived d(10,20);

// * OUTPUT: fun inside derived class ✅

 return 0;
}