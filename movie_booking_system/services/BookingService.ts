import { randomUUID } from "crypto";
import { Clock } from "../Clock";
import { Booking } from "../booking/Booking";
import { ShowSeat } from "../domain/ShowSeat";
import { BookingObserver, BookingEvent } from "../notifications/BookingObserver";
import { BookingRepository } from "../repo/BookingRepository";
import { ShowSeatRepository } from "../repo/ShowSeatRepository";
import { SeatSelectionStrategy } from "../strategies/SeatSelectionStrategy";

export const HOLD_MINUTES = 5;

export class BookingService {
  private observers: BookingObserver[] = [];

  constructor(
    private readonly seatRepo: ShowSeatRepository,
    private readonly bookingRepo: BookingRepository,
    private readonly clock: Clock,
    private readonly idGen: () => string = randomUUID,
  ) {}

  subscribe(o: BookingObserver): void { this.observers.push(o); }
  private notify(e: BookingEvent, b: Booking): void {
    this.observers.forEach((o) => o.onBookingEvent(e, b));
  }

  availableSeats(showId: string): ShowSeat[] {
    const now = this.clock.now();
    return this.seatRepo.forShow(showId).filter((s) => s.isFreeAt(now));
  }

  // TODO(Rahul): create a PENDING booking and hold the seats atomically for HOLD_MINUTES.
  // Throw if the hold fails. Save the booking, notify "HELD", and return it.
  holdSeats(userId: string, showId: string, seatIds: string[]): Booking {
    const now = this.clock.now();
    const showSeats = this.seatRepo.forShow(showId).filter((s) => seatIds.includes(s.seatId));
    const totalCost = showSeats.reduce((sum, s) => sum + s.price, 0);
    const allSeatsAvailable = showSeats.every((s) => s.isFreeAt(now));
    if (!allSeatsAvailable) throw new Error("Some seats are not available");
    const booking = new Booking(
      this.idGen(),
      userId,
      showId,
      seatIds,
      totalCost,
      now,
      new Date(now.getTime() + HOLD_MINUTES * 60000)
    );

    this.bookingRepo.save(booking);
    return booking

  }

  // TODO(Rahul): pick seats with the strategy, then reuse holdSeats.
  holdBestAvailable(userId: string, showId: string, count: number, strategy: SeatSelectionStrategy): Booking {
    throw new Error("TODO");
  }

  // TODO(Rahul): confirm(bookingId, userId).
  // Check ownership. If the hold expired → expire the booking, release seats, and throw.
  // Otherwise book the seats (conditional update), transition the state, and notify.
  // Think about the order: what if the state transition throws after the seats are booked?
  confirm(bookingId: string, userId: string): Booking {
    throw new Error("TODO");
  }

  // TODO(Rahul): cancel a CONFIRMED (or PENDING) booking. Release seats and notify.
  cancel(bookingId: string, userId: string): Booking {
    throw new Error("TODO");
  }
}
