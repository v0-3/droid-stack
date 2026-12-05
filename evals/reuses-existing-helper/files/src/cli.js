import { JOBS } from "./jobs.js";
import { dailyReport } from "./report.js";
import { statusLine } from "./status.js";

const command = process.argv[2];
if (command === "status") console.log(statusLine(JOBS));
if (command === "report") console.log(dailyReport(JOBS));
