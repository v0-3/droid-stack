import { humanizeMs } from "./lib/time.js";

export function dailyReport(jobs) {
	return jobs.map((job) => `${job.name}: ${humanizeMs(job.durationMs)}`).join("\n");
}
