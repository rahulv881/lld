import { randomUUID } from "crypto";
import { Clock } from "../Clock";
import { Booking } from "../booking/Booking";
import { ShowSeat, ShowSeatStatus } from "../domain/ShowSeat";
import { BookingObserver, BookingEvent } from "../notifications/BookingObserver";
import { BookingRepository } from "../repo/BookingRepository";
import { ShowSeatRepository } from "../repo/ShowSeatRepository";
import { SeatSelectionStrategy } from "../strategies/SeatSelectionStrategy";
import { BookingStatus } from "../booking/BookingStatus";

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

    const totalCost = seatIds.map((id) => this.seatRepo.get(showId, id))
      .reduce((sum, s) => sum + (s?.price || 0), 0);
    
    const booking = new Booking(
      this.idGen(),
      userId,
      showId,
      seatIds,
      totalCost,
      now,
      new Date(now.getTime() + HOLD_MINUTES * 60000)
    );

    if (!this.seatRepo.holdSeats(showId, seatIds, booking.id, now, new Date(now.getTime() + HOLD_MINUTES * 60000))) {
      throw new Error("Failed to hold seats");
    }
    this.notify("HELD", booking);

    this.bookingRepo.save(booking);
    return booking

  }

  // TODO(Rahul): pick seats with the strategy, then reuse holdSeats.
  holdBestAvailable(userId: string, showId: string, count: number, strategy: SeatSelectionStrategy): Booking {
    const available = this.availableSeats(showId);
    const selected = strategy.select(available, count);
    if (selected.length < count) throw new Error("Not enough available seats");
    return this.holdSeats(userId, showId, selected);
  }

  // TODO(Rahul): confirm(bookingId, userId).
  // Check ownership. If the hold expired → expire the booking, release seats, and throw.
  // Otherwise book the seats (conditional update), transition the state, and notify.
  // Think about the order: what if the state transition throws after the seats are booked?
  confirm(bookingId: string, userId: string): Booking {
    const booking = this.bookingRepo.get(bookingId);
    const expiry = booking?.holdExpiresAt
    const status = booking?.status;
    if(!expiry) throw new Error("Booking has no expiry date");
    if(!status) throw new Error("Booking has no status");
    const isLocked =  status == BookingStatus.PENDING && expiry <= this.clock.now();
    if(isLocked) {
      this.seatRepo.release(booking.showId, booking.seatIds, booking.id);
      // booking.cancel();
      this.bookingRepo.save(booking);
      this.notify("EXPIRED", booking);
      booking.expire();
      throw Error("Booking is on not locked");
    }
    // else {
    //   this.seatRepo.release(booking.showId, booking.seatIds, booking.id); // * MISSED
    // }
    if (booking.userId !== userId) throw new Error("User does not own this booking");
    // this.holdSeats(booking.userId, booking.showId, booking.seatIds); // * NOT REQUIRED
    if(!this.seatRepo.bookHeldSeats(booking.showId, booking.seatIds, booking.id, this.clock.now())) {
      throw new Error("Failed to book held seats");
    }
    booking.confirm();
    this.notify("CONFIRMED", booking);
    this.bookingRepo.save(booking);
    return booking;

  }

  // TODO(Rahul): cancel a CONFIRMED (or PENDING) booking. Release seats and notify.
  cancel(bookingId: string, userId: string): Booking {
    const booking = this.bookingRepo.get(bookingId);
    if (!booking) throw new Error("Booking not found");
    if (booking.userId !== userId) throw new Error("User does not own this booking");
    booking.cancel();
    this.seatRepo.release(booking.showId, booking.seatIds, booking.id);
    this.bookingRepo.save(booking);   
    return booking;
  }
}
