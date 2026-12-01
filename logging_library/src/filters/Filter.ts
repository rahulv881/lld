import { LogEvent } from "../LogEvent";

// GIVEN. log4j-style: each filter can ACCEPT (stop, keep it), DENY (stop, drop it),
// or stay NEUTRAL (no opinion, ask the next filter).
export enum Decision {
  ACCEPT = "ACCEPT",
  DENY = "DENY",
  NEUTRAL = "NEUTRAL",
}

export interface Filter {
  decide(event: LogEvent): Decision;
}
