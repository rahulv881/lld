import { ShowSeat } from "../domain/ShowSeat";

export interface SeatSelectionStrategy {
  // freeSeats are already filtered to seats free right now. Return `count` seat ids, or [] if impossible.
  select(freeSeats: ShowSeat[], count: number): string[];
}
