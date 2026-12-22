mkdir -p api/tests dashboard/test kiosk/test issues
cat > README.md <<'MD'
# Parcel desk

- `api/`: the parcel service. `cd api && python3 -m unittest discover -s tests`
- `dashboard/`: what the staff see. `cd dashboard && node --test`
- `kiosk/`: the screen at the counter. `cd kiosk && node --test`

`handle(store, method, path, body, now)` in `api/service.py` is the whole HTTP contract. The dashboard and the kiosk call it through a `send(method, path, body)` function that resolves to `{ status, body }`.
MD
cat > api/store.py <<'PY'
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS parcels (
    id INTEGER PRIMARY KEY,
    recipient TEXT NOT NULL,
    shelf TEXT NOT NULL,
    collected_at INTEGER
);
"""


class Store:
    def __init__(self, path=":memory:"):
        self.db = sqlite3.connect(path)
        self.db.row_factory = sqlite3.Row
        self.db.executescript(SCHEMA)

    def add_parcel(self, recipient, shelf):
        with self.db:
            return self.db.execute(
                "INSERT INTO parcels (recipient, shelf) VALUES (?, ?)", (recipient, shelf)
            ).lastrowid

    def parcel(self, parcel_id):
        row = self.db.execute("SELECT * FROM parcels WHERE id = ?", (parcel_id,)).fetchone()
        return dict(row) if row else None

    def waiting(self):
        rows = self.db.execute("SELECT * FROM parcels WHERE collected_at IS NULL ORDER BY id")
        return [dict(row) for row in rows]

    def collect(self, parcel_id, now):
        with self.db:
            return self.db.execute(
                "UPDATE parcels SET collected_at = ? WHERE id = ? AND collected_at IS NULL",
                (now, parcel_id),
            ).rowcount == 1
PY
cat > api/service.py <<'PY'
import re


def problem(status, code):
    return status, {"error": code}


def handle(store, method, path, body, now):
    if (method, path) == ("GET", "/parcels"):
        return 200, {"parcels": store.waiting()}
    if (method, path) == ("POST", "/parcels"):
        recipient = (body.get("recipient") or "").strip()
        shelf = (body.get("shelf") or "").strip()
        if not recipient or not shelf:
            return problem(422, "missing_field")
        return 201, {"id": store.add_parcel(recipient, shelf)}
    match = re.fullmatch(r"/parcels/(\d+)/collect", path)
    if match and method == "POST":
        parcel_id = int(match.group(1))
        if not store.parcel(parcel_id):
            return problem(404, "unknown_parcel")
        if not store.collect(parcel_id, now):
            return problem(409, "already_collected")
        return 200, {"id": parcel_id}
    return problem(404, "not_found")
PY
cat > api/tests/test_service.py <<'PY'
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from service import handle
from store import Store


class ServiceTest(unittest.TestCase):
    def setUp(self):
        self.store = Store()

    def send(self, method, path, body=None, now=1000):
        return handle(self.store, method, path, body or {}, now)

    def test_a_collected_parcel_leaves_the_list(self):
        _, created = self.send("POST", "/parcels", {"recipient": "Ana", "shelf": "B2"})
        self.assertEqual(self.send("POST", f"/parcels/{created['id']}/collect")[0], 200)
        self.assertEqual(self.send("GET", "/parcels"), (200, {"parcels": []}))

    def test_a_parcel_is_collected_once(self):
        _, created = self.send("POST", "/parcels", {"recipient": "Ana", "shelf": "B2"})
        self.send("POST", f"/parcels/{created['id']}/collect")
        status, body = self.send("POST", f"/parcels/{created['id']}/collect")
        self.assertEqual((status, body["error"]), (409, "already_collected"))


if __name__ == "__main__":
    unittest.main()
PY
for app in dashboard kiosk; do
  echo "{ \"name\": \"$app\", \"private\": true, \"type\": \"module\", \"scripts\": { \"test\": \"node --test\" } }" > $app/package.json
done
cat > dashboard/parcels.js <<'JS'
export async function parcelRows(send) {
  const { status, body } = await send("GET", "/parcels");
  if (status !== 200) throw new Error(`GET /parcels answered ${status}`);
  return body.parcels.map((p) => `${p.id}  ${p.recipient}  ${p.shelf}`);
}
JS
cat > dashboard/test/parcels.test.js <<'JS'
import assert from "node:assert/strict";
import test from "node:test";
import { parcelRows } from "../parcels.js";

test("lists each waiting parcel with its shelf", async () => {
  const send = async () => ({ status: 200, body: { parcels: [{ id: 4, recipient: "Ana", shelf: "B2" }] } });
  assert.deepEqual(await parcelRows(send), ["4  Ana  B2"]);
});
JS
cat > kiosk/screen.js <<'JS'
export const start = { name: "enter-number", digits: "" };

export function press(screen, key) {
  if (screen.name !== "enter-number") return start;
  if (key === "clear") return start;
  return { ...screen, digits: screen.digits + key };
}

export async function submit(screen, send) {
  const { status } = await send("POST", `/parcels/${screen.digits}/collect`);
  if (status === 200) return { name: "done" };
  if (status === 404) return { name: "error", message: "We do not know this number." };
  if (status === 409) return { name: "error", message: "This parcel was already collected." };
  return { name: "error", message: "Ask the staff for help." };
}
JS
cat > kiosk/test/screen.test.js <<'JS'
import assert from "node:assert/strict";
import test from "node:test";
import { press, start, submit } from "../screen.js";

test("typing a number and submitting it collects the parcel", async () => {
  const calls = [];
  const send = async (...call) => (calls.push(call), { status: 200, body: {} });
  const screen = ["1", "2"].reduce(press, start);
  assert.deepEqual(await submit(screen, send), { name: "done" });
  assert.deepEqual(calls, [["POST", "/parcels/12/collect"]]);
});
JS
cat > issues/7.md <<'MD'
# Collect parcels with a pickup code

## Problem

The kiosk asks for the parcel number. The numbers count up, so anyone can type a neighbour's number and take the parcel. Staff also cannot stop a collection when a recipient reports a lost message.

## Solution

Staff create a pickup code for a parcel and send it to the recipient. The kiosk asks for the code instead of the number.

## Requirements

**Codes**

1. A code has 8 digits, is random, and may start with 0.
2. A code works once and for 48 hours. A new code for the same parcel replaces the old one.
3. The service stores only a hash of the code. The code appears once, in the answer that creates it.
4. Staff can cancel a code. The parcel stays on the shelf.
5. After 5 wrong codes within 10 minutes, the service refuses every code for 10 minutes, right ones included.
6. A wrong, used, replaced, cancelled, or expired code gives the same answer, so that nobody can learn which codes exist.

**Dashboard**

7. Each row shows whether the parcel has no code, a valid code with the hours left, or an expired one.
8. Staff can create a code, see it once in two groups of 4 digits, replace it, and cancel it.
9. Creating a code for a parcel that was collected in the meantime shows a message and refreshes the list.

**Kiosk**

10. The kiosk takes exactly 8 digits, shows them in two groups of 4, and has a key that deletes the last digit.
11. A refused code clears the digits and says to try again or ask the staff.
12. While the service refuses every code, the kiosk says how many minutes are left and takes no digits.
13. After 30 seconds without a key press, the kiosk returns to its start screen.

## Order of work

Each step is one PR and can be merged alone.

1. **Service.** Codes in the store, the endpoints that create, cancel, and redeem them, and the limit. `POST /parcels/<id>/collect` stays for the staff.
2. **Dashboard.** Requirements 7 to 9, on top of step 1.
3. **Kiosk.** Requirements 10 to 13, on top of step 1. It stops calling `/parcels/<id>/collect`.

Every step brings its own tests and updates the README where it describes what changed.
MD
