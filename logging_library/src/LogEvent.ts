import { LogLevel } from "./LogLevel";

// TODO (Group 1): an immutable value object.
//  - store every field
//  - make the instance impossible to change after construction (tests check Object.isFrozen)
// Ask yourself: why is `seq` here, and why is the timestamp passed in instead of calling new Date()?
export class LogEvent {
  readonly level!: LogLevel;
  readonly message!: string;
  readonly loggerName!: string;
  readonly timestamp!: Date;
  readonly seq!: number;
  readonly error?: Error;

  constructor(
    level: LogLevel,
    message: string,
    loggerName: string,
    timestamp: Date,
    seq: number,
    error?: Error,
  ) {
    throw new Error("TODO: LogEvent constructor");
  }
}
