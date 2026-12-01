# Logging Library (hands-on LLD)

Requirements: see `Requirements.md` (yours).

## How to work
1. `npm test` runs everything. `npm test -- 1` runs only Group 1.
2. Go group by group, 1 to 6. Every file you need to change has a `TODO` and says which group.
3. Files marked GIVEN are done: `Clock.ts`, `LogLevel.ts`, the interfaces, `MemoryAppender`.
4. After each group passes, ping me for a review before moving on.
5. When Groups 1 to 5 pass, `npm run dev` runs a small demo.

| Group | What you build | Files |
|---|---|---|
| 1 | Immutable LogEvent | `src/LogEvent.ts` |
| 2 | LogManager singleton + logger registry, seq numbers | `src/LogManager.ts`, `src/Logger.ts` |
| 3 | Level check, inheritance, runtime changes, parent appenders | `src/Logger.ts` |
| 4 | Plain/JSON formatters, Console/File appenders | `src/formatters/*`, `src/appenders/ConsoleAppender.ts`, `FileAppender.ts` |
| 5 | AsyncAppender with your drop policy, shutdown flush | `src/appenders/AsyncAppender.ts`, `LogManager.shutdown` |
| 6 | Filter chain | `src/filters/Filters.ts` |

Rule for Group 5: before writing a comparison, write one concrete example in a comment
(e.g. "buffer = [INFO seq1, ERROR seq2], incoming ERROR seq3 -> drop seq1") and check your code against it.

## Learnings
_Filled in at the end._
