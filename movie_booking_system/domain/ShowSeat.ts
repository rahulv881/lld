export enum ShowSeatStatus {
  AVAILABLE = "AVAILABLE",
  HELD = "HELD",
  BOOKED = "BOOKED",
}

// Per-show state of a seat. Logical key = showId + seatId
// (in SQL: PRIMARY KEY (show_id, seat_id)).
export class ShowSeat {
  status: ShowSeatStatus = ShowSeatStatus.AVAILABLE;
  heldBy: string | null = null;        // bookingId holding it
  holdExpiresAt: Date | null = null;

  constructor(
    public readonly showId: string,
    public readonly seatId: string,
    public readonly row: number,
    public readonly col: number,
    public readonly price: number,
  ) {}

  get key(): string {
    return `${this.showId}:${this.seatId}`;
  }

  // A HELD seat whose hold has expired counts as free. No cron needed for correctness.
  isFreeAt(now: Date): boolean {
    if (this.status === ShowSeatStatus.AVAILABLE) return true;
    if (this.status === ShowSeatStatus.HELD && this.holdExpiresAt !== null) {
      return this.holdExpiresAt.getTime() <= now.getTime();
    }
    return false;
  }
}
