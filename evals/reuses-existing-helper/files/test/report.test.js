import assert from "node:assert/strict";
import { test } from "node:test";
import { dailyReport } from "../src/report.js";

test("prints each job with its duration", () => {
	assert.equal(dailyReport([{ name: "build", durationMs: 65000 }]), "build: 1m 05s");
});
