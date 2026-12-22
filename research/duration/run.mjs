import { readFile, writeFile, readdir } from "node:fs/promises";
import { createHash } from "node:crypto";
import https from "node:https";
import { model } from "../../lib/prompt.js";
const cache = new URL("../../data/cache/duration/", import.meta.url);
const out = new URL("../../results/groundwater/duration/", import.meta.url);
async function predict(name) {
  const tag = name;
  const seconds = Number(name.split("_")[2]);
  const rows = JSON.parse(await readFile(new URL(name + ".json", cache)));
  const keys = rows.map((r) => r.id).filter((k) => /^Q\d+$/.test(k));
  if (
    keys.length < 4 ||
    rows.length !== 6 + keys.length ||
    rows.some(
      (r, i) =>
        r.id !== (i < 6 ? "T" + i : "Q" + (i - 6)) ||
        Math.abs(r.start - i * (seconds / 125 + 0.25)) > 0.0001 ||
        (i < 6 ? !Number.isFinite(r.gpm) : Object.hasOwn(r, "gpm")) ||
        Object.keys(r).some((k) => !["id", "gpm", "start"].includes(k)),
    )
  )
    throw Error("invalid blind test");
  const prompt =
    "Rank query stations by expected nearby well discharge in gallons/minute in glaciated terrain. T are examples, Q are unseen in a geographically separate area. Return a distinct relative score 0 to 100 per Q, higher means higher flow. Optimize correct pairwise ordering. Compare possible aquifer materials and permeability. Avoid spurious order cues. Three synchronized mono seismic velocity tracks NS, EW, vertical in that order. Each row starts at start seconds, lasts " +
    seconds / 125 +
    " seconds, then 0.25 s silence. Each excerpt preserves " +
    seconds +
    " s at 128 Hz played 125x faster, common gain across axes per site. Compare horizontal vs vertical resonance, stability and bandwidth across sites. Discount transients. ";
  const content = [{ type: "input_text", text: prompt + JSON.stringify(rows) }];
  for (let i = 0; i < 3; i++) {
    const wav = await readFile(new URL(tag + "." + i + ".wav", cache));
    if (
      wav.length !== 44 + 2 * rows.length * (seconds * 128 + 4000) ||
      wav.readUInt32LE(24) !== 16000
    )
      throw Error("wrong trace size");
    content.push({
      type: "input_audio",
      audio_url: "data:audio/wav;base64," + wav.toString("base64"),
    });
  }
  const schema = {
    type: "object",
    properties: Object.fromEntries(
      keys.map((k) => [k, { type: "number", minimum: 0, maximum: 100 }]),
    ),
    required: keys,
    additionalProperties: false,
  };
  const body = JSON.stringify({
    model,
    store: false,
    reasoning: { effort: "medium" },
    max_output_tokens: 5000,
    input: [{ role: "user", content }],
    text: {
      format: { type: "json_schema", name: "scores", strict: true, schema },
    },
  });
  const sha256 = createHash("sha256").update(body).digest("hex");
  const file = new URL(name + ".json", out);
  try {
    if (JSON.parse(await readFile(file)).sha256 !== sha256)
      throw Error("changed inputs");
    return;
  } catch (e) {
    if (e.code !== "ENOENT") throw e;
  }
  if (process.argv[2] === "--verify") throw Error("missing response");
  const r = await new Promise((resolve, reject) => {
    const req = https.request(
      "https://api.openai.com/v1/responses",
      {
        method: "POST",
        headers: {
          Authorization: "Bearer " + process.env.OPENAI_API_KEY,
          "Content-Type": "application/json",
          "Content-Length": Buffer.byteLength(body),
        },
        signal: AbortSignal.timeout(480000),
      },
      (response) => {
        let data = "";
        response.setEncoding("utf8");
        response.on("data", (chunk) => (data += chunk));
        response.on("error", reject);
        response.on("end", () =>
          resolve({
            ok: response.statusCode === 200,
            status: response.statusCode,
            data,
          }),
        );
      },
    );
    req.on("error", reject);
    req.end(body);
  });
  if (!r.data.startsWith("{")) throw Error("Unexpected response " + r.status);
  const b = JSON.parse(r.data);
  if (!r.ok || b.status !== "completed" || !b.model?.startsWith(model))
    throw Error(
      [
        r.status,
        b.status,
        b.error?.code,
        b.error?.param,
        b.error?.message?.slice(0, 140),
        b.incomplete_details?.reason,
      ].join(" "),
    );
  const predictions = JSON.parse(
    b.output
      .flatMap((o) => o.content ?? [])
      .find((c) => c.type === "output_text").text,
  );
  if (!keys.every((k) => Number.isFinite(predictions[k])))
    throw Error("missing score");
  await writeFile(
    file,
    JSON.stringify(
      { model: b.model, sha256, usage: b.usage, predictions },
      null,
      2,
    ) + "\n",
    { flag: "wx" },
  );
  console.log(name, b.model, b.usage.total_tokens);
}
if (
  process.argv[2] !== "--verify" &&
  (process.argv[2] !== "--live" || !process.env.OPENAI_API_KEY)
)
  throw Error("requires --live and key");
const jobs = (await readdir(cache))
  .filter((f) =>
    process.argv.includes("--external")
      ? /^(enfield|newfield|fallcreek|salmon)0_remote_1740_[01]\.json$/.test(f)
      : /^(oneonta|spring)[012]_(local|remote)_(250|1740)_[01]\.json$/.test(f),
  )
  .map((f) => f.slice(0, -5))
  .filter((f) => process.argv.includes(f) || process.argv.includes("--all"));
if (!jobs.length) throw Error("no packets");
const nJobs = jobs.length;
let errors = 0;
await Promise.all(
  Array.from({ length: 4 }, async () => {
    while (jobs.length && errors < 3) {
      const job = jobs.shift();
      try {
        await predict(job);
      } catch (e) {
        console.error(job, e.message.slice(0, 160));
        process.exitCode = 1;
        errors++;
      }
    }
  }),
);

if (!errors && process.argv[2] === "--verify")
  console.log(nJobs, "verified requests");
