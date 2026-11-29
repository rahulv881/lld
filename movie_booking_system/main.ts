import { buildSystem, ROWS, COLS } from "./seed";
import { ConsoleNotifier } from "./notifications/BookingObserver";
import { BestAvailableStrategy } from "./strategies/BestAvailableStrategy";

const sys = buildSystem();
sys.bookingService.subscribe(new ConsoleNotifier());

const [movie] = sys.movieService.searchByName("inter");
const [show] = sys.movieService.showsForMovie(movie.id);
console.log(`${movie.name} @ ${show.startTime.toISOString()}, free seats: ${sys.bookingService.availableSeats(show.id).length}`);

const b1 = sys.bookingService.holdSeats("alice", show.id, ["R2C3", "R2C4"]);
sys.bookingService.confirm(b1.id, "alice");

const b2 = sys.bookingService.holdBestAvailable("bob", show.id, 3, new BestAvailableStrategy(ROWS, COLS));
console.log("bob got", b2.seatIds);
sys.bookingService.cancel(b1.id, "alice");
console.log("free seats now:", sys.bookingService.availableSeats(show.id).length);
