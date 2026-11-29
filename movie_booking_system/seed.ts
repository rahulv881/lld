import { FakeClock, Clock } from "./Clock";
import { Crew, CrewRole, Movie } from "./domain/Movie";
import { Screen, Seat, SeatType, Theater } from "./domain/Theater";
import { Show } from "./domain/Show";
import { ShowSeat } from "./domain/ShowSeat";
import { ShowSeatRepository } from "./repo/ShowSeatRepository";
import { BookingRepository } from "./repo/BookingRepository";
import { BookingService } from "./services/BookingService";
import { MovieService } from "./services/MovieService";

export const ROWS = 5;
export const COLS = 8;

export function buildSystem(clock: Clock = new FakeClock()) {
  const seats: Seat[] = [];
  for (let r = 0; r < ROWS; r++)
    for (let c = 0; c < COLS; c++)
      seats.push(new Seat(`R${r}C${c}`, r, c, r >= ROWS - 2 ? SeatType.PREMIUM : SeatType.REGULAR));

  const screen = new Screen("scr1", "Audi 1", seats);
  const theater = new Theater("th1", "PVR Forum", "Bangalore", [screen]);
  const movie = new Movie("m1", "Interstellar", "Sci-Fi", "English", 169, [
    new Crew("c1", "Christopher Nolan", CrewRole.DIRECTOR),
    new Crew("c2", "Matthew McConaughey", CrewRole.ACTOR),
  ]);
  const show = new Show("sh1", movie.id, theater.id, screen.id, new Date("2026-01-01T18:00:00Z"), {
    [SeatType.REGULAR]: 200,
    [SeatType.PREMIUM]: 350,
  });

  const seatRepo = new ShowSeatRepository();
  for (const s of seats) seatRepo.add(new ShowSeat(show.id, s.id, s.row, s.col, show.priceBySeatType[s.type]));

  const movieService = new MovieService();
  movieService.addMovie(movie);
  movieService.addShow(show);

  let n = 0;
  const bookingService = new BookingService(seatRepo, new BookingRepository(), clock, () => `b${++n}`);
  return { clock, movie, show, theater, seatRepo, movieService, bookingService };
}
