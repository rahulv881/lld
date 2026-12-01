# Functional requirements:
1. Browse **shows** for a **movie**
2. View available **seats** for a **show**. 
3. Hold selected seats temporarily (5 minutes). 
4. Confirm **booking** before hold expires. 
5. Cancel a confirmed booking. 
6. Find best-available seats automatically. 

# Use case
1. User -> searchesMovie() ->  selectSeats() -> Booking -> confirm() -> cancelsBooking() -> findBestAvailableSeats()

# Core Entities
1. User
2. Movie
   1. id
   2. name
   3. casting
   4. genre
   5. about
   6. director
   7. producer
   8. language
   9. searchByID(id)
   10. searchByName(name)
   11. getLanguages
   12. setLanguage
   13. getCasting
   14. setCasting
   15. getDirector
   16. setDirector
   17. getName
   18. setName
   19. getCasting()
   20. setCasting(Actor)
   21. getAbout()
   22. setAbout(text)
   23. getGenre()
   24. setGenre(text)
   25. getDirectors(id)
   26. getDirectorById(id)
   27. getDirectorsByName(id)
   28. setDirectors(Director: [])
3. Crew
   1. id
   2. name
   3. age
   4. category: enum("ACTOR", "PRODUCER", "DIRECTOR")
   5. profilePhotoUrl
   6. about
   7. setName
   8. getName
   9. setAge
   10. getAge
   11. setProfilePhotoURL
   12. getProfilePhotoURL()
   13. getAboutByID(id)
   14. setAbout(text)
   15. searchActorById(id)
   16. searchActorsByName(name)
4. Booking - 
   1. id
   2. userId
   3. paymentId
   4. movieId
   5. timestamp
   6. threaterId
   7. showId
   8. seatIds: []
   9. status: PENDING, CONFIRMED, CANCELLED
   10. getters/setters()
   <!-- 11. confirm(Movie,Theater,Show,Seat):  MOVED TO BookingService --> 
   11. confirm()
   12. cancel(bookingId)
5. Show
   1. id
   2. startTime
   3. endTime
   4. ScreenId
   5. MovieId
   6. timestamp
   7. getter/setters()
6. Screen
   1. id
   2. name
   3. theaterId
   4. timestamp
   5. getters/setters()
7.  Seat
   1. id
   2. positoinRow
   3. positionColumn
   4. price
   5. type
   6. screenId
   7. getter/setters()
8.  ShowSeat
    1.  id
    2.  showId # MISSED
    3.  seatId
    4.  status: BOOKED, AVAILABLE, HELD
    5.  price
    6.  getter/setters
    7.  checkSeatsAvailbility(Seats) - True if all are available or False
    8.  lockSeats(Seats) - False if seats are already locked (also handles TTL after locking window)
9.  BookingService/BookingManager
    1.  attributes - What all attributes should this class own?
    <!-- 2.  confirm(Movie,Theater,Show,Seat) -->
    2.  confirm(userId, bookingId)
    2.  checkSeatsStatus(seatIds)
    3.  initiatePayment(UserId,BookingId)
    4.  retryPayment(UserId,BookingId)
    5.  generateTicket(UserId,BookingId)
10. How to implement TTL at server level? An auto timout at seat level in database?








---

# Learnings (after building it)

## Who owns what
| Class | Responsibility |
|---|---|
| `BookingService` | Orchestrator only: load, check ownership, call repo, transition state, save, notify. No business rules of its own. |
| `Booking` | Booking invariants + delegates actions to its current `BookingState`. |
| `BookingState` (Pending/Confirmed/Cancelled/Expired) | Which transitions are legal from this state. Each state sets the next one. |
| `ShowSeat` | Per-show seat: `showId+seatId` key, price snapshot, `status/heldBy/holdExpiresAt`, `isFreeAt(now)`. |
| `ShowSeatRepository` | Seat locking lives here: atomic all-or-nothing `holdSeats`, `bookHeldSeats`, `release`. (Could be pulled out into a `SeatLockService`; say which you built.) |
| `BookingRepository` | Persist bookings. |
| `SeatSelectionStrategy` / `BestAvailableStrategy` | How to pick seats. Find contiguous windows first, score them second. |
| `BookingObserver` | Notifications on HELD / CONFIRMED / CANCELLED / EXPIRED. |
| `Clock` | Injected time; `FakeClock` in tests. |

## Booking invariants
- `seatIds` and `amount` are fixed at hold time (price is snapshotted).
- `holdExpiresAt = createdAt + 5 min`.
- Legal transitions only: PENDING → CONFIRMED | EXPIRED, CONFIRMED → CANCELLED. EXPIRED and CANCELLED are terminal.
- CONFIRMED ⇒ every seat is BOOKED with `heldBy = this booking`.
- Only the owner can confirm/cancel.

## Patterns
- **State**: `Booking` *holds* a `state` field and delegates `confirm/cancel/expire` to it (composition, not implementation). The **states themselves** trigger the transitions. A new state means a new class, and `Booking` doesn't change.
- **Strategy**: the caller *holds/receives* a strategy and calls `strategy.select()`. The **client chooses** the algorithm, and it never swaps itself. (Here it's passed per call; `setStrategy()` is also fine.)
- **State vs Strategy**: same shape in code. The difference is who changes it: the state objects (State) or the client (Strategy).
- **Observer**: the service keeps a list of `BookingObserver`s and calls `onBookingEvent` *after* the state change and save succeed.
- **Singleton**: deliberately not used. `buildSystem()` creates one instance of each service, repo and clock, and injects them (DI). A static singleton would break test isolation and `FakeClock`.

## Concurrency (what interviewers dig into)
- Hold = one conditional update, all-or-nothing:
  `UPDATE show_seats SET status='HELD', held_by=:bookingId, hold_expires_at=:exp WHERE show_id=:s AND seat_id IN (:ids) AND (status='AVAILABLE' OR (status='HELD' AND hold_expires_at <= :now))` → if rowcount ≠ ids.length, ROLLBACK.
- **Lazy expiry**: no cron needed for correctness. An expired HELD seat simply counts as free.
- `confirm` re-checks at write time: `... WHERE held_by=:bookingId AND status='HELD' AND hold_expires_at > :now`.
- `heldBy` stores the **bookingId**, not the userId, so release/book only touch this booking's seats.
- Time always comes from the injected `Clock`, never `new Date()`.

## Order of operations in a service method
1. Load the booking, throw if not found.  2. Check ownership.  3. Check expiry → `expire()` + release + save + notify, then throw.
4. Conditional update in the repo.  5. State transition.  6. Save.  7. Notify last.

## Bugs I hit (and should watch for)
- Used `new Date()` inside a state instead of the injected clock, so tests saw every hold as expired.
- Stored `userId` in `heldBy`, so `release`/`bookHeldSeats` never matched.
- Re-called `holdSeats` inside `confirm` on seats that were already HELD.
- An inverted if/else released seats on the happy path.
- Called `booking.cancel()` from PENDING (illegal), and it threw before `expire()` ran.
- Sorted seats by distance from the centre and then checked adjacency, but the sort had already destroyed column order.
