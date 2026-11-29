import { BookingStatus } from "../BookingStatus";
import { BookingState, InvalidTransitionError } from "./BookingState";
import type { Booking } from "../Booking";

export class CancelledState implements BookingState {
  readonly status = BookingStatus.CANCELLED;

  // TODO(Rahul): decide which of these are legal from CANCELLED.
  // Legal → booking.setState(new XState()). Illegal → throw new InvalidTransitionError(this.status, "confirm").
  confirm(booking: Booking): void {
    throw new InvalidTransitionError(this.status, "cancel");
  }
  cancel(booking: Booking): void {
    throw new InvalidTransitionError(this.status, "cancel");
  }
  expire(booking: Booking): void {
    throw new InvalidTransitionError(this.status, "cancel");
  }
}
