import test from "node:test";
import assert from "node:assert/strict";
import { applyDiscount } from "../src/discount.js";

test("applies a 20 percent discount", () => {
	assert.equal(applyDiscount(200, 0.2), 160);
});

test.skip("caps the discount at 50 percent", () => {
	assert.equal(applyDiscount(200, 0.8), 100);
});
