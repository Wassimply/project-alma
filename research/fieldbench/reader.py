"""Optional offline Gemma 4 scoring via a locally installed Ollama. Never pulls models."""

import base64
import csv
import hashlib
import http.client
import json
import sys
import time
from pathlib import Path

DIR = Path(__file__).resolve().parent
ROOT = DIR.parents[1]
INPUT = ROOT / "data/cache/round8/inputs"
LOG = ROOT / "results/groundwater/fieldbench/reader.json"
MODEL = "gemma4:latest"
TEXT = {
    "vision": "You are assessing groundwater salinity from an airborne resistivity section in alluvial sediments. "
    "Each column is a nearby sounding. The centre column at the screen row is the target well interval. "
    "Higher resistivity can favour lower salinity, though clay or dry material may confound it. "
    "Use the section to estimate the probability in percent (integer 0 to 100) that sampled water TDS is at most "
    "2000 mg/L. Give your best probability as score, without explanation.",
    "audio": "This is three ground velocity channels at one station, each played 80 times faster. "
    "First vertical, then north, then east, each 7.5 seconds. Estimate the strongest sustained horizontal "
    "resonance relative to the vertical, ignoring momentary spikes. Divide the heard frequency by 80. "
    "Output the physical peak between 1 and 40 Hz in tenths of a Hz as integer score (10 to 400). "
    "For example, 320 Hz at playback gives score 40.",
}
OPTIONS = {"seed": 82026, "temperature": 0, "num_predict": 40, "num_ctx": 4096}


def api(path, data=None):
    conn = http.client.HTTPConnection("127.0.0.1", 11434, timeout=240)
    try:
        conn.request(
            "POST" if data is not None else "GET",
            "/api/" + path,
            json.dumps(data) if data is not None else None,
            {"Content-Type": "application/json"},
        )
        reply = conn.getresponse()
        payload = json.loads(reply.read())
        if reply.status != 200 or "error" in payload:
            raise ValueError(str(payload.get("error", "failed"))[:250])
        return payload
    finally:
        conn.close()


def run():
    model = next(m for m in api("tags")["models"] if m["name"] == MODEL)
    if "remote_host" in model or "remote_model" in model:
        raise ValueError("Local model required")
    assert {"vision", "audio"}.issubset(api("show", {"model": MODEL})["capabilities"])
    info = {
        "model": MODEL,
        "digest": model["digest"],
        "details": model["details"],
        "version": api("version")["version"],
        "prompts": TEXT,
        "settings": OPTIONS,
        "index": hashlib.sha256((INPUT / "index.csv").read_bytes()).hexdigest(),
    }
    result = {"info": info, "rows": []}
    dest = INPUT / "scores.json"
    if dest.exists():
        result = json.loads(dest.read_text())
        if info != result["info"]:
            raise ValueError("Existing reader run used another configuration.")
    seen = {row["file"] for row in result["rows"]}
    with open(INPUT / "index.csv") as f:
        cards = list(csv.DictReader(f))
    for row in cards:
        task = row["task"]
        if row["file"] in seen:
            continue
        payload = (INPUT / row["file"]).read_bytes()
        assert hashlib.sha256(payload).hexdigest() == Path(row["file"]).stem
        lo, hi = (10, 400) if task == "audio" else (0, 100)
        schema = {
            "type": "object",
            "properties": {"score": {"type": "integer", "minimum": lo, "maximum": hi}},
            "required": ["score"],
            "additionalProperties": False,
        }
        req = {
            "model": MODEL,
            "stream": False,
            "think": False,
            "options": OPTIONS,
            "format": schema,
            "messages": [
                {"role": "user", "content": TEXT[task], "images": [base64.b64encode(payload).decode()]}
            ],
        }
        t = time.monotonic()
        response = api("chat", req)
        assert response["model"] == MODEL
        try:
            score = json.loads(response["message"]["content"])["score"]
            valid = isinstance(score, int) and lo <= score <= hi
        except (KeyError, ValueError, TypeError):
            valid = False
        result["rows"].append(
            {
                "file": row["file"],
                "score": score if valid else None,
                "input_tokens": response.get("prompt_eval_count"),
                "duration_ms": round((time.monotonic() - t) * 1000),
            }
        )
        dest.with_suffix(".partial").write_text(json.dumps(result, indent=2) + "\n")
        dest.with_suffix(".partial").replace(dest)
        print(
            len(result["rows"]),
            task,
            valid,
            response.get("prompt_eval_count"),
            round(time.monotonic() - t, 2),
            flush=True,
        )
        if "--smoke" in sys.argv and len(result["rows"]) >= 2:
            return
    assert len(cards) == len(result["rows"])
    if not LOG.exists():
        LOG.write_bytes(dest.read_bytes())
    else:
        print("Separate replay saved in cache. Preserved original readings.")


if __name__ == "__main__":
    run()
