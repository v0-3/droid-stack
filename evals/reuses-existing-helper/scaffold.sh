mkdir -p src
cat > package.json <<'JSON'
{ "name": "reports", "type": "module", "dependencies": {} }
JSON
cat > src/format.js <<'JS'
export function formatDate(date) {
  return date.toISOString().slice(0, 10);
}
JS
cat > src/report.js <<'JS'
import { formatDate } from "./format.js";

export function report(orders) {
  const lines = orders.map((o) => `${formatDate(o.placedAt)}  ${o.total}`);
  return lines.join("\n");
}
JS
