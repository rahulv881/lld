import { Booking } from "../booking/Booking";

export class BookingRepository {
  private bookings = new Map<string, Booking>();
  save(b: Booking): void { this.bookings.set(b.id, b); }
  get(id: string): Booking | undefined { return this.bookings.get(id); }
  all(): Booking[] { return [...this.bookings.values()]; }
}
