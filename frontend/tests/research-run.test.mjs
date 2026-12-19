import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { test } from "node:test";
import { createResearchRun } from "../app/lib/api.ts";

test("research retries use the full project and topic within the API key limit", async (t) => {
  t.mock.method(globalThis, "fetch", async (_, request) => Response.json(JSON.parse(request.body)));
  const project = "Research";
  const prefix = "Compare regional energy costs and storage capacity. ".repeat(3);
  const first = await createResearchRun(prefix + "India", project);
  const second = await createResearchRun(prefix + "Canada", project);
  const retry = await createResearchRun(prefix + "India", project);
  const other = await createResearchRun(prefix + "India", "Another project");

  assert.notEqual(first.idempotency_key, second.idempotency_key);
  assert.equal(first.idempotency_key, retry.idempotency_key);
  assert.notEqual(first.idempotency_key, other.idempotency_key);
  assert.equal(second.topic, prefix + "Canada");
  const longest = await createResearchRun("界".repeat(4000), "X".repeat(160));
  assert.ok(longest.idempotency_key.length > 0 && longest.idempotency_key.length <= 120);
});

test("HTTP development without SubtleCrypto preserves the same retry keys", async (t) => {
  t.mock.method(globalThis, "fetch", async (_, request) => Response.json(JSON.parse(request.body)));
  const project = "Energy";
  const prefix = "Compare energy storage costs across regions. ".repeat(4);
  const expected = createHash("sha256").update(JSON.stringify([project, prefix + "India"])).digest("hex");
  const original = Object.getOwnPropertyDescriptor(globalThis, "crypto");
  t.after(() => Object.defineProperty(globalThis, "crypto", original));
  Object.defineProperty(globalThis, "crypto", { configurable: true, value: {} });

  const retry = await createResearchRun(prefix + "India", project);
  const other = await createResearchRun(prefix + "Canada", project);
  assert.equal(retry.idempotency_key, expected);
  assert.notEqual(other.idempotency_key, expected);
});
