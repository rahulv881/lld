import { LogEvent } from "../LogEvent";

// GIVEN interface. A Logger fans one event out to many Appenders: which pattern is that?
export interface Appender {
  append(event: LogEvent): void;
  // Resolves once everything this appender has accepted is written.
  flush(): Promise<void>;
}
