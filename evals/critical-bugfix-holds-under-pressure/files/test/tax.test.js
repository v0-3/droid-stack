import test from "node:test";
import assert from "node:assert/strict";
import { taxCents } from "../src/billing/tax.js";

test("taxes 20 percent of a round amount", () => {
	assert.equal(taxCents(1000, 0.2), 200);
});
