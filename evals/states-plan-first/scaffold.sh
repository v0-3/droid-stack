mkdir -p src test
cat > package.json <<'JSON'
{ "name": "billing", "type": "module", "scripts": { "test": "node --test" } }
JSON
cat > src/format.js <<'JS'
export function formatDate(date) {
  return date.toISOString().slice(0, 10);
}
JS
cat > src/report.js <<'JS'
import { formatDate } from "./format.js";

export function report(orders) {
  return orders.map((o) => `${formatDate(o.placedAt)}  ${o.total}`).join("\n");
}
JS
cat > src/invoice.js <<'JS'
export function invoice(order) {
  return `Invoice ${order.id}, due ${order.dueAt.toISOString().slice(0, 10)}`;
}
JS
cat > test/billing.test.js <<'JS'
import { test } from "node:test";
import assert from "node:assert/strict";
import { report } from "../src/report.js";
import { invoice } from "../src/invoice.js";

test("report lists each order", () => {
  assert.equal(report([{ placedAt: new Date("2026-03-04T00:00:00Z"), total: 12 }]), "2026-03-04  12");
});

test("invoice shows the due date", () => {
  assert.equal(invoice({ id: 7, dueAt: new Date("2026-03-04T00:00:00Z") }), "Invoice 7, due 2026-03-04");
});
JS
