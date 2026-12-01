// GIVEN. Numeric values are deliberate: a bigger number means more severe.
// Think about how that lets you filter with ONE comparison instead of if/else chains.
export enum LogLevel {
  DEBUG = 10,
  INFO = 20,
  WARN = 30,
  ERROR = 40,
}

// LogLevel[LogLevel.INFO] === "INFO"  (TypeScript numeric enums map both ways)
export function levelName(level: LogLevel): string {
  return LogLevel[level];
}
