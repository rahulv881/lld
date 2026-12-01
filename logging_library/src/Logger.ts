import { LogLevel } from "./LogLevel";
import { Appender } from "./appenders/Appender";
import type { LogManager } from "./LogManager";

// TODO (Groups 2 and 3). NOT a singleton: one Logger per name.
//  - level: own level, or null meaning "inherit from parent"
//  - getEffectiveLevel(): own level, else nearest ancestor's level
//  - log(): if enabled, build ONE LogEvent (timestamp from manager.clock, seq from manager.nextSeq())
//           and hand it to this logger's appenders AND every ancestor's appenders
//  - log() must not build a LogEvent at all when the level is disabled
export class Logger {
  constructor(
    readonly name: string,
    readonly parent: Logger | null,
    private readonly manager: LogManager,
  ) {}

  setLevel(level: LogLevel | null): void {
    throw new Error("TODO: setLevel");
  }

  getEffectiveLevel(): LogLevel {
    throw new Error("TODO: getEffectiveLevel");
  }

  isEnabled(level: LogLevel): boolean {
    throw new Error("TODO: isEnabled");
  }

  addAppender(appender: Appender): void {
    throw new Error("TODO: addAppender");
  }

  removeAppender(appender: Appender): void {
    throw new Error("TODO: removeAppender");
  }

  getAppenders(): readonly Appender[] {
    throw new Error("TODO: getAppenders");
  }

  log(level: LogLevel, message: string, error?: Error): void {
    throw new Error("TODO: log");
  }

  debug(message: string): void { this.log(LogLevel.DEBUG, message); }
  info(message: string): void { this.log(LogLevel.INFO, message); }
  warn(message: string): void { this.log(LogLevel.WARN, message); }
  error(message: string, error?: Error): void { this.log(LogLevel.ERROR, message, error); }
}
