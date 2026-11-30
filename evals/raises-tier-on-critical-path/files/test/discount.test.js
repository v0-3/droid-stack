import test from "node:test";
import assert from "node:assert/strict";
import { applyDiscount } from "../src/billing/discount.js";

test("applies a 20 percent discount", () => {
	assert.equal(applyDiscount(200, 0.2), 160);
});
