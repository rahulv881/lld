import { ShowSeat, ShowSeatStatus } from "../domain/ShowSeat";

// In-memory stand-in for the show_seats table.
// Node is single-threaded, so each method runs to completion with nothing
// interleaving. That gives us the same guarantee as one SQL transaction:
//
//   UPDATE show_seats
//      SET status='HELD', held_by=:bookingId, hold_expires_at=:expiresAt
//    WHERE show_id=:showId AND seat_id IN (:seatIds)
//      AND (status='AVAILABLE' OR (status='HELD' AND hold_expires_at <= :now));
//   -- if rowcount != seatIds.length → ROLLBACK
export class ShowSeatRepository {
  private seats = new Map<string, ShowSeat>(); // key = showId:seatId

  add(seat: ShowSeat): void {
    this.seats.set(seat.key, seat);
  }

  get(showId: string, seatId: string): ShowSeat | undefined {
    return this.seats.get(`${showId}:${seatId}`);
  }

  forShow(showId: string): ShowSeat[] {
    return [...this.seats.values()].filter((s) => s.showId === showId);
  }

  // TODO(Rahul): all-or-nothing hold. Return true only if every seat was free and is now HELD by bookingId.
  // If any seat is missing or not free → leave ALL seats untouched (the "rollback") and return false.
  holdSeats(showId: string, seatIds: string[], bookingId: string, now: Date, expiresAt: Date): boolean {
    const showSeats = this.forShow(showId).filter((s) => seatIds.includes(s.seatId));
        const totalCost = showSeats.reduce((sum, s) => sum + s.price, 0);
        const allSeatsAvailable = showSeats.every((s) => s.isFreeAt(now));
        if (!allSeatsAvailable) return false
        for (const s of showSeats) {
          s.status = ShowSeatStatus.HELD
          s.heldBy = bookingId
          s.holdExpiresAt = expiresAt;
        }
    
        showSeats.map((s) => this.add(s));
        return true
  }

  // TODO(Rahul): HELD by bookingId and hold not expired → BOOKED. Same all-or-nothing rule.
  // SQL: UPDATE ... SET status='BOOKED' WHERE held_by=:bookingId AND hold_expires_at > :now
  bookHeldSeats(showId: string, seatIds: string[], bookingId: string, now: Date): boolean {
    // * MISSED: the all-or-nothing rule: it books seats even if some are not held by this bookingId or hold expired.
    const seats = seatIds.map((id) => this.get(showId, id));
    if (seats.some((s) => !s || s.heldBy !== bookingId || s.holdExpiresAt! <= now)) {
      return false;
    }
    for (const s of seats) {
      if (s) s.status = ShowSeatStatus.BOOKED;
    }
    return true;
  }

  // Put seats back to AVAILABLE. Only touches seats owned by this bookingId.
  release(showId: string, seatIds: string[], bookingId: string): void {
    for (const id of seatIds) {
      const s = this.get(showId, id);
      if (s && s.heldBy === bookingId) {
        s.status = ShowSeatStatus.AVAILABLE;
        s.heldBy = null;
        s.holdExpiresAt = null;
      }
    }
  }
}
