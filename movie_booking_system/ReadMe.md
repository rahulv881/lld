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







