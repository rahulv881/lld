import { Formatter } from "./Formatter";
import { LogEvent } from "../LogEvent";

// TODO (Group 4). Exact output:
//   2026-01-01T10:00:00.000Z INFO  [app.db] connected
//   2026-01-01T10:00:00.000Z ERROR [app.db] conn failed | timeout      <- only when event.error is set
// Level name is padded to 5 chars. Use levelName() from LogLevel.ts.
export class PlainFormatter implements Formatter {
  format(event: LogEvent): string {
    throw new Error("TODO: PlainFormatter.format");
  }
}
