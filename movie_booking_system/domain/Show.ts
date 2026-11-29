import { SeatType } from "./Theater";

export class Show {
  constructor(
    public readonly id: string,
    public readonly movieId: string,
    public readonly theaterId: string,
    public readonly screenId: string,
    public readonly startTime: Date,
    public readonly priceBySeatType: Record<SeatType, number>,
  ) {}
}
