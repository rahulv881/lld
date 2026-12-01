import { Appender } from "./Appender";
import { Formatter } from "../formatters/Formatter";
import { LogLevel } from "../LogLevel";
import { LogEvent } from "../LogEvent";

// TODO (Group 4). Appends one formatted line + "\n" per event to `path`.
// Same threshold rule as ConsoleAppender. Keep it synchronous (fs.appendFileSync):
// making it non-blocking is AsyncAppender's job, not this class's.
// Notice ConsoleAppender and FileAppender share logic. Worth extracting? Your call.
export class FileAppender implements Appender {
  constructor(
    readonly path: string,
    private readonly formatter: Formatter,
    private readonly threshold: LogLevel = LogLevel.DEBUG,
  ) {}

  append(event: LogEvent): void {
    throw new Error("TODO: FileAppender.append");
  }

  async flush(): Promise<void> {}
}
