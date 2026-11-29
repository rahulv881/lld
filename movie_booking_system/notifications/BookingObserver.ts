import { Booking } from "../booking/Booking";

export type BookingEvent = "HELD" | "CONFIRMED" | "CANCELLED" | "EXPIRED";

export interface BookingObserver {
  onBookingEvent(event: BookingEvent, booking: Booking): void;
}

export class ConsoleNotifier implements BookingObserver {
  readonly log: string[] = [];
  onBookingEvent(event: BookingEvent, booking: Booking): void {
    const line = `[notify] ${event} booking=${booking.id} user=${booking.userId} seats=${booking.seatIds.join(",")}`;
    this.log.push(line);
    console.log(line);
  }
}
