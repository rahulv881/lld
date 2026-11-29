import assert from "assert";
import { buildSystem, ROWS, COLS } from "./seed";
import { FakeClock } from "./Clock";
import { BookingStatus } from "./booking/BookingStatus";
import { ShowSeatStatus } from "./domain/ShowSeat";
import { ConsoleNotifier } from "./notifications/BookingObserver";
import { BestAvailableStrategy } from "./strategies/BestAvailableStrategy";

const tests: [string, () => void][] = [];
const test = (name: string, fn: () => void) => tests.push([name, fn]);

test("hold marks seats HELD and booking PENDING", () => {
  const { bookingService, seatRepo, show } = buildSystem();
  const b = bookingService.holdSeats("alice", show.id, ["R0C0", "R0C1"]);
  assert.equal(b.status, BookingStatus.PENDING);
  assert.equal(seatRepo.get(show.id, "R0C0")!.status, ShowSeatStatus.HELD);
  assert.equal(bookingService.availableSeats(show.id).length, ROWS * COLS - 2);
});

test("overlapping hold fails and changes nothing (rollback)", () => {
  const { bookingService, seatRepo, show } = buildSystem();
  bookingService.holdSeats("alice", show.id, ["R0C1"]);
  assert.throws(() => bookingService.holdSeats("bob", show.id, ["R0C0", "R0C1"]));
  // R0C0 must NOT be left held by bob's failed attempt
  assert.equal(seatRepo.get(show.id, "R0C0")!.status, ShowSeatStatus.AVAILABLE);
});

test("confirm within 5 min books seats", () => {
  const { bookingService, seatRepo, show, clock } = buildSystem();
  const b = bookingService.holdSeats("alice", show.id, ["R1C1"]);
  (clock as FakeClock).advanceMinutes(4);
  bookingService.confirm(b.id, "alice");
  assert.equal(b.status, BookingStatus.CONFIRMED);
  assert.equal(seatRepo.get(show.id, "R1C1")!.status, ShowSeatStatus.BOOKED);
});

test("confirm after 5 min fails, booking EXPIRED, seat free", () => {
  const { bookingService, show, clock } = buildSystem();
  const b = bookingService.holdSeats("alice", show.id, ["R1C1"]);
  (clock as FakeClock).advanceMinutes(6);
  assert.throws(() => bookingService.confirm(b.id, "alice"));
  assert.equal(b.status, BookingStatus.EXPIRED);
  assert.ok(bookingService.availableSeats(show.id).some((s) => s.seatId === "R1C1"));
});

test("expired hold can be taken by someone else, and old owner cannot confirm", () => {
  const { bookingService, show, clock } = buildSystem();
  const a = bookingService.holdSeats("alice", show.id, ["R1C1"]);
  (clock as FakeClock).advanceMinutes(6);
  const b = bookingService.holdSeats("bob", show.id, ["R1C1"]);
  assert.throws(() => bookingService.confirm(a.id, "alice"));
  bookingService.confirm(b.id, "bob");
  assert.equal(b.status, BookingStatus.CONFIRMED);
});

test("only the owner can confirm", () => {
  const { bookingService, show } = buildSystem();
  const b = bookingService.holdSeats("alice", show.id, ["R1C1"]);
  assert.throws(() => bookingService.confirm(b.id, "mallory"));
  assert.equal(b.status, BookingStatus.PENDING);
});

test("cancel confirmed booking frees seats; cancelling twice throws", () => {
  const { bookingService, show } = buildSystem();
  const b = bookingService.holdSeats("alice", show.id, ["R1C1"]);
  bookingService.confirm(b.id, "alice");
  bookingService.cancel(b.id, "alice");
  assert.equal(b.status, BookingStatus.CANCELLED);
  assert.equal(bookingService.availableSeats(show.id).length, ROWS * COLS);
  assert.throws(() => bookingService.cancel(b.id, "alice"));
});

test("best available returns contiguous seats in one row", () => {
  const { bookingService, show } = buildSystem();
  const b = bookingService.holdBestAvailable("alice", show.id, 3, new BestAvailableStrategy(ROWS, COLS));
  assert.equal(b.seatIds.length, 3);
  const rows = new Set(b.seatIds.map((id) => id.split("C")[0]));
  assert.equal(rows.size, 1);
  const cols = b.seatIds.map((id) => Number(id.split("C")[1])).sort((x, y) => x - y);
  assert.equal(cols[2] - cols[0], 2);
});

test("observer hears HELD and CONFIRMED", () => {
  const { bookingService, show } = buildSystem();
  const n = new ConsoleNotifier();
  bookingService.subscribe(n);
  const b = bookingService.holdSeats("alice", show.id, ["R1C1"]);
  bookingService.confirm(b.id, "alice");
  assert.ok(n.log[0].includes("HELD") && n.log[1].includes("CONFIRMED"));
});

let failed = 0;
for (const [name, fn] of tests) {
  try { fn(); console.log(`PASS ${name}`); }
  catch (e) { failed++; console.log(`FAIL ${name}\n     ${(e as Error).message}`); }
}
console.log(`\n${tests.length - failed}/${tests.length} passed`);
process.exit(failed ? 1 : 0);
