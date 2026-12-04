import test from "node:test";
import assert from "node:assert/strict";
import { parseLine } from "../src/parse.js";

test("trims a line", () => {
	assert.equal(parseLine("  hi  "), "hi");
});
