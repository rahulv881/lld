import { ShowSeat } from "../domain/ShowSeat";
import { SeatSelectionStrategy } from "./SeatSelectionStrategy";

// TODO(Rahul): define "best". Suggested rule to start with:
// `count` contiguous seats in one row, preferring rows near the middle-back
// and columns closest to the centre. Explain the rule out loud first, then code it.
export class BestAvailableStrategy implements SeatSelectionStrategy {
  constructor(private readonly totalRows: number, private readonly totalCols: number) {}

  select(freeSeats: ShowSeat[], count: number): string[] {
    const middleRow = Math.floor(this.totalRows / 2);
    const middleCol = Math.floor(this.totalCols / 2);
    const seatsByRow = new Map<number, ShowSeat[]>();
    for (const seat of freeSeats) {
      const rowSeats = seatsByRow.get(seat.row) ?? [];
      rowSeats.push(seat);
      seatsByRow.set(seat.row, rowSeats);
    }

    let bestWindow: ShowSeat[] = [];
    let bestRowDistance = Infinity;
    let bestCenterDistance = Infinity;

    for (const [row, rowSeats] of seatsByRow) {
      rowSeats.sort((a, b) => a.col - b.col);
      for (let start = 0; start <= rowSeats.length - count; start++) {
        const window = rowSeats.slice(start, start + count);
        const isConsecutive = window.every(
          (seat, index) => index === 0 || seat.col === window[index - 1].col + 1,
        );
        if (!isConsecutive) continue;

        const rowDistance = Math.abs(row - middleRow);
        const windowCenter = (window[0].col + window[count - 1].col) / 2;
        const centerDistance = Math.abs(windowCenter - middleCol);
        if (
          rowDistance < bestRowDistance
          || (rowDistance === bestRowDistance && centerDistance < bestCenterDistance)
        ) {
          bestWindow = window;
          bestRowDistance = rowDistance;
          bestCenterDistance = centerDistance;
        }
      }
    }

    return bestWindow.map((seat) => seat.seatId);
  }
}
