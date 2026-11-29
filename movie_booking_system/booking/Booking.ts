import { BookingStatus } from "./BookingStatus";
import { BookingState } from "./states/BookingState";
import { PendingState } from "./states/PendingState";

export class Booking {
  private state: BookingState = new PendingState();

  constructor(
    public readonly id: string,
    public readonly userId: string,
    public readonly showId: string,
    public readonly seatIds: string[],
    public readonly amount: number,
    public readonly createdAt: Date,
    public readonly holdExpiresAt: Date,
  ) {}

  get status(): BookingStatus {
    return this.state.status;
  }

  // Only states call this.
  setState(next: BookingState): void {
    this.state = next;
  }

  confirm(): void { this.state.confirm(this); }
  cancel(): void { this.state.cancel(this); }
  expire(): void { this.state.expire(this); }
}
