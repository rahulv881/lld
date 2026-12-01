import { Appender } from "./Appender";
import { LogEvent } from "../LogEvent";

// GIVEN test helper: keeps events in an array so tests can inspect them.
export class MemoryAppender implements Appender {
  readonly events: LogEvent[] = [];
  append(event: LogEvent): void {
    this.events.push(event);
  }
  async flush(): Promise<void> {}
}
