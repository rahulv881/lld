import { Appender } from "./Appender";
import { Formatter } from "../formatters/Formatter";
import { LogLevel } from "../LogLevel";
import { LogEvent } from "../LogEvent";

// TODO (Group 4). Writes formatter.format(event) to `sink`.
// Skips events below `threshold` (an appender can be stricter than its logger).
// `sink` is injected so tests can capture output; default is console.log.
export class ConsoleAppender implements Appender {
  constructor(
    private readonly formatter: Formatter,
    private readonly threshold: LogLevel = LogLevel.DEBUG,
    private readonly sink: (line: string) => void = (l) => console.log(l),
  ) {}

  append(event: LogEvent): void {
    throw new Error("TODO: ConsoleAppender.append");
  }

  async flush(): Promise<void> {}
}
