#include <iostream>
#include <memory>
#include <stdexcept>

struct Entity {
    Entity()  { std::cout << "  Entity constructed\n"; ++alive; }
    ~Entity() { std::cout << "  Entity destroyed\n";   --alive; }
    static inline int alive = 0;
};

int computePriority() {
    std::cout << "  computePriority() throws\n";
    throw std::runtime_error("boom");
}

void process(std::unique_ptr<Entity>, int) {}

// The order a pre-C++17 compiler was ALLOWED to pick for:
//     process(std::unique_ptr<Entity>(new Entity()), computePriority());
void interleavedPreCpp17() {
    Entity* raw = new Entity();              // step 1: allocate + construct
    int prio    = computePriority();         // step 2: throws
    std::unique_ptr<Entity> owner(raw);      // step 3: never reached -> nobody owns raw
    process(std::move(owner), prio);
}

// make_unique: allocation and ownership happen inside ONE call,
// so nothing can run between them.
void withMakeUnique() {
    process(std::make_unique<Entity>(), computePriority());
}

int main() {
    std::cout << "Case 1: raw new, interleaved (allowed before C++17)\n";
    try { interleavedPreCpp17(); } catch (const std::exception& e) {
        std::cout << "  caught: " << e.what() << '\n';
    }
    std::cout << "  Entities still alive: " << Entity::alive << "  <-- LEAK\n\n";

    Entity::alive = 0;
    std::cout << "Case 2: make_unique\n";
    try { withMakeUnique(); } catch (const std::exception& e) {
        std::cout << "  caught: " << e.what() << '\n';
    }
    std::cout << "  Entities still alive: " << Entity::alive << '\n';
}