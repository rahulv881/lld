import { BookingStatus } from "../BookingStatus";
import type { Booking } from "../Booking";

// State pattern: each state decides which transitions are legal.
// Illegal transitions throw. The service layer handles seats and persistence.
export interface BookingState {
  readonly status: BookingStatus;
  confirm(booking: Booking): void;
  cancel(booking: Booking): void;
  expire(booking: Booking): void;
}

export class InvalidTransitionError extends Error {
  constructor(from: BookingStatus, action: string) {
    super(`Cannot ${action} a booking in state ${from}`);
  }
}
