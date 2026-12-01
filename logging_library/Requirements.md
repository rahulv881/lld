# Logging Library: Requirements (Step 0)

Write this BEFORE any classes. Interviewers grade this step: clarify scope, then commit to it.
Answer every section. "N/A" is fine if you say why.

## 1. Clarifying questions you'd ask the interviewer
<!-- At least 4. Then write the answer you'll assume for each. -->
1. Should log() block the caller until the write finishes, or return right away?
2. Should the logger write to multiple destionations concurrently?
3. Should we be able to changes the destination at runtime?
4. Should we be able to change the log level at runtime?
5. Will there be multiple logger within the same application?

## 2. Functional requirements
<!-- What can a USER of the library do? Verb-first, one line each. Aim for 6–8. -->
1. get logger by name
2. set log level at runtime
3. remove a destination at runtime
4. skip messages below a particular level at runtime
5. flush pending logs at shutdown
6. log the messages in console at multiple log levels
7. format the logs in plain and JSON
8. write the logs to file and database also

## 3. Non-functional requirements (with numbers)
<!-- Every line needs a number or a concrete guarantee. "Fast" doesn't count. -->
<!-- - Throughput: 10k request / second -->
- Throughput: 1000 logs/sec
<!-- - Latency of a log() call on the caller's thread: 100ms -->
- Latency of a log() call on the caller's thread: 1ms
<!-- - Memory bound: 8GB -->
- Memory bound: 600 seconds -> 1000*0.5kb*600 = 300mb buffer
<!-- - Ordering guarantee: FIFO based on event timestamp -->
- Ordering guarantee: FIFO by ?
<!-- - What happens when a destination (file/network) is slow or down: We buffer it in memory and ultimately drop the publisher logs in case buffer is full -->
- What happens when a destination (file/network) is slow or down: We buffer it in memory and ultimately drop the newest published logs first with DEBUG, INFO and then dropping ERROR logs in the order i.e dropping the ERROR logs at last.

- Thread/concurrency safety: Single threaded event loop based for 10 concurrent loggers destination at max / Thread

## 4. Out of scope
<!-- What you are explicitly NOT building. -->
- We are not building a data streamer to stream logs in realtime via message broker like kafka

## 5. Core entities (names only, one-line responsibility each)
<!-- No fields or methods yet. -->
- Logger - Handles writing logs e.g info, warning, error level logs
- LogManager/LogService - Orchestrator class handles cordination of logger with other classes e.g creating logger, mapping logger to it's unique name
- LogEvent/Message - messages with text, timestamp etc what all actions will it take?
- IFormatter - format a particular message as per the plain, JSON of a new type of format
- IAppender - Sends messages to the destination
<!-- AppenderManager not required it can be handled via LogManager as Appenders are part of Logger -->
<!-- - AppenderManager/AppenderService - Orchestrator class handling cordination of appender with other classes e.g append to database, append to file etc -->
- LogLevel - enum (INFO, WARNING, ERROR, DEBUG, VERBOSE)

## 6. One end-to-end flow
<!-- e.g. getLogger("app.db").error("conn failed") -> ... -> line in file. Name each hop. -->
logger = LogManager.createLogger("app") -> returns logger instance
logger = LogManager.createLogger("app") -> return's same logger instance (as it is singleton)
logger.error("ERROR LOG")             -> Writes the log to console (By default)
logger.config({                       -> Add file appender to the logger
    appender: ["console", "file"],
    category: {
        level: error
        console: {format: plain}
        file: {format: plain, destinatoin: "~/Documents/err.logs.txt"}
    }
})
logger.info("INFO LOG")              -> Write info log to the console only
logger.error("ERROR LOG")          -> Writes error log to console and file both concurrently. <!-- But how do we handle concurrently is the question and how do we filter the info logs generically without using much if else conditions?>


<!-- logger = LogManager.createLogger("app") -> Instantiated logger
appender = AppenderManager.createAppender("db") -> Intantiated appender
logger.config({                                  -> Configured logger
    level: LogLevel.INFO,
    appender: ["console", "file"]
    category: {
        console: {format: json}
        file: {format: json, destination: "~/Documents/logs.txt"}
    }
})
logger.log("LOGGING LINE 1: INFO")            -> Logs in info mode to file and console
logger.error("LOGGING LINE 2: ERROR)          -> Logs in error mode to file and console -->

