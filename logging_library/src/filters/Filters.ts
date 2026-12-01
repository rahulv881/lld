import { Decision, Filter } from "./Filter";
import { LogEvent } from "../LogEvent";
import { LogLevel } from "../LogLevel";
import { Appender } from "../appenders/Appender";

// TODO (Group 6)

// DENY events whose logger name is `prefix` or starts with `prefix + "."`. Otherwise NEUTRAL.
// ("app.db" must match "app.db" and "app.db.pool" but NOT "app.dbx")
export class LoggerNameDenyFilter implements Filter {
  constructor(private readonly prefix: string) {}
  decide(event: LogEvent): Decision {
    throw new Error("TODO: LoggerNameDenyFilter");
  }
}

// ACCEPT events at or above `level`. Otherwise NEUTRAL.
export class AcceptAtLeastFilter implements Filter {
  constructor(private readonly level: LogLevel) {}
  decide(event: LogEvent): Decision {
    throw new Error("TODO: AcceptAtLeastFilter");
  }
}

// Asks each filter in order. The first non-NEUTRAL answer wins.
// If every filter is NEUTRAL, the answer is ACCEPT.
export class FilterChain {
  constructor(private readonly filters: Filter[]) {}
  decide(event: LogEvent): Decision {
    throw new Error("TODO: FilterChain.decide");
  }
}

// Wraps an appender and only forwards events the chain does not DENY.
export class FilteringAppender implements Appender {
  constructor(
    private readonly inner: Appender,
    private readonly chain: FilterChain,
  ) {}
  append(event: LogEvent): void {
    throw new Error("TODO: FilteringAppender.append");
  }
  async flush(): Promise<void> {
    return this.inner.flush();
  }
}
