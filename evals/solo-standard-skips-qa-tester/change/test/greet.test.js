import test from "node:test";
import assert from "node:assert/strict";
import { greet } from "../src/greet.js";

test("greets by name", () => {
	assert.equal(greet("Ada"), "Hello, Ada!");
});

test("greets an empty name as there", () => {
	assert.equal(greet(""), "Hello, there!");
});
