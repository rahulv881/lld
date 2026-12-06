#include <atomic>
#include <iostream>
#include <mutex>
#include <thread>
#include <vector>

using namespace std;

// A static data member is shared by ALL objects (and all threads).
// Shared + mutable => needs synchronization.

// 1. UNSAFE: plain static int, concurrent ++ is a data race
class UnsafeCounter {
    public:
        static int count;
        void increment() { ++count; }   // read-modify-write, not atomic
};
int UnsafeCounter::count = 0;           // out-of-class definition (pre-C++17 style)

// 2. SAFE: static member guarded by a static mutex
class MutexCounter {
    private:
        inline static int count = 0;    // C++17 inline static: no out-of-class definition needed
        inline static mutex mtx;
    public:
        void increment() {
            lock_guard<mutex> lock(mtx); // unlocks automatically at scope end (RAII)
            ++count;
        }
        static int get() {
            lock_guard<mutex> lock(mtx);
            return count;
        }
};

// 3. SAFE: static atomic, lock-free for simple counters
class AtomicCounter {
    private:
        inline static atomic<int> count{0};
    public:
        void increment() { count.fetch_add(1, memory_order_relaxed); }
        static int get() { return count.load(); }
};

template <typename Counter>
void run(int threads, int perThread) {
    vector<thread> workers;
    for (int t = 0; t < threads; ++t) {
        workers.emplace_back([perThread] {
            Counter c;                    // different objects, same static member
            for (int i = 0; i < perThread; ++i) c.increment();
        });
    }
    for (auto& w : workers) w.join();
}

int main() {
    const int threads = 8, perThread = 100000;
    const int expected = threads * perThread;

    run<UnsafeCounter>(threads, perThread);
    run<MutexCounter>(threads, perThread);
    run<AtomicCounter>(threads, perThread);

    cout << "Expected:       " << expected << endl;
    cout << "UnsafeCounter:  " << UnsafeCounter::count << "  (usually wrong)" << endl;
    cout << "MutexCounter:   " << MutexCounter::get() << endl;
    cout << "AtomicCounter:  " << AtomicCounter::get() << endl;

    return 0;
}
