import assert from "assert";
import fs from "fs";
import os from "os";
import path from "path";
import { FakeClock } from "./Clock";
import { LogLevel } from "./src/LogLevel";
import { LogEvent } from "./src/LogEvent";
import { LogManager } from "./src/LogManager";
import { MemoryAppender } from "./src/appenders/MemoryAppender";
import { ConsoleAppender } from "./src/appenders/ConsoleAppender";
import { FileAppender } from "./src/appenders/FileAppender";
import { AsyncAppender } from "./src/appenders/AsyncAppender";
import { PlainFormatter } from "./src/formatters/PlainFormatter";
import { JsonFormatter } from "./src/formatters/JsonFormatter";
import { Decision } from "./src/filters/Filter";
import {
  AcceptAtLeastFilter,
  FilterChain,
  FilteringAppender,
  LoggerNameDenyFilter,
} from "./src/filters/Filters";

// Run one group:  npm test -- 3      Run all:  npm test
type Fn = () => void | Promise<void>;
const tests: { group: number; name: string; fn: Fn }[] = [];
let currentGroup = 0;
const group = (n: number, title: string) => { currentGroup = n; tests.push({ group: n, name: `== Group ${n}: ${title}`, fn: () => {} }); };
const test = (name: string, fn: Fn) => tests.push({ group: currentGroup, name, fn });

const T0 = "2026-01-01T10:00:00.000Z";
const ev = (level: LogLevel, msg: string, seq: number, logger = "app", error?: Error) =>
  new LogEvent(level, msg, logger, new Date(T0), seq, error);
const tick = () => new Promise<void>((r) => setImmediate(r));

// ---------------------------------------------------------------------------
group(1, "LogEvent is an immutable value object");

test("stores all fields", () => {
  const err = new Error("boom");
  const e = new LogEvent(LogLevel.ERROR, "failed", "app.db", new Date(T0), 7, err);
  assert.equal(e.level, LogLevel.ERROR);
  assert.equal(e.message, "failed");
  assert.equal(e.loggerName, "app.db");
  assert.equal(e.timestamp.toISOString(), T0);
  assert.equal(e.seq, 7);
  assert.equal(e.error, err);
});

test("cannot be changed after construction", () => {
  const e = ev(LogLevel.INFO, "hi", 1);
  assert.ok(Object.isFrozen(e), "LogEvent should be frozen");
});

test("changing the Date you passed in does not change the event", () => {
  const d = new Date(T0);
  const e = new LogEvent(LogLevel.INFO, "hi", "app", d, 1);
  d.setFullYear(1999);
  assert.equal(e.timestamp.toISOString(), T0);
});

// ---------------------------------------------------------------------------
group(2, "LogManager is the singleton, Logger is one-per-name");

test("getInstance always returns the same LogManager", () => {
  LogManager.resetForTesting();
  assert.strictEqual(LogManager.getInstance(), LogManager.getInstance());
});

test("same name -> same Logger; different name -> different Logger", () => {
  const m = LogManager.resetForTesting();
  assert.strictEqual(m.getLogger("app"), m.getLogger("app"));
  assert.notStrictEqual(m.getLogger("app"), m.getLogger("app.db"));
});

test("resetForTesting gives a fresh manager with no old loggers", () => {
  const a = LogManager.resetForTesting().getLogger("app");
  const b = LogManager.resetForTesting().getLogger("app");
  assert.notStrictEqual(a, b);
});

test("getLogger builds the parent chain: app.db.pool -> app.db -> app -> root", () => {
  const m = LogManager.resetForTesting();
  const pool = m.getLogger("app.db.pool");
  assert.strictEqual(pool.parent, m.getLogger("app.db"));
  assert.strictEqual(m.getLogger("app.db").parent, m.getLogger("app"));
  assert.strictEqual(m.getLogger("app").parent, m.getRootLogger());
  assert.equal(m.getRootLogger().parent, null);
  assert.equal(m.getRootLogger().name, "");
});

test("seq numbers go 1, 2, 3 and never tie, even at the same timestamp", () => {
  const m = LogManager.resetForTesting(new FakeClock());
  const mem = new MemoryAppender();
  const log = m.getLogger("app");
  log.addAppender(mem);
  log.info("a"); log.info("b"); log.info("c");
  assert.deepEqual(mem.events.map((e) => e.seq), [1, 2, 3]);
  assert.equal(mem.events[0].timestamp.getTime(), mem.events[2].timestamp.getTime());
});

test("timestamp comes from the injected clock", () => {
  const clock = new FakeClock();
  const m = LogManager.resetForTesting(clock);
  const mem = new MemoryAppender();
  m.getLogger("app").addAppender(mem);
  clock.advanceMs(1500);
  m.getLogger("app").info("later");
  assert.equal(mem.events[0].timestamp.toISOString(), "2026-01-01T10:00:01.500Z");
});

// ---------------------------------------------------------------------------
group(3, "Levels, inheritance, runtime changes");

test("root defaults to INFO: debug is skipped, info is kept", () => {
  const m = LogManager.resetForTesting();
  const mem = new MemoryAppender();
  const log = m.getLogger("app");
  log.addAppender(mem);
  log.debug("noise");
  log.info("kept");
  assert.deepEqual(mem.events.map((e) => e.message), ["kept"]);
});

test("a child with no level inherits the nearest ancestor's level", () => {
  const m = LogManager.resetForTesting();
  m.getLogger("app").setLevel(LogLevel.ERROR);
  assert.equal(m.getLogger("app.db.pool").getEffectiveLevel(), LogLevel.ERROR);
  m.getLogger("app.db").setLevel(LogLevel.DEBUG);
  assert.equal(m.getLogger("app.db.pool").getEffectiveLevel(), LogLevel.DEBUG);
});

test("setLevel(null) goes back to inheriting", () => {
  const m = LogManager.resetForTesting();
  const db = m.getLogger("app.db");
  db.setLevel(LogLevel.DEBUG);
  db.setLevel(null);
  assert.equal(db.getEffectiveLevel(), LogLevel.INFO);
});

test("changing a parent's level at runtime affects children immediately", () => {
  const m = LogManager.resetForTesting();
  const mem = new MemoryAppender();
  const db = m.getLogger("app.db");
  db.addAppender(mem);
  db.debug("1 skipped");
  m.getLogger("app").setLevel(LogLevel.DEBUG);
  db.debug("2 kept");
  assert.deepEqual(mem.events.map((e) => e.message), ["2 kept"]);
});

test("an event goes to the logger's appenders AND every ancestor's appenders", () => {
  const m = LogManager.resetForTesting();
  const rootMem = new MemoryAppender(), appMem = new MemoryAppender(), dbMem = new MemoryAppender();
  m.getRootLogger().addAppender(rootMem);
  m.getLogger("app").addAppender(appMem);
  m.getLogger("app.db").addAppender(dbMem);
  m.getLogger("app.db").warn("slow query");
  m.getLogger("app").warn("app only");
  assert.equal(dbMem.events.length, 1);
  assert.equal(appMem.events.length, 2);
  assert.equal(rootMem.events.length, 2);
  assert.strictEqual(dbMem.events[0], appMem.events[0], "one event object, shared");
});

test("removeAppender at runtime stops delivery", () => {
  const m = LogManager.resetForTesting();
  const mem = new MemoryAppender();
  const log = m.getLogger("app");
  log.addAppender(mem);
  log.info("1");
  log.removeAppender(mem);
  log.info("2");
  assert.equal(mem.events.length, 1);
});

test("a disabled call does not create an event or use a seq number", () => {
  const m = LogManager.resetForTesting();
  const mem = new MemoryAppender();
  const log = m.getLogger("app");
  log.addAppender(mem);
  log.debug("skipped");
  log.info("kept");
  assert.equal(mem.events[0].seq, 1);
});

// ---------------------------------------------------------------------------
group(4, "Formatters (Strategy) and Console/File appenders");

test("PlainFormatter", () => {
  const f = new PlainFormatter();
  assert.equal(f.format(ev(LogLevel.INFO, "connected", 1, "app.db")), `${T0} INFO  [app.db] connected`);
  assert.equal(
    f.format(ev(LogLevel.ERROR, "conn failed", 2, "app.db", new Error("timeout"))),
    `${T0} ERROR [app.db] conn failed | timeout`,
  );
});

test("JsonFormatter produces valid JSON even with quotes and newlines", () => {
  const f = new JsonFormatter();
  const line = f.format(ev(LogLevel.WARN, 'said "hi"\nbye', 3, "app"));
  assert.ok(!line.includes("\n"), "must be one line");
  assert.deepEqual(JSON.parse(line), { ts: T0, level: "WARN", logger: "app", seq: 3, msg: 'said "hi"\nbye' });
  const withErr = JSON.parse(f.format(ev(LogLevel.ERROR, "x", 4, "app", new Error("boom"))));
  assert.equal(withErr.err, "boom");
});

test("ConsoleAppender writes formatted lines and respects its own threshold", () => {
  const out: string[] = [];
  const c = new ConsoleAppender(new PlainFormatter(), LogLevel.WARN, (l) => out.push(l));
  c.append(ev(LogLevel.INFO, "quiet", 1));
  c.append(ev(LogLevel.ERROR, "loud", 2));
  assert.deepEqual(out, [`${T0} ERROR [app] loud`]);
});

test("same logger, two appenders, two formats", () => {
  const m = LogManager.resetForTesting(new FakeClock());
  const plain: string[] = [], json: string[] = [];
  const log = m.getLogger("app");
  log.addAppender(new ConsoleAppender(new PlainFormatter(), LogLevel.DEBUG, (l) => plain.push(l)));
  log.addAppender(new ConsoleAppender(new JsonFormatter(), LogLevel.DEBUG, (l) => json.push(l)));
  log.info("hello");
  assert.equal(plain[0], `${T0} INFO  [app] hello`);
  assert.equal(JSON.parse(json[0]).msg, "hello");
});

test("FileAppender appends one line per event", () => {
  const file = path.join(fs.mkdtempSync(path.join(os.tmpdir(), "lld-log-")), "app.log");
  const a = new FileAppender(file, new PlainFormatter(), LogLevel.INFO);
  a.append(ev(LogLevel.DEBUG, "skip", 1));
  a.append(ev(LogLevel.INFO, "one", 2));
  a.append(ev(LogLevel.ERROR, "two", 3));
  assert.equal(fs.readFileSync(file, "utf8"), `${T0} INFO  [app] one\n${T0} ERROR [app] two\n`);
});

// ---------------------------------------------------------------------------
group(5, "AsyncAppender (Decorator): non-blocking, bounded, your drop policy");

test("append returns before the inner appender sees anything", async () => {
  const inner = new MemoryAppender();
  const a = new AsyncAppender(inner, 10);
  a.append(ev(LogLevel.INFO, "x", 1));
  assert.equal(inner.events.length, 0, "must not write synchronously");
  assert.equal(a.bufferedCount, 1);
  await tick();
  assert.equal(inner.events.length, 1, "drained on the next tick");
  assert.equal(a.bufferedCount, 0);
});

test("flush drains everything in seq order", async () => {
  const inner = new MemoryAppender();
  const a = new AsyncAppender(inner, 10);
  for (let i = 1; i <= 5; i++) a.append(ev(LogLevel.INFO, `m${i}`, i));
  await a.flush();
  assert.deepEqual(inner.events.map((e) => e.seq), [1, 2, 3, 4, 5]);
});

test("full of INFO, another INFO arrives -> the newest INFO (the incoming one) is dropped", async () => {
  const inner = new MemoryAppender();
  const a = new AsyncAppender(inner, 2);
  a.append(ev(LogLevel.INFO, "a", 1));
  a.append(ev(LogLevel.INFO, "b", 2));
  a.append(ev(LogLevel.INFO, "c", 3));
  assert.equal(a.droppedCount, 1);
  await a.flush();
  assert.deepEqual(inner.events.map((e) => e.message), ["a", "b"]);
});

test("full, ERROR arrives -> lowest-severity event is dropped, ERROR is kept", async () => {
  const inner = new MemoryAppender();
  const a = new AsyncAppender(inner, 2);
  a.append(ev(LogLevel.INFO, "info", 1));
  a.append(ev(LogLevel.ERROR, "e1", 2));
  a.append(ev(LogLevel.ERROR, "e2", 3));
  await a.flush();
  assert.deepEqual(inner.events.map((e) => e.message), ["e1", "e2"]);
});

test("among several DEBUGs, the NEWEST one is dropped", async () => {
  const inner = new MemoryAppender();
  const a = new AsyncAppender(inner, 3);
  a.append(ev(LogLevel.DEBUG, "d1", 1));
  a.append(ev(LogLevel.DEBUG, "d2", 2));
  a.append(ev(LogLevel.WARN, "w", 3));
  a.append(ev(LogLevel.WARN, "w2", 4));
  await a.flush();
  assert.deepEqual(inner.events.map((e) => e.message), ["d1", "w", "w2"]);
});

test("buffer never holds more than capacity", () => {
  const a = new AsyncAppender(new MemoryAppender(), 3);
  for (let i = 1; i <= 50; i++) a.append(ev(LogLevel.INFO, "x", i));
  assert.equal(a.bufferedCount, 3);
  assert.equal(a.droppedCount, 47);
});

test("LogManager.shutdown flushes async appenders on every logger", async () => {
  const m = LogManager.resetForTesting();
  const inner1 = new MemoryAppender(), inner2 = new MemoryAppender();
  m.getLogger("app").addAppender(new AsyncAppender(inner1, 100));
  m.getLogger("app.db").addAppender(new AsyncAppender(inner2, 100));
  m.getLogger("app.db").error("boom");
  await m.shutdown();
  assert.equal(inner1.events.length, 1);
  assert.equal(inner2.events.length, 1);
});

// ---------------------------------------------------------------------------
group(6, "Filters (Chain of Responsibility)");

test("LoggerNameDenyFilter matches whole name segments only", () => {
  const f = new LoggerNameDenyFilter("app.db");
  assert.equal(f.decide(ev(LogLevel.INFO, "x", 1, "app.db")), Decision.DENY);
  assert.equal(f.decide(ev(LogLevel.INFO, "x", 1, "app.db.pool")), Decision.DENY);
  assert.equal(f.decide(ev(LogLevel.INFO, "x", 1, "app.dbx")), Decision.NEUTRAL);
  assert.equal(f.decide(ev(LogLevel.INFO, "x", 1, "app")), Decision.NEUTRAL);
});

test("first non-NEUTRAL answer wins; all NEUTRAL means ACCEPT", () => {
  const acceptErrorsThenDenyDb = new FilterChain([
    new AcceptAtLeastFilter(LogLevel.ERROR),
    new LoggerNameDenyFilter("app.db"),
  ]);
  assert.equal(acceptErrorsThenDenyDb.decide(ev(LogLevel.ERROR, "x", 1, "app.db")), Decision.ACCEPT);
  assert.equal(acceptErrorsThenDenyDb.decide(ev(LogLevel.INFO, "x", 1, "app.db")), Decision.DENY);
  assert.equal(acceptErrorsThenDenyDb.decide(ev(LogLevel.INFO, "x", 1, "app.http")), Decision.ACCEPT);
  assert.equal(new FilterChain([]).decide(ev(LogLevel.INFO, "x", 1)), Decision.ACCEPT);
});

test("FilteringAppender: mute noisy app.db INFO but still see its ERRORs", () => {
  const m = LogManager.resetForTesting();
  const mem = new MemoryAppender();
  m.getRootLogger().addAppender(
    new FilteringAppender(mem, new FilterChain([new AcceptAtLeastFilter(LogLevel.ERROR), new LoggerNameDenyFilter("app.db")])),
  );
  m.getLogger("app.db").info("noisy");
  m.getLogger("app.db").error("real problem");
  m.getLogger("app.http").info("request ok");
  assert.deepEqual(mem.events.map((e) => e.message), ["real problem", "request ok"]);
});

// ---------------------------------------------------------------------------
(async () => {
  const only = process.argv[2] ? Number(process.argv[2]) : null;
  let pass = 0, fail = 0;
  for (const t of tests) {
    if (only !== null && t.group !== only) continue;
    if (t.name.startsWith("==")) { console.log(`\n${t.name}`); continue; }
    try {
      await t.fn();
      pass++;
      console.log(`  ✓ ${t.name}`);
    } catch (e) {
      fail++;
      const msg = e instanceof Error ? e.message.split("\n")[0] : String(e);
      console.log(`  ✗ ${t.name}\n      ${msg}`);
    }
  }
  console.log(`\n${pass} passed, ${fail} failed`);
  process.exit(fail ? 1 : 0);
})();
