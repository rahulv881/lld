import { ShowSeat } from "../domain/ShowSeat";
import { SeatSelectionStrategy } from "./SeatSelectionStrategy";

// TODO(Rahul): define "best". Suggested rule to start with:
// `count` contiguous seats in one row, preferring rows near the middle-back
// and columns closest to the centre. Explain the rule out loud first, then code it.
export class BestAvailableStrategy implements SeatSelectionStrategy {
  constructor(private readonly totalRows: number, private readonly totalCols: number) {}

  select(freeSeats: ShowSeat[], count: number): string[] {
    throw new Error("TODO");
  }
}
