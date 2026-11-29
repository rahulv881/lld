import { BookingStatus } from "../BookingStatus";
import { BookingState, InvalidTransitionError } from "./BookingState";
import type { Booking } from "../Booking";
import { CancelledState } from "./CancelledState";

export class ConfirmedState implements BookingState {
  readonly status = BookingStatus.CONFIRMED;

  // TODO(Rahul): decide which of these are legal from CONFIRMED.
  // Legal → booking.setState(new XState()). Illegal → throw new InvalidTransitionError(this.status, "confirm").
  confirm(booking: Booking): void {
    if (booking.status == BookingStatus.CONFIRMED) 
      throw new InvalidTransitionError(this.status, "confirm");
  }
  cancel(booking: Booking): void {
      const cancelledState = new CancelledState()
      booking.setState(cancelledState);
  }
  expire(booking: Booking): void {
    throw new InvalidTransitionError(this.status, "expire");
  }
}
