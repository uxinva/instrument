"""Build a self-contained HTML page with the history of every candidate item (step 04).

Writes output/item-history.html: one page, no external files or libraries, that can be opened
in any browser or published on the repository site (GitHub Pages). It shows the 99 candidate
items (95 of the merged pool, 2 added in the cognitive interviews, 2 attention checks) with
their presence at the 6 stages reported in the paper (Table tab:item-flow), and, for each item, its
wording at each stage, the team's decisions (labelled with the detailed step where they were taken:
internal review, pilot, interview rounds 1 and 2, final team revision), the expert survey 2 ratings, the EFA loading, the screening decision and whether it
is in the validated scale. Items can be searched by code or words and filtered.

Reads the same files as item_flow.py and item_lookup.py (see item_tracking.py).

Run from the repository root (after data/prepare_item_sources.py):
    python phase1-item-development/04_item-flow/item_history_page.py

Team version (not published): with --team, the page also shows the origin of each item: the expert
suggestion (P0), the UEQ+ item (P1), the questionnaire, subscale and item (P2), and the literature terms and
their papers (P3). It reads tmp-data/item-origins-team.csv (written by data/prepare_item_sources.py from the
restricted team sheets) and data/raw/literature-term-papers.csv, and writes
phase1-item-development/tmp-data/item-history-team.html, which is not committed (tmp-data/ is in .gitignore).
The excerpts of the papers are never shown.
    python phase1-item-development/04_item-flow/item_history_page.py --team
"""

from __future__ import annotations

import argparse
import html
import json
import sys
from datetime import date
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from item_tracking import (FACTOR_NAMES, PAPER_STAGE_LABELS, RAW, SOURCE_NAMES,  # noqa: E402
                           available_stages, paper_stages, trajectory)

OUT = Path(__file__).resolve().parent / "output" / "item-history.html"
TMP = Path(__file__).resolve().parent.parent / "tmp-data"
OUT_TEAM = TMP / "item-history-team.html"
DERIVED_FROM = {"P40-26-A": "P0-26", "P40-26-B": "P0-26"}
# Short names of the detailed steps (item_tracking.STAGE_LABELS), used to label the decisions grouped
# under a reported stage.
STEP_NAMES = {1: "Merged pool", 2: "Internal review", 3: "Pilot", 4: "Expert survey 2", 5: "Interview round 1",
              6: "Interview round 2", 7: "Final team revision", 8: "Exploratory survey", 9: "EFA screening",
              10: "Item reduction"}


def clean(v):
    if v is None or (isinstance(v, float) and pd.isna(v)):
        return None
    if hasattr(v, "item"):
        v = v.item()
    return v


def detailed_steps(r: pd.Series, h: pd.DataFrame, stages: list[int]) -> dict[int, dict]:
    """Presence, wording and decision of one item at each detailed stage."""
    out = {}
    for s in stages:
        present = bool(r.get(f"stage_{s}", False))
        text, decision = "", ""
        if s <= 8 and s in h.index:
            text = "" if pd.isna(h.at[s, "text"]) else str(h.at[s, "text"])
            decision = "" if pd.isna(h.at[s, "decision"]) else str(h.at[s, "decision"])
        was_in = bool(r.get(f"stage_{s - 1}", False)) if s > 1 else present
        if s <= 8 and not decision and present != was_in:
            if not present:
                decision = "removed (mode ≤ 3 in expert survey 2)" if s == 4 else "removed"
            else:
                earlier = any(r.get(f"stage_{k}", False) for k in range(1, s - 1))
                decision = "brought back" if earlier else "added"
        if r["source"] == "P9" and s >= 8:
            decision = "attention check, not analysed" if s == 9 else ""
        elif s == 8 and r.get("stage_7") and not present:
            decision = "not shown to the participants by an error in the survey"
        elif s == 9:
            if r.get("stage_8") and not present:
                decision = f"excluded: {clean(r.get('screening_reason')) or ''}"
            elif present:
                decision = "retained in the screening"
        elif s == 10:
            if present:
                text = str(r["validation_wording"])
            elif r.get("stage_9"):
                decision = "not selected in the item reduction"
        out[s] = {"in": present, "text": text if present else "", "dec": decision}
    return out


def build_records() -> tuple[list[dict], list[int]]:
    traj = trajectory()
    hist = pd.read_csv(RAW / "item-history.csv")
    stages, shown = available_stages(), paper_stages()
    records = []
    for _, r in traj.iterrows():
        item = r["item"]
        det = detailed_steps(r, hist[hist["item"] == item].set_index("stage_order"), stages)
        steps, prev, before = [], None, 0
        for n, p in enumerate(shown, start=1):
            group = [d for d in stages if before < d <= p]
            before = p
            present = det[p]["in"]
            text = next((det[d]["text"] for d in reversed(group) if det[d]["text"]), "") if present else ""
            decs = [(d, det[d]["dec"]) for d in group if det[d]["dec"]]
            decision = "; ".join(f"{STEP_NAMES[d]}: {x}" if len(group) > 1 else x for d, x in decs)
            changed = bool(present and text and (prev is None or text.strip(" .").lower() != prev.strip(" .").lower()))
            if present and text:
                prev = text
            steps.append({"s": n, "in": present, "text": text if changed else "", "same": present and not changed,
                          "dec": decision})
        present_at = [st["s"] for st in steps if st["in"]]
        records.append({
            "item": item, "key": r["key"], "src": r["source"],
            "srcName": SOURCE_NAMES.get(r["source"], r["source"]),
            "derived": DERIVED_FROM.get(item),
            "topic": clean(r["topic"]) or "", "concept": "" if clean(r["concept"]) in (None, "__") else r["concept"],
            "optional": bool(r["optional_in_pool"]),
            "first": min(present_at) if present_at else None, "last": max(present_at) if present_at else None,
            "final": bool(r["in_final_scale"]),
            "wording": prev or "",
            "steps": steps,
            "es2": None if pd.isna(r.get("es2_mode")) else {
                "mode": int(r["es2_mode"]), "tie": bool(r["es2_mode_tie"]), "median": clean(r["es2_median"]),
                "mean": clean(r["es2_mean"]), "comments": int(r["es2_comments"])},
            "efa": None if pd.isna(r.get("efa_factor")) else {
                "factor": FACTOR_NAMES.get(r["efa_factor"], r["efa_factor"]), "loading": clean(r["efa_loading"]),
                "second": clean(r["efa_second_loading"]), "secondFactor": clean(r["efa_second_factor"]),
                "missing": clean(r["missing_pct"]), "decision": clean(r["screening_decision"]),
                "reason": clean(r["screening_reason"]) or ""},
            "val": None if not r["in_final_scale"] else {
                "factor": r["validation_factor"], "short": r["validation_short_name"]},
        })
    return records, list(range(1, len(shown) + 1))


def _s(v) -> str:
    return "" if v is None or (isinstance(v, float) and pd.isna(v)) else str(v).strip()


def origins() -> dict[str, dict]:
    """Origin of each item for the team version (restricted texts included; excerpts never)."""
    path = TMP / "item-origins-team.csv"
    if not path.exists():
        sys.exit(f"Missing {path}: run data/prepare_item_sources.py first (needs the restricted team sheets).")
    o = pd.read_csv(path, dtype=str).fillna("")
    papers = pd.read_csv(RAW / "literature-term-papers.csv", dtype=str).fillna("")
    terms = pd.read_csv(RAW / "literature-llm-classification.csv", dtype=str).fillna("")[["term_id", "term"]]
    lit = papers.merge(terms, on="term_id", how="left").set_index("term_id")
    out = {}
    for _, r in o.iterrows():
        src = r["item"][:2]
        rec = {"kind": src, "text": r["origin_text"]}
        if src == "P0":
            rec["answers"] = r["task2_answers"]
        elif src == "P1":
            rec.update(scale=r["ueqplus_scale"], item=r["ueqplus_item"], pair=r["ueqplus_pair"])
        elif src == "P2":
            rec.update(scale=r["questionnaire"], sub=r["subscale"], item=r["questionnaire_item"])
        elif src == "P3":
            ids = [i for i in r["literature_terms"].split() if i in lit.index]
            by_paper: dict[str, dict] = {}
            for i in ids:
                x = lit.loc[i]
                key = x["paper"] or "(paper not recorded)"
                p = by_paper.setdefault(key, {"title": key, "venue": x["venue"], "year": x["year"],
                                              "doi": x["doi"], "terms": []})
                if _s(x["term"]):
                    p["terms"].append(_s(x["term"]))
            rec.update(n=len(ids), rule=r["literature_rule"],
                       papers=sorted(by_paper.values(), key=lambda p: (-len(p["terms"]), p["title"])))
        out[r["item"]] = rec
    return out


PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>History of the candidate items – UX scale for visual analytics</title>
<style>
:root{--bg:#fbfaf7;--fg:#1d1d1b;--muted:#6b6a64;--line:#e3e0d8;--card:#fff;--accent:#2f5d8a;--accent-soft:#e6eef6;
--in:#2f5d8a;--out:#d8d4ca;--final:#2e7d4f;--final-soft:#e3f1e8;--removed:#9a3b2e;--removed-soft:#f6e6e2;--mark:#fff3bf}
@media (prefers-color-scheme:dark){:root{--bg:#17181a;--fg:#e8e6e1;--muted:#a19f98;--line:#2d2f33;--card:#1f2124;
--accent:#8fb4dc;--accent-soft:#233140;--in:#8fb4dc;--out:#3a3d42;--final:#7cc79a;--final-soft:#1f3328;--removed:#e39a8c;
--removed-soft:#3a2522;--mark:#5a4b12}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
header{padding:28px 24px 8px;max-width:1180px;margin:0 auto}
h1{font-size:24px;margin:0 0 6px;font-weight:650;letter-spacing:-.01em}
.lead{color:var(--muted);margin:0 0 4px;max-width:900px}
main{max-width:1180px;margin:0 auto;padding:8px 24px 48px}
.controls{position:sticky;top:0;z-index:5;background:var(--bg);padding:12px 0 10px;border-bottom:1px solid var(--line);
display:flex;flex-wrap:wrap;gap:10px;align-items:center}
input[type=search]{flex:1 1 280px;min-width:220px;padding:9px 12px;border:1px solid var(--line);border-radius:8px;
background:var(--card);color:var(--fg);font:inherit}
select{max-width:340px;padding:8px 10px;border:1px solid var(--line);border-radius:8px;background:var(--card);color:var(--fg);font:inherit}
.count{color:var(--muted);font-size:13px;margin-left:auto}
.legend{display:flex;flex-wrap:wrap;gap:6px 18px;font-size:12.5px;color:var(--muted);padding:10px 0 4px}
.legend b{color:var(--fg);font-weight:600}
table{width:100%;border-collapse:collapse;margin-top:6px}
th{font-size:12px;text-transform:uppercase;letter-spacing:.04em;color:var(--muted);font-weight:600;text-align:left;
padding:8px 8px;border-bottom:1px solid var(--line);white-space:nowrap}
td{padding:8px;border-bottom:1px solid var(--line);vertical-align:top}
tr.row{cursor:pointer}
tr.row:hover td{background:var(--accent-soft)}
tr.row:focus{outline:2px solid var(--accent);outline-offset:-2px}
.code{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:13.5px;white-space:nowrap}
.src{display:inline-block;font-size:11.5px;font-weight:600;padding:1px 6px;border-radius:5px;background:var(--accent-soft);color:var(--accent)}
.track{display:flex;gap:3px;align-items:center}
.dot{width:14px;height:14px;border-radius:3px;background:var(--out)}
.dot.in{background:var(--in)}
.dot.in.last-final{background:var(--final)}
.res{font-size:12.5px;font-weight:600;padding:2px 7px;border-radius:5px;white-space:nowrap}
.res.final{background:var(--final-soft);color:var(--final)}
.res.out{background:var(--removed-soft);color:var(--removed)}
.res .scl{font-weight:500}
tr.group td{font-size:12px;text-transform:uppercase;letter-spacing:.04em;color:var(--final);font-weight:600;padding:14px 8px 4px}
.wording{color:var(--fg)}
.topic{color:var(--muted);font-size:13px}
tr.detail td{background:var(--card);padding:14px 16px 18px}
.steps{width:100%;border-collapse:collapse;margin:4px 0 12px}
.steps td{border:none;border-top:1px solid var(--line);padding:6px 8px;font-size:13.5px}
.steps td.st{color:var(--muted);width:330px}
.steps td.pr{width:56px;font-weight:600}
.steps tr.no td{color:var(--muted)}
.dec{display:inline-block;font-size:12px;color:var(--muted);border:1px solid var(--line);border-radius:5px;padding:0 6px;margin-left:6px}
.facts{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:10px}
.fact.origin{grid-column:1/-1}.papers{margin:6px 0 0 18px;padding:0}.papers li{margin:4px 0}
.team{background:#fff4e5;border:1px solid #f0b46c;padding:8px 12px;border-radius:6px;margin:8px 0;font-size:14px}
.fact{border:1px solid var(--line);border-radius:8px;padding:8px 12px;font-size:13.5px}
.fact h4{margin:0 0 3px;font-size:12px;text-transform:uppercase;letter-spacing:.04em;color:var(--muted)}
mark{background:var(--mark);color:inherit;border-radius:2px}
footer{max-width:1180px;margin:0 auto;padding:0 24px 32px;color:var(--muted);font-size:12.5px}
.sr{position:absolute;left:-9999px}
@media (max-width:760px){.hide-sm{display:none}.steps td.st{width:auto}}
</style>
</head>
<body>
<header>
<h1>History of the candidate items</h1>
<p class="lead">UX scale for visual analytics systems: the __N__ candidate items from the merged item pool to the
validated 13-item scale. Search by item code (with or without hyphens, e.g. <span class="code">P0-26</span> or
<span class="code">P026</span>) or by words; click a row to see the item at every stage.</p>
</header>
<main>
<div class="controls" role="search">
<label class="sr" for="q">Search items</label>
<input id="q" type="search" placeholder="Code or words, e.g. P0-26, trust, easy to use" autocomplete="off">
<label class="sr" for="src">Source</label>
<select id="src"><option value="">All sources</option>__SRC_OPTIONS__</select>
<label class="sr" for="res">Result</label>
<select id="res"><option value="">All items</option><option value="final">In the validated scale</option>__SCALE_OPTIONS__
__RES_OPTIONS__</select>
<span class="count" id="count" aria-live="polite"></span>
</div>
<div class="legend">__LEGEND__</div>
<table>
<thead><tr><th>Item</th><th>Source</th><th>Stages 1–__S__</th><th>Result</th><th class="hide-sm">Last wording / topic</th></tr></thead>
<tbody id="rows"></tbody>
</table>
</main>
<footer>Generated on __DATE__ by <span class="code">phase1-item-development/04_item-flow/item_history_page.py</span>
from the files of the repository. Sources: P0 experts' suggestions (expert survey 1), P1 UEQ+ scales, P2 other
standardized questionnaires, P3 VA literature, P4 added in the cognitive interviews, P9 attention checks.
Expert survey 2: relevance from 1 = never to 5 = always relevant (32 experts); statements with mode ≤ 3 were removed.
The 6 stages are those of the paper; decisions taken in between (internal review, pilot, the two rounds of
cognitive interviews, the final team revision) are shown under the stage that follows them.</footer>
<script>
const DATA = __DATA__;
const STAGES = __STAGES__;
const LEVEL = {1:"never",2:"not often",3:"sometimes",4:"frequently",5:"always"};
const $ = s => document.querySelector(s);
const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const key = s => String(s).toUpperCase().replace(/[^A-Z0-9]/g, "");
let open = new Set();

function terms(){ const q = $("#q").value.trim(); return q ? q.toLowerCase().split(/\\s+/) : []; }
function hl(text){
  let t = esc(text); const ws = terms().filter(w => w.length > 1 && !/^p\\d/.test(w));
  for (const w of ws){ t = t.replace(new RegExp("(" + w.replace(/[.*+?^${}()|[\\]\\\\]/g,"\\\\$&") + ")","gi"), "<mark>$1</mark>"); }
  return t;
}
function matches(d){
  const q = $("#q").value.trim(); if (!q) return true;
  if (/^p\\s*\\d[\\d\\s-]*[a-z]?$/i.test(q)) { const k = key(q); return d.key === k || d.key.startsWith(k); }
  const o = d.origin || {};
  const hay = [d.item, d.topic, d.concept, d.wording, ...d.steps.map(s => s.text), ...d.steps.map(s => s.dec),
    o.text || "", o.item || "", o.scale || "", ...(o.papers || []).map(p => p.title + " " + p.terms.join(" "))].join(" ").toLowerCase();
  return terms().every(w => hay.includes(w));
}
function resultOf(d){
  if (d.final) return `<span class="res final">Final scale${d.val ? ` · <span class="scl">${esc(d.val.factor)}</span>` : ""}</span>`;
  if (d.src === "P9") return `<span class="res">attention check</span>`;
  if (d.last == null) return `<span class="res out">never used</span>`;
  return `<span class="res out" title="last present at stage ${d.last}">removed at stage ${d.last + 1}</span>`;
}
function track(d){
  return `<div class="track" aria-label="present at stages ${d.steps.filter(s=>s.in).map(s=>s.s).join(', ')}">` +
    d.steps.map(s => `<span class="dot ${s.in ? "in" : ""} ${s.in && d.final ? "last-final" : ""}" title="${s.s}. ${esc(STAGES[s.s])}: ${s.in ? "present" : "absent"}"></span>`).join("") + `</div>`;
}
function q(t){ return `“${hl(t)}”`; }
function originFact(d){
  const o = d.origin; let h = "";
  if (o.kind === "P0") h = `Expert suggestion (expert survey 1, Task 2${o.answers ? ", answer " + esc(o.answers) : ""}):<br>${q(o.text)}`;
  else if (o.kind === "P1") h = `UEQ+ scale <b>${esc(o.scale)}</b>, item:<br>${q(o.item)}${o.pair ? `<br>Adjective pair: ${esc(o.pair)}` : ""}`;
  else if (o.kind === "P2") h = `Questionnaire <b>${esc(o.scale)}</b>${o.sub ? `, subscale ${esc(o.sub)}` : ""}, item:<br>${q(o.item)}`;
  else if (o.kind === "P3") {
    const ps = o.papers.map(p => `<li>${p.doi ? `<a href="https://doi.org/${esc(p.doi)}" target="_blank" rel="noopener">${esc(p.title)}</a>` : esc(p.title)}` +
      `${p.venue ? ` <span class="topic">(${esc(p.venue)} ${esc(p.year)})</span>` : ""}${p.terms.length ? `<br><span class="topic">terms: ${p.terms.map(esc).join("; ")}</span>` : ""}</li>`).join("");
    h = `${o.n} literature terms (${esc(o.rule)}), from ${o.papers.length} paper${o.papers.length === 1 ? "" : "s"}:` +
      `<details${o.papers.length <= 8 ? " open" : ""}><summary>Papers and terms</summary><ul class="papers">${ps}</ul></details>`;
  }
  else if (o.kind === "P9") h = "Attention check written by the team (not a scale item).";
  return `<div class="fact origin"><h4>Where the item came from</h4>${h}</div>`;
}
function detail(d){
  const rows = d.steps.map(s => {
    let note = s.text ? `“${hl(s.text)}”` : (s.same ? `<span class="topic">same wording</span>` : "");
    if (s.dec) note += `<span class="dec">${esc(s.dec)}</span>`;
    return `<tr class="${s.in ? "" : "no"}"><td class="st">${s.s}. ${esc(STAGES[s.s])}</td><td class="pr">${s.in ? "yes" : "–"}</td><td>${note}</td></tr>`;
  }).join("");
  const facts = [];
  if (d.origin) facts.push(originFact(d));
  facts.push(`<div class="fact"><h4>${d.origin ? "Source and concept" : "Origin"}</h4>${esc(d.src)} – ${esc(d.srcName)}${d.derived ? `, derived from ${esc(d.derived)}` : ""}` +
    (d.topic ? `<br>Topic: ${hl(d.topic)}<br>Concept: ${d.concept ? hl(d.concept) : "none (topic-level item)"}` : "") +
    (d.optional ? `<br>Marked optional in the pool` : "") + `<br>Code in the surveys and phases 2–3: <span class="code">${esc(d.key)}</span></div>`);
  if (d.es2) facts.push(`<div class="fact"><h4>Expert survey 2</h4>Mode ${d.es2.mode} (${LEVEL[d.es2.mode]} relevant)${d.es2.tie ? ", two modes (first in expert order)" : ""}` +
    `<br>Median ${d.es2.median}, mean ${d.es2.mean.toFixed(2)}, ${d.es2.comments} comment${d.es2.comments === 1 ? "" : "s"}` +
    (d.es2.mode <= 3 ? `<br><b>Removed (mode ≤ 3)</b>` : "") + `</div>`);
  if (d.efa) facts.push(`<div class="fact"><h4>EFA and item reduction</h4>${esc(d.efa.factor)}, loading ${d.efa.loading.toFixed(3)}` +
    `<br>Second highest ${d.efa.second.toFixed(3)} (${esc(d.efa.secondFactor)}); missing ${d.efa.missing}%` +
    `<br>Screening: ${esc(d.efa.decision)}${d.efa.reason ? " – " + esc(d.efa.reason) : ""}</div>`);
  if (d.val) facts.push(`<div class="fact"><h4>Validated scale</h4>${esc(d.val.factor)} · <span class="code">${esc(d.val.short)}</span></div>`);
  return `<table class="steps">${rows}</table><div class="facts">${facts.join("")}</div>`;
}
function render(){
  const src = $("#src").value, res = $("#res").value;
  const list = DATA.filter(d => matches(d) && (!src || d.src === src) &&
    (!res || (res === "final" ? d.final : res.startsWith("scale:") ? (d.final && d.val && d.val.factor === res.slice(6)) :
      (!d.final && d.src !== "P9" && String(d.last + 1) === res))));
  const grouped = res === "final";
  if (grouped) list.sort((a, b) => a.val.factor.localeCompare(b.val.factor));
  const autoOpen = list.length === 1;
  let prev = null;
  $("#rows").innerHTML = list.map(d => {
    let head = "";
    if (grouped && d.val.factor !== prev) { prev = d.val.factor;
      const n = list.filter(x => x.val.factor === prev).length;
      head = `<tr class="group"><td colspan="5">${esc(prev)} scale · ${n} item${n === 1 ? "" : "s"}</td></tr>`; }
    const isOpen = autoOpen || open.has(d.item);
    const sub = d.topic ? `<div class="topic">${hl(d.topic)}${d.concept ? " · " + hl(d.concept) : ""}</div>` : "";
    return head + `<tr class="row" tabindex="0" data-item="${esc(d.item)}" aria-expanded="${isOpen}">` +
      `<td class="code">${hl(d.item)}</td><td><span class="src">${esc(d.src)}</span></td><td>${track(d)}</td>` +
      `<td>${resultOf(d)}</td><td class="hide-sm"><div class="wording">${hl(d.wording)}</div>${sub}</td></tr>` +
      (isOpen ? `<tr class="detail"><td colspan="5">${detail(d)}</td></tr>` : "");
  }).join("");
  $("#count").textContent = `${list.length} of ${DATA.length} items`;
}
document.addEventListener("click", e => { const tr = e.target.closest("tr.row"); if (!tr) return;
  const it = tr.dataset.item; open.has(it) ? open.delete(it) : open.add(it); render(); });
document.addEventListener("keydown", e => { if ((e.key === "Enter" || e.key === " ") && e.target.matches("tr.row")) { e.preventDefault(); e.target.click(); }});
["#q", "#src", "#res"].forEach(s => $(s).addEventListener("input", render));
const params = new URLSearchParams(location.search); if (params.get("q")) $("#q").value = params.get("q");
render();
</script>
</body>
</html>
"""


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--team", action="store_true",
                    help="team version with the origin of each item (restricted texts; written to tmp-data/)")
    team = ap.parse_args().team
    records, stages = build_records()
    if team:
        orig = origins()
        for r in records:
            src_item = r["derived"] or r["item"]
            if src_item in orig:
                r["origin"] = orig[src_item]
            elif r["src"] == "P9":
                r["origin"] = {"kind": "P9"}
    sources = sorted({r["src"] for r in records})
    src_options = "".join(f'<option value="{s}">{s} – {html.escape(SOURCE_NAMES.get(s, s))}</option>' for s in sources)
    labels = {n: PAPER_STAGE_LABELS[p] for n, p in enumerate(paper_stages(), start=1)}
    res_options = "".join(f'<option value="{s + 1}">Removed at stage {s + 1}: {html.escape(labels[s + 1])}</option>'
                          for s in stages[:-1]
                          if any((not r["final"]) and r["src"] != "P9" and r["last"] == s for r in records))
    scales = sorted({r["val"]["factor"] for r in records if r.get("val")})
    scale_options = "".join(f'<option value="scale:{html.escape(f)}">&nbsp;&nbsp;– {html.escape(f)} scale</option>' for f in scales)
    legend = " ".join(f"<span><b>{s}</b> {html.escape(labels[s])}</span>" for s in stages)
    page = (PAGE.replace("__DATA__", json.dumps(records, ensure_ascii=False))
                .replace("__STAGES__", json.dumps(labels))
                .replace("__SRC_OPTIONS__", src_options).replace("__SCALE_OPTIONS__", scale_options).replace("__RES_OPTIONS__", res_options)
                .replace("__LEGEND__", legend).replace("__S__", str(stages[-1]))
                .replace("__N__", str(len(records))).replace("__DATE__", date.today().isoformat()))
    out = OUT_TEAM if team else OUT
    if team:
        page = page.replace("<body>", "<body>\n<div class=\"team\"><b>Research team only – do not publish.</b> "
                            "This version shows the experts' suggestions and the items of copyrighted questionnaires.</div>", 1)
        page = page.replace("<title>", "<title>[TEAM] ", 1)
    out.parent.mkdir(exist_ok=True)
    out.write_text(page, encoding="utf-8")
    print(f"Written {out} ({len(records)} items, {len(stages)} stages{', team version' if team else ''}).")


if __name__ == "__main__":
    main()
