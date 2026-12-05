export function statusLine(jobs) {
	const done = jobs.filter((job) => job.done).length;
	return `${done} jobs done`;
}
