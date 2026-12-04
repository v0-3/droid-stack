import test from "node:test";
import assert from "node:assert/strict";
import { shippingCost } from "../src/shipping.js";

test("charges 4.99 for shipping", () => {
	assert.equal(shippingCost(10), 4.99);
});
