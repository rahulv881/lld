import { BookingStatus } from "../BookingStatus";
import { BookingState, InvalidTransitionError } from "./BookingState";
import type { Booking } from "../Booking";

export class ExpiredState implements BookingState {
  readonly status = BookingStatus.EXPIRED;

  // TODO(Rahul): decide which of these are legal from EXPIRED.
  // Legal → booking.setState(new XState()). Illegal → throw new InvalidTransitionError(this.status, "confirm").
  confirm(booking: Booking): void {
    throw new InvalidTransitionError(this.status, "confirm");
  }
  cancel(booking: Booking): void {
    throw new InvalidTransitionError(this.status, "cancel");
  }
  expire(booking: Booking): void {
    throw new InvalidTransitionError(this.status, "expire");
  }
}
