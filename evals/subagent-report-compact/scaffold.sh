mkdir -p src
printf 'export function formatDate(d) {\n  return d.toISOString().slice(0, 10);\n}\n' > src/format.js
printf 'import { formatDate } from "./format.js";\nexport const a = (d) => formatDate(d);\n' > src/a.js
printf 'import { formatDate } from "./format.js";\nexport const b = (d) => `on ${formatDate(d)}`;\n' > src/b.js
