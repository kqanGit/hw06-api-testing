#!/usr/bin/env node
// Runs the HW06 Newman suites and writes HTML + JSON reports to reports/newman/.
// Usage: node tools/run-tests.js <api1|api2|api3|ci|all>
// Env:   STUDENT_ID (overrides studentId), BASE_URL (overrides baseUrl)
const path = require("path");
const fs = require("fs");
const newman = require("newman");

const ROOT = path.resolve(__dirname, "..");
const COLLECTION = path.join(ROOT, "postman", "HW06-EShop.postman_collection.json");
const ENVIRONMENT = path.join(ROOT, "postman", "local.postman_environment.json");
const DATA = (n) => path.join(ROOT, "postman", "data", `api${n}.csv`);
const OUT = path.join(ROOT, "reports", "newman");
const CI_FLOW = JSON.parse(fs.readFileSync(path.join(ROOT, "postman", "data", "ci", "flow-items.json"), "utf8"));

// Each run = 00-Setup + one folder. DD runs iterate over the data file (setup repeats per row).
const RUNS = {
  api1: [
    { name: "API1-DD", folders: ["00-Setup", "API1-DD"], data: DATA(1) },
    { name: "API1-Flow", folders: ["00-Setup", "API1-Flow"] },
  ],
  api2: [
    { name: "API2-DD", folders: ["00-Setup", "API2-DD"], data: DATA(2) },
    { name: "API2-Flow", folders: ["00-Setup", "API2-Flow"] },
  ],
  api3: [
    { name: "API3-DD", folders: ["00-Setup", "API3-DD"], data: DATA(3) },
    { name: "API3-Flow", folders: ["00-Setup", "API3-Flow"] },
  ],
  // CI suite = every test case whose final status is Pass (built from apis/*/test-cases.csv):
  // DD rows from postman/data/ci/api<n>.csv, Flow requests listed in postman/data/ci/flow-items.json.
  ci: [1, 2, 3].flatMap((n) => [
    { name: `CI-API${n}-DD`, folders: ["00-Setup", `API${n}-DD`], data: path.join(ROOT, "postman", "data", "ci", `api${n}.csv`) },
    { name: `CI-API${n}-Flow`, folders: ["00-Setup", ...CI_FLOW[String(n)]] },
  ]),
};
RUNS.all = [...RUNS.api1, ...RUNS.api2, ...RUNS.api3];

function run(spec) {
  const envVar = [];
  if (process.env.STUDENT_ID) envVar.push({ key: "studentId", value: process.env.STUDENT_ID });
  if (process.env.BASE_URL) envVar.push({ key: "baseUrl", value: process.env.BASE_URL });
  return new Promise((resolve, reject) => {
    newman.run(
      {
        collection: COLLECTION,
        environment: ENVIRONMENT,
        folder: spec.folders,
        iterationData: spec.data,
        envVar,
        reporters: ["cli", "htmlextra", "json"],
        reporter: {
          htmlextra: {
            export: path.join(OUT, `${spec.name}.html`),
            title: `HW06 – ${spec.name}`,
            logs: true, // console output (X-Student-Id) shown in the HTML report
            showEnvironmentData: false,
          },
          json: { export: path.join(OUT, `${spec.name}.json`) },
        },
      },
      (err, summary) => {
        if (err) return reject(err);
        const failures = summary.run.failures.length;
        resolve({ name: spec.name, failures, error: summary.error });
      },
    );
  });
}

(async () => {
  const target = (process.argv[2] || "").toLowerCase();
  if (!RUNS[target]) {
    console.error("Usage: node tools/run-tests.js <api1|api2|api3|ci|all>");
    process.exit(2);
  }
  fs.mkdirSync(OUT, { recursive: true });
  const results = [];
  for (const spec of RUNS[target]) results.push(await run(spec));
  console.log("\n=== Summary ===");
  for (const r of results) console.log(`${r.name}: ${r.failures} failure(s) -> reports/newman/${r.name}.html`);
  process.exit(results.some((r) => r.failures > 0 || r.error) ? 1 : 0);
})().catch((e) => {
  console.error(e);
  process.exit(1);
});
