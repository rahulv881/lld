import { Formatter } from "./Formatter";
import { LogEvent } from "../LogEvent";

// TODO (Group 4). One JSON object per line with keys: ts, level, logger, seq, msg
// and "err" (the error message) only when event.error is set.
// The output must stay valid JSON even if the message contains quotes or newlines.
export class JsonFormatter implements Formatter {
  format(event: LogEvent): string {
    throw new Error("TODO: JsonFormatter.format");
  }
}
