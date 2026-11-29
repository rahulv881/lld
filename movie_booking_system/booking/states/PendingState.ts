import { BookingStatus } from "../BookingStatus";
import { BookingState, InvalidTransitionError } from "./BookingState";
import { ConfirmedState } from "./ConfirmedState";
import { ExpiredState } from "./ExpiredState";
import type { Booking } from "../Booking";

export class PendingState implements BookingState {
  readonly status = BookingStatus.PENDING;

  // TODO(Rahul): decide which of these are legal from PENDING.
  // Legal → booking.setState(new XState()). Illegal → throw new InvalidTransitionError(this.status, "confirm").
  confirm(booking: Booking): void {
    const expiry = booking.holdExpiresAt;
    if (!expiry) throw new InvalidTransitionError(this.status, "confirm");
    // if (expiry <=  new Date()) throw new InvalidTransitionError(this.status, "confirm");

    const confirmedState = new ConfirmedState();
    booking.setState(confirmedState);
  }
  cancel(booking: Booking): void {
    throw new InvalidTransitionError(this.status, "cancel");
  }
  expire(booking: Booking): void {
    const expiry = booking.holdExpiresAt;
    if(!expiry) throw new InvalidTransitionError(this.status, "expire");
    // if (expiry > new Date()) throw new InvalidTransitionError(this.status, "expire");

    const expiredState = new ExpiredState();
    booking.setState(expiredState);
  }
}
