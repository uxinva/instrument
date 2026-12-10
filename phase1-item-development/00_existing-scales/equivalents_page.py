"""Interactive page: equivalents of the final items in other questionnaires.

An explorable version of Table tab:final-items-equivalents (appendix). For each of the 13 items of the
validated questionnaire it lists the items of other questionnaires (source P2, classified INCLUDE or
MAYBE) that the team mapped to the same concept of the pool (topic for topic-level items). Matching is
by concept, not item by item, exactly as in existing_scales.py.

Two views: a table of the 13 items (click a row for the matched entries by questionnaire and subscale)
and a matrix of items x questionnaires. Filters: words or item code, VAUX scale, questionnaire, group of
questionnaires (general UX and usability vs. visualization), classification (INCLUDE and MAYBE, or
INCLUDE only). No item texts of other questionnaires are shown (they are copyrighted); the page uses
only the public files of the repository.

Reads phase1-item-development/data/raw/source-p2-scales.csv and item-pool.csv (through
existing_scales.py) and 04_item-flow/output/final-items.csv (scale and wording of the final items).
Writes output/final-items-equivalents.html.

Run from the repository root:
    python phase1-item-development/00_existing-scales/equivalents_page.py
"""

from __future__ import annotations

import html
import json
import sys
from datetime import date
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from existing_scales import (DERIVED, FINAL_ITEMS, OUT_DIR, PHASE_DIR, RAW, VIS,  # noqa: E402
                             p2_items, short, source_of)

FINAL = PHASE_DIR / "04_item-flow" / "output" / "final-items.csv"
OUT = OUT_DIR / "final-items-equivalents.html"


def build() -> tuple[list[dict], list[dict]]:
    p2 = p2_items()
    pool = pd.read_csv(RAW / "item-pool.csv", dtype=str, keep_default_na=False)
    final = pd.read_csv(FINAL, dtype=str, keep_default_na=False).set_index("item")
    rel = p2[p2["classification"].isin(["INCLUDE", "MAYBE"]) & (p2["mapping"] == "existing concept")].copy()
    rel["key"] = rel["concept_p0_p1"].str.strip().str.lower()
    rel["topic_key"] = rel["topic_p0_p1"].str.strip().str.lower()

    used = sorted(rel["questionnaire"].unique(), key=lambda q: source_of(q)[1])
    questionnaires = [{"name": q, "short": short(q), "group": "vis" if source_of(q)[0] == VIS else "gen"}
                      for q in used]

    items = []
    for item in FINAL_ITEMS:
        base = DERIVED.get(item, item)
        p = pool[pool["item"] == base].iloc[0]
        if p["concept"] == "__":
            m = rel[rel["topic_key"] == p["topic"].lower()]
        else:
            m = rel[rel["key"] == f"{p['topic']}-{p['concept']}".lower()]
        entries = (m.groupby(["questionnaire", "subscale", "classification"]).size()
                   .reset_index(name="n").to_dict("records"))
        f = final.loc[item]
        items.append({"item": item, "derived": DERIVED.get(item, ""), "topic": p["topic"],
                      "concept": "" if p["concept"] == "__" else p["concept"],
                      "scale": f["validation_factor"], "short": f["validation_short_name"],
                      "wording": f["validation_wording"],
                      "entries": [{"q": e["questionnaire"], "sub": e["subscale"], "cls": e["classification"],
                                   "n": int(e["n"])} for e in entries]})
    # items sharing a concept get the same equivalents: note it on each
    for it in items:
        twins = [o["item"] for o in items if o is not it and o["topic"] == it["topic"]
                 and o["concept"] == it["concept"] and not o["derived"] and not it["derived"]]
        it["twins"] = twins
    return items, questionnaires


PAGE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Final items and their equivalents in other questionnaires – VAUX</title>
<style>
:root{--bg:#fbfaf7;--fg:#1d1d1b;--muted:#6b6a64;--line:#e3e0d8;--card:#fff;--accent:#2f5d8a;--accent-soft:#e6eef6;
--final:#2e7d4f;--final-soft:#e3f1e8;--vis:#7a4f9a;--vis-soft:#efe7f5;--mark:#fff3bf;--bar:#2f5d8a}
@media (prefers-color-scheme:dark){:root{--bg:#17181a;--fg:#e8e6e1;--muted:#a19f98;--line:#2d2f33;--card:#1f2124;
--accent:#8fb4dc;--accent-soft:#233140;--final:#7cc79a;--final-soft:#1f3328;--vis:#c6a3e0;--vis-soft:#2e2438;--mark:#5a4b12;--bar:#8fb4dc}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
header{padding:28px 24px 8px;max-width:1180px;margin:0 auto}
h1{font-size:24px;margin:0 0 6px;font-weight:650;letter-spacing:-.01em}
.lead{color:var(--muted);margin:0 0 4px;max-width:900px}
main{max-width:1180px;margin:0 auto;padding:8px 24px 48px}
.controls{position:sticky;top:0;z-index:5;background:var(--bg);padding:12px 0 10px;border-bottom:1px solid var(--line);
display:flex;flex-wrap:wrap;gap:10px;align-items:center}
input[type=search]{flex:1 1 240px;min-width:200px;padding:9px 12px;border:1px solid var(--line);border-radius:8px;
background:var(--card);color:var(--fg);font:inherit}
select{max-width:300px;padding:8px 10px;border:1px solid var(--line);border-radius:8px;background:var(--card);color:var(--fg);font:inherit}
.views{display:inline-flex;border:1px solid var(--line);border-radius:8px;overflow:hidden}
.views button{font:inherit;font-size:14px;padding:7px 14px;border:0;background:var(--card);color:var(--muted);cursor:pointer}
.views button[aria-pressed=true]{background:var(--accent-soft);color:var(--accent);font-weight:600}
.count{color:var(--muted);font-size:13px;margin-left:auto}
table{width:100%;border-collapse:collapse;margin-top:6px}
th{font-size:12px;text-transform:uppercase;letter-spacing:.04em;color:var(--muted);font-weight:600;text-align:left;
padding:8px;border-bottom:1px solid var(--line);white-space:nowrap}
th.sortable{cursor:pointer}th.sortable:hover{color:var(--fg)}
td{padding:8px;border-bottom:1px solid var(--line);vertical-align:top}
tr.row{cursor:pointer}tr.row:hover td{background:var(--accent-soft)}
tr.row:focus{outline:2px solid var(--accent);outline-offset:-2px}
tr.group td{font-size:12px;text-transform:uppercase;letter-spacing:.04em;color:var(--final);font-weight:600;padding:14px 8px 4px}
.code{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:13.5px;white-space:nowrap}
.scl{display:inline-block;font-size:12px;font-weight:600;padding:2px 7px;border-radius:5px;background:var(--final-soft);color:var(--final);white-space:nowrap}
.topic{color:var(--muted);font-size:13px}
.num{font-variant-numeric:tabular-nums;white-space:nowrap}
.bar{display:inline-block;height:8px;border-radius:2px;background:var(--bar);vertical-align:middle;margin-left:6px;opacity:.75}
.chip{display:inline-block;font-size:12px;padding:1px 6px;border-radius:5px;background:var(--accent-soft);color:var(--accent);margin:0 4px 4px 0;white-space:nowrap}
.chip.vis{background:var(--vis-soft);color:var(--vis)}
tr.detail td{background:var(--card);padding:14px 16px 18px}
.dgrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:10px}
.fact{border:1px solid var(--line);border-radius:8px;padding:8px 12px;font-size:13.5px}
.fact h4{margin:0 0 4px;font-size:12px;text-transform:uppercase;letter-spacing:.04em;color:var(--muted)}
.fact ul{margin:0;padding-left:18px}.fact li{margin:2px 0}
.cls{font-size:11px;color:var(--muted);border:1px solid var(--line);border-radius:4px;padding:0 4px;margin-left:4px}
.note{font-size:13px;color:var(--muted);margin:0 0 10px}
.matrix{overflow-x:auto;margin-top:10px}
.matrix table{width:auto}
.matrix th.q{writing-mode:vertical-rl;transform:rotate(180deg);text-transform:none;letter-spacing:0;font-size:12.5px;
padding:8px 4px;height:150px;vertical-align:bottom;text-align:left}
.matrix th.q.vis{color:var(--vis)}
.matrix td.c{text-align:center;padding:6px 4px;min-width:30px;font-size:13px;font-variant-numeric:tabular-nums}
.matrix td.tot,.matrix th.tot{text-align:right;font-weight:600;padding-left:12px}
.matrix tr:hover td{outline:0}
.legend{display:flex;flex-wrap:wrap;gap:6px 18px;font-size:12.5px;color:var(--muted);padding:10px 0 4px}
.sw{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:5px;vertical-align:middle}
mark{background:var(--mark);color:inherit;border-radius:2px}
footer{max-width:1180px;margin:0 auto;padding:0 24px 32px;color:var(--muted);font-size:12.5px}
.sr{position:absolute;left:-9999px}
@media (max-width:760px){.hide-sm{display:none}}
</style>
</head>
<body>
<header>
<h1>Final items and their equivalents in other questionnaires</h1>
<p class="lead">For each of the 13 items of VAUX, the items of __NQ__ existing questionnaires that the team mapped to the
same concept of the item pool (source P2, classified Include or Maybe). These items were not added to the pool because
the concept was already covered. Matching is by concept, not item by item. Click a row for the matched items by
questionnaire and subscale, or switch to the matrix.</p>
</header>
<main>
<div class="controls" role="search">
<div class="views" role="group" aria-label="View">
<button id="v-table" aria-pressed="true">Items</button><button id="v-matrix" aria-pressed="false">Matrix</button>
</div>
<label class="sr" for="q">Search</label>
<input id="q" type="search" placeholder="Item code, words or questionnaire, e.g. P0-67, enjoy, QUIS" autocomplete="off">
<label class="sr" for="scale">Scale</label>
<select id="scale"><option value="">All scales</option>__SCALE_OPTIONS__</select>
<label class="sr" for="qn">Questionnaire</label>
<select id="qn"><option value="">All questionnaires</option>__Q_OPTIONS__</select>
<label class="sr" for="grp">Group</label>
<select id="grp"><option value="">General and visualization</option><option value="gen">General UX and usability only</option>
<option value="vis">Visualization questionnaires only</option></select>
<label class="sr" for="cls">Classification</label>
<select id="cls"><option value="">Include and Maybe</option><option value="INCLUDE">Include only</option></select>
<span class="count" id="count" aria-live="polite"></span>
</div>
<div class="legend"><span><span class="sw" style="background:var(--accent)"></span>general UX and usability questionnaire</span>
<span><span class="sw" style="background:var(--vis)"></span>visualization questionnaire</span>
<span>Counts are numbers of items of the other questionnaire mapped to the concept.</span></div>
<div id="view"></div>
</main>
<footer>Generated on __DATE__ by <span class="code">phase1-item-development/00_existing-scales/equivalents_page.py</span>
from the public files of the repository; the same data as Table <span class="code">tab:final-items-equivalents</span>.
Items of other questionnaires are not reproduced (copyright). Items sharing a concept (P0-88 and P0-89) have the same
equivalents; P40-26-A, added in the cognitive interviews, is matched through P0-26, from which it was derived.</footer>
<script>
const ITEMS = __ITEMS__;
const QS = __QS__;
const QG = Object.fromEntries(QS.map(q => [q.name, q]));
const $ = s => document.querySelector(s);
const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const key = s => String(s).toUpperCase().replace(/[^A-Z0-9]/g, "");
let view = "table", sortBy = "scale", open = new Set();

function terms(){ const q = $("#q").value.trim(); return q ? q.toLowerCase().split(/\s+/) : []; }
function hl(text){
  let t = esc(text);
  for (const w of terms().filter(w => w.length > 1 && !/^p\d/.test(w)))
    t = t.replace(new RegExp("(" + w.replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + ")", "gi"), "<mark>$1</mark>");
  return t;
}
// entries of an item after the questionnaire-level filters
function entries(d){
  const grp = $("#grp").value, cls = $("#cls").value, qn = $("#qn").value;
  return d.entries.filter(e => (!grp || QG[e.q].group === grp) && (!cls || e.cls === cls) && (!qn || e.q === qn));
}
function byQ(es){ const m = {}; for (const e of es) m[e.q] = (m[e.q] || 0) + e.n; return m; }
function total(es){ return es.reduce((a, e) => a + e.n, 0); }
function matches(d){
  const q = $("#q").value.trim(), sc = $("#scale").value, qn = $("#qn").value;
  if (sc && d.scale !== sc) return false;
  if ((qn || $("#grp").value) && !entries(d).length) return false;
  if (!q) return true;
  if (/^p\s*\d[\d\s-]*[a-z]?$/i.test(q)) { const k = key(q); return key(d.item).startsWith(k) || key(d.derived).startsWith(k); }
  const hay = [d.item, d.topic, d.concept, d.scale, d.short, d.wording,
    ...d.entries.flatMap(e => [e.q, QG[e.q].short, e.sub])].join(" ").toLowerCase();
  return terms().every(w => hay.includes(w));
}
function list(){
  const l = ITEMS.filter(matches);
  if (sortBy === "scale") l.sort((a, b) => a.scale.localeCompare(b.scale));
  else if (sortBy === "most") l.sort((a, b) => total(entries(b)) - total(entries(a)));
  else if (sortBy === "fewest") l.sort((a, b) => total(entries(a)) - total(entries(b)));
  return l;
}
function chips(m){
  return Object.entries(m).sort((a, b) => b[1] - a[1] || QG[a[0]].short.localeCompare(QG[b[0]].short))
    .map(([q, n]) => `<span class="chip ${QG[q].group === "vis" ? "vis" : ""}" title="${esc(q)}">${hl(QG[q].short)} ${n}</span>`).join("")
    || `<span class="topic">none</span>`;
}
function detail(d){
  const es = entries(d), m = {};
  for (const e of es) (m[e.q] = m[e.q] || []).push(e);
  const blocks = Object.keys(m).sort((a, b) => total(m[b]) - total(m[a])).map(q =>
    `<div class="fact"><h4>${esc(q)} · ${total(m[q])} item${total(m[q]) === 1 ? "" : "s"}</h4><ul>` +
    m[q].map(e => `<li>${e.sub ? "Subscale " + hl(e.sub) : "(no subscale)"}: ${e.n}<span class="cls">${e.cls.toLowerCase()}</span></li>`).join("") +
    `</ul></div>`).join("");
  let note = `Matched on ${d.concept ? `topic <b>${esc(d.topic)}</b>, concept <b>${esc(d.concept)}</b>` : `topic <b>${esc(d.topic)}</b> (topic-level item)`}.`;
  if (d.derived) note += ` Added in the cognitive interviews; matched through ${esc(d.derived)}, from which it was derived.`;
  if (d.twins.length) note += ` ${esc(d.twins.join(", "))} shares this concept and has the same equivalents.`;
  return `<p class="note">${note}</p>` + (blocks ? `<div class="dgrid">${blocks}</div>` : `<p class="note">No equivalents with the current filters.</p>`);
}
function renderTable(l){
  const th = (k, t, cls = "") => `<th class="sortable ${cls}" data-sort="${k}">${t}${sortBy === k ? " ↓" : ""}</th>`;
  let prev = null, rows = "";
  const mx = Math.max(1, ...l.map(d => total(entries(d))));
  for (const d of l){
    if (sortBy === "scale" && d.scale !== prev) { prev = d.scale; const n = l.filter(x => x.scale === prev).length;
      rows += `<tr class="group"><td colspan="5">${esc(prev)} scale · ${n} item${n === 1 ? "" : "s"}</td></tr>`; }
    const es = entries(d), t = total(es), isOpen = open.has(d.item) || l.length === 1;
    rows += `<tr class="row" tabindex="0" data-item="${esc(d.item)}" aria-expanded="${isOpen}">` +
      `<td class="code">${hl(d.item)}</td><td><span class="scl">${esc(d.scale)}</span></td>` +
      `<td><div>${hl(d.wording)}</div><div class="topic">${hl(d.topic)}${d.concept ? " · " + hl(d.concept) : ""}</div></td>` +
      `<td class="num">${t} <span class="bar" style="width:${Math.round(70 * t / mx)}px"></span><div class="topic">${(n => `${n} questionnaire${n === 1 ? "" : "s"}`)(Object.keys(byQ(es)).length)}</div></td>` +
      `<td class="hide-sm">${chips(byQ(es))}</td></tr>` +
      (isOpen ? `<tr class="detail"><td colspan="5">${detail(d)}</td></tr>` : "");
  }
  return `<table><thead><tr>${th("scale", "Item")}<th>Scale</th><th>Wording / topic · concept</th>` +
    `${th(sortBy === "most" ? "fewest" : "most", "Equivalents")}<th class="hide-sm">Questionnaires (items)</th></tr></thead><tbody>${rows}</tbody></table>`;
}
function renderMatrix(l){
  const grp = $("#grp").value, qn = $("#qn").value;
  const qs = QS.filter(q => (!grp || q.group === grp) && (!qn || q.name === qn) && l.some(d => byQ(entries(d))[q.name]));
  const mx = Math.max(1, ...l.flatMap(d => Object.values(byQ(entries(d)))));
  const cell = n => n ? `<td class="c" style="background:color-mix(in srgb, var(--bar) ${Math.round(12 + 60 * n / mx)}%, transparent);color:${n / mx > .55 ? "#fff" : "inherit"}">${n}</td>` : `<td class="c topic">·</td>`;
  const head = `<tr><th>Item</th><th>Scale</th>${qs.map(q => `<th class="q ${q.group}" title="${esc(q.name)}">${esc(q.short)}</th>`).join("")}<th class="tot">Total</th></tr>`;
  const body = l.map(d => { const m = byQ(entries(d));
    return `<tr><td class="code" title="${esc(d.wording)}">${esc(d.item)}</td><td><span class="scl">${esc(d.scale)}</span></td>` +
      qs.map(q => cell(m[q.name] || 0)).join("") + `<td class="tot num">${total(entries(d))}</td></tr>`; }).join("");
  const foot = `<tr><td colspan="2" class="topic">Items of VAUX matched</td>${qs.map(q => `<td class="c topic">${l.filter(d => byQ(entries(d))[q.name]).length}</td>`).join("")}<td></td></tr>`;
  return qs.length ? `<div class="matrix"><table><thead>${head}</thead><tbody>${body}${foot}</tbody></table></div>`
    : `<p class="note">No equivalents with the current filters.</p>`;
}
function render(){
  const l = list();
  $("#view").innerHTML = view === "table" ? renderTable(l) : renderMatrix(l);
  $("#count").textContent = `${l.length} of ${ITEMS.length} items`;
}
document.addEventListener("click", e => {
  const s = e.target.closest("th.sortable"); if (s) { sortBy = s.dataset.sort; render(); return; }
  const tr = e.target.closest("tr.row"); if (!tr) return;
  const it = tr.dataset.item; open.has(it) ? open.delete(it) : open.add(it); render(); });
document.addEventListener("keydown", e => { if ((e.key === "Enter" || e.key === " ") && e.target.matches("tr.row")) { e.preventDefault(); e.target.click(); }});
["#q", "#scale", "#qn", "#grp", "#cls"].forEach(s => $(s).addEventListener("input", render));
for (const v of ["table", "matrix"]) $("#v-" + v).addEventListener("click", () => {
  view = v; $("#v-table").setAttribute("aria-pressed", v === "table"); $("#v-matrix").setAttribute("aria-pressed", v === "matrix"); render(); });
const params = new URLSearchParams(location.search);
if (params.get("q")) $("#q").value = params.get("q");
if (params.get("view") === "matrix") $("#v-matrix").click();
render();
</script>
</body>
</html>
"""


def main() -> None:
    items, qs = build()
    scales = sorted({i["scale"] for i in items})
    scale_options = "".join(f'<option value="{html.escape(s)}">{html.escape(s)}</option>' for s in scales)
    q_options = "".join(f'<option value="{html.escape(q["name"])}">{html.escape(q["short"])}'
                        f'{" (visualization)" if q["group"] == "vis" else ""}</option>' for q in qs)
    page = (PAGE.replace("__ITEMS__", json.dumps(items, ensure_ascii=False))
                .replace("__QS__", json.dumps(qs, ensure_ascii=False))
                .replace("__SCALE_OPTIONS__", scale_options).replace("__Q_OPTIONS__", q_options)
                .replace("__NQ__", str(len(qs))).replace("__DATE__", date.today().isoformat()))
    OUT_DIR.mkdir(exist_ok=True)
    OUT.write_text(page, encoding="utf-8")
    print(f"Written {OUT} ({len(items)} items, {len(qs)} questionnaires).")


if __name__ == "__main__":
    main()
