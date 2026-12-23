// Ask GPT-6.3 Astra to read anonymous resonance pictures.
// node --env-file=../../.env read.mjs known|unused
// Sends the picture, the lettered candidates and a rough thickness from maps. No names, places or answers.
import { mkdir, readFile, writeFile } from "node:fs/promises";
import https from "node:https";

const MODEL = "gpt-6.3-astra";
const LETTERS = "ABCDEFGHIJ";
const folder = new URL(`../../data/cache/landscape/pictures_${process.argv[2]}/`, import.meta.url);
const key = JSON.parse(await readFile(new URL("key.json", folder)));
await mkdir(new URL("astra/", folder), { recursive: true });

const RULES = `You read ambient-vibration H/V curves (30-minute three-axis recordings) as an experienced USGS hydrogeophysicist mapping sediment thickness over bedrock in glaciated valleys of New York.
The top panel is the median H/V ratio (blue) with its spread and the two halves of the recording; the red line marks H/V = 2. The lower panel shows horizontal and vertical levels.
Choose the lettered peak that is the fundamental resonance of soft sediment over bedrock. Consider: a clear, repeatable peak above 2; a dip in the vertical level (eye shape) near the peak; a trough at roughly twice the peak frequency; narrow spikes shared by all components are machinery, not ground; the fundamental is usually the lowest-frequency clear strong peak, higher peaks can be overtones or shallow layers; slow rises below about 0.5 Hz are usually wind, tilt or deep structure.
`;

function hint({ thick: [thin, middle, deep] }) {
  const hz = (feet) => ((367 / feet) ** (1 / 1.04)).toFixed(1);
  return `Terrain and geology maps alone suggest the sediment is about ${middle} ft thick (plausible ${thin} to ${deep} ft, often wrong). Thickness relates to peak frequency by thickness_ft = 367 * f^-1.04, so expect very roughly ${hz(deep)} to ${hz(thin)} Hz. Let a clear peak overrule this.\n`;
}

function post(body) {
  return new Promise((resolve, reject) => {
    const headers = {
      Authorization: `Bearer ${process.env.OPENAI_API_KEY}`,
      "Content-Type": "application/json",
      "Content-Length": Buffer.byteLength(body),
    };
    const options = { method: "POST", headers, signal: AbortSignal.timeout(180000) };
    const q = https.request("https://api.openai.com/v1/responses", options, (r) => {
      let text = "";
      r.setEncoding("utf8");
      r.on("data", (c) => (text += c));
      r.on("error", reject);
      r.on("end", () =>
        r.statusCode === 200
          ? resolve(JSON.parse(text))
          : reject(new Error(`${r.statusCode} ${text.slice(0, 160)}`)),
      );
    });
    q.on("error", reject);
    q.end(body);
  });
}

async function read(k) {
  const file = new URL(`astra/${k.id}.json`, folder);
  if (await readFile(file).catch(() => null)) return null;
  const letters = k.freq.map((_, i) => LETTERS[i]);
  const chance = { type: "number", minimum: 0, maximum: 1 };
  const strict = { type: "object", additionalProperties: false };
  const schema = {
    ...strict,
    required: ["probability", "best", "clarity"],
    properties: {
      probability: {
        ...strict,
        required: letters,
        properties: Object.fromEntries(letters.map((l) => [l, chance])),
      },
      best: { type: "string", enum: letters },
      clarity: chance,
    },
  };
  const list = letters.map((l, i) => `${l} ${k.freq[i]} Hz (H/V ${k.height[i]})`).join(", ");
  const text = `${RULES}${hint(k)}Candidates: ${list}. Give the probability that each is the fundamental, the best letter, and how clear the case is.`;
  const png = (await readFile(new URL(`${k.id}.png`, folder))).toString("base64");
  const body = JSON.stringify({
    model: MODEL,
    store: false,
    reasoning: { effort: "medium" },
    max_output_tokens: 4000,
    input: [
      {
        role: "user",
        content: [
          { type: "input_text", text },
          { type: "input_image", image_url: `data:image/png;base64,${png}` },
        ],
      },
    ],
    text: { format: { type: "json_schema", name: "pick", strict: true, schema } },
  });
  for (let attempt = 1; ; attempt++) {
    try {
      const { output, usage } = await post(body);
      const said = output.filter((o) => o.type === "message").at(-1).content[0].text;
      await writeFile(file, JSON.stringify({ id: k.id, ...JSON.parse(said), usage }));
      return usage;
    } catch (e) {
      if (attempt === 4) throw e;
      await new Promise((r) => setTimeout(r, 2000 * attempt));
    }
  }
}

const used = { requests: 0, input: 0, output: 0 };
const queue = [...key];
async function worker() {
  while (queue.length) {
    const usage = await read(queue.shift());
    if (!usage) continue;
    used.requests++;
    used.input += usage.input_tokens;
    used.output += usage.output_tokens;
  }
}
await Promise.all(Array.from({ length: 12 }, worker));
console.log(used);
