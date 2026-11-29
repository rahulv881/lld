export enum SeatType {
  REGULAR = "REGULAR",
  PREMIUM = "PREMIUM",
}

// Physical seat. Never changes per show.
export class Seat {
  constructor(
    public readonly id: string,
    public readonly row: number,
    public readonly col: number,
    public readonly type: SeatType,
  ) {}
}

export class Screen {
  constructor(
    public readonly id: string,
    public readonly name: string,
    public readonly seats: Seat[],
  ) {}
}

export class Theater {
  constructor(
    public readonly id: string,
    public readonly name: string,
    public readonly city: string,
    public readonly screens: Screen[],
  ) {}
}
