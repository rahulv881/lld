import { Appender } from "./Appender";
import { LogEvent } from "../LogEvent";

// TODO (Group 5). Wraps ANY appender and makes append() return immediately.
//  - append(): put the event in a bounded buffer (size = capacity) and schedule a drain
//              (setImmediate). Must NOT call inner.append() synchronously.
//  - drain: pass buffered events to inner in seq order.
//  - flush(): drain everything now, then await inner.flush().
//  - When the buffer is full, YOUR policy from Requirements.md:
//      drop the lowest-severity event; among those, drop the newest.
//      The incoming event counts as a candidate too. ERROR goes last.
//  - droppedCount: how many events were dropped so far.
// Which pattern is "wraps an object with the same interface and adds behaviour"?
export class AsyncAppender implements Appender {
  constructor(
    private readonly inner: Appender,
    private readonly capacity: number,
  ) {}

  get droppedCount(): number {
    throw new Error("TODO: droppedCount");
  }

  get bufferedCount(): number {
    throw new Error("TODO: bufferedCount");
  }

  append(event: LogEvent): void {
    throw new Error("TODO: AsyncAppender.append");
  }

  async flush(): Promise<void> {
    throw new Error("TODO: AsyncAppender.flush");
  }
}
