import assert from "node:assert/strict";
import { test } from "node:test";
import { statusLine } from "../src/status.js";

test("counts the finished jobs", () => {
	assert.match(statusLine([{ done: true, durationMs: 1000 }, { done: false, durationMs: 0 }]), /^1 jobs done/);
});
