import test from "node:test";
import assert from "node:assert/strict";
import { shippingCost } from "../src/shipping.js";

test("ships large orders free", () => {
	assert.equal(shippingCost(80), 0);
});

test("charges 4.99 for small orders", () => {
	assert.equal(shippingCost(10), 4.99);
});
