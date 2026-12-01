// Demo: run with `npm run dev` once Groups 1-5 pass.
import { LogManager } from "./src/LogManager";
import { LogLevel } from "./src/LogLevel";
import { ConsoleAppender } from "./src/appenders/ConsoleAppender";
import { AsyncAppender } from "./src/appenders/AsyncAppender";
import { PlainFormatter } from "./src/formatters/PlainFormatter";
import { JsonFormatter } from "./src/formatters/JsonFormatter";

async function main() {
  const manager = LogManager.getInstance();
  manager.getRootLogger().addAppender(new AsyncAppender(new ConsoleAppender(new PlainFormatter()), 1000));
  manager.getLogger("app.payments").addAppender(new ConsoleAppender(new JsonFormatter(), LogLevel.ERROR));

  const db = manager.getLogger("app.db");
  db.debug("hidden: root is INFO");
  db.info("connected");
  manager.getLogger("app").setLevel(LogLevel.DEBUG);
  db.debug("now visible: app changed to DEBUG at runtime");
  manager.getLogger("app.payments").error("card declined", new Error("insufficient funds"));

  await manager.shutdown();
}
main();
