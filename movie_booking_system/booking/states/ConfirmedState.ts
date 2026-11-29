import { BookingStatus } from "../BookingStatus";
import { BookingState, InvalidTransitionError } from "./BookingState";
import type { Booking } from "../Booking";

export class ConfirmedState implements BookingState {
  readonly status = BookingStatus.CONFIRMED;

  // TODO(Rahul): decide which of these are legal from CONFIRMED.
  // Legal → booking.setState(new XState()). Illegal → throw new InvalidTransitionError(this.status, "confirm").
  confirm(booking: Booking): void {
    throw new Error("TODO");
  }
  cancel(booking: Booking): void {
    throw new Error("TODO");
  }
  expire(booking: Booking): void {
    throw new Error("TODO");
  }
}
