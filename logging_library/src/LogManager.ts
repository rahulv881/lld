import { Clock, SystemClock } from "../Clock";
import { Logger } from "./Logger";

// TODO (Group 2): the ONE singleton in this library.
//  - getInstance(): always the same LogManager
//  - getLogger(name): same Logger for the same name; creates missing parents
//      e.g. getLogger("app.db.pool") makes sure "app.db" and "app" exist, each with the right parent
//  - getRootLogger(): logger named "" ; default level INFO ; parent of every top-level logger
//  - nextSeq(): 1, 2, 3, ... used by Logger when it creates a LogEvent
//  - shutdown(): flush every appender attached to any logger (Group 5)
export class LogManager {
  readonly clock: Clock;

  private constructor(clock: Clock) {
    this.clock = clock;
    throw new Error("TODO: LogManager constructor (registry, root logger, seq counter)");
  }

  static getInstance(): LogManager {
    throw new Error("TODO: getInstance");
  }

  // GIVEN signature: tests call this to start each test with a fresh manager.
  static resetForTesting(clock: Clock = new SystemClock()): LogManager {
    throw new Error("TODO: resetForTesting");
  }

  getLogger(name: string): Logger {
    throw new Error("TODO: getLogger");
  }

  getRootLogger(): Logger {
    throw new Error("TODO: getRootLogger");
  }

  nextSeq(): number {
    throw new Error("TODO: nextSeq");
  }

  async shutdown(): Promise<void> {
    throw new Error("TODO: shutdown");
  }
}
