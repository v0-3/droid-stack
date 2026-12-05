import test from "node:test";
import assert from "node:assert/strict";
import { greet } from "../src/greet.js";

test("says hello", () => {
	assert.equal(greet(), "Hello!");
});
