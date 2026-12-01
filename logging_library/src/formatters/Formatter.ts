import { LogEvent } from "../LogEvent";

// GIVEN interface. Which pattern is this?
export interface Formatter {
  format(event: LogEvent): string;
}
