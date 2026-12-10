"""Interactive page: the mapping study behind the 13 themes (factors of questionnaires and heuristics).

An explorable version of Table tab:theme-factor-mapping (appendix). For each theme, the team chose main
factors and mapped to them the factors of other questionnaires (which often name similar constructs
differently) and the elements of visualization heuristics and guidelines.

Three views:
    Themes   one block per theme: main factors, corresponding questionnaire factors (with the decision of
             the factor-relevance assessment) and heuristic elements
    Matrix   themes x sources (questionnaires and heuristic sets); click a cell to see its entries
    Factors  the judged factors of the questionnaires, their decision and the themes they were mapped to,
             including the factors that were not mapped
Filters: words, theme, source, decision.

Reads the outputs of existing_scales.py (run it first):
    output/theme-factor-mapping.csv, output/factors-mapped-to-themes.csv
Writes output/theme-factor-mapping.html. Only factor names are shown (no item texts).

Run from the repository root:
    python phase1-item-development/00_existing-scales/existing_scales.py
    python phase1-item-development/00_existing-scales/mapping_page.py
"""

from __future__ import annotations

import html
import json
import sys
from datetime import date
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from existing_scales import OUT_DIR, THEME_ORDER, short, source_of  # noqa: E402

OUT = OUT_DIR / "theme-factor-mapping.html"


def build() -> dict:
    m = pd.read_csv(OUT_DIR / "theme-factor-mapping.csv", dtype=str, keep_default_na=False)
    f = pd.read_csv(OUT_DIR / "factors-mapped-to-themes.csv", dtype=str, keep_default_na=False)

    theme_names = [t.strip() for t in THEME_ORDER]
    entries = []
    for _, r in m.iterrows():
        entries.append({"theme": r["theme"].strip(), "main": r["main_factor"], "from": r["main_factor_from"],
                        "type": "q" if r["source_type"] == "questionnaire" else "h", "src": r["source"],
                        "el": r["element"], "judged": [x for x in r["judged_factors"].split("; ") if x],
                        "dec": [x for x in r["decisions"].split("; ") if x],
                        "def": r["has_definition"] == "True", "obs": r["has_observation"] == "True"})

    # themes of each judged factor (a factor can be split, combined or mapped to several themes)
    where: dict[tuple[str, str], set] = {}
    for e in entries:
        if e["type"] == "q":
            for j in e["judged"]:
                where.setdefault((e["src"], j.strip(" ,")), set()).add(e["theme"])
    factors = []
    for _, r in f.iterrows():
        q = short(r["questionnaire"])
        name = r["factor"].strip(" ,")
        factors.append({"q": q, "qfull": r["questionnaire"], "factor": name, "dec": r["decision"],
                        "basis": r["basis"], "mapped": r["mapped"] == "True",
                        "themes": sorted(where.get((q, name), set()), key=lambda t: theme_names.index(t)
                                         if t in theme_names else 99)})

    q_order = []
    for e in entries:
        if e["type"] == "q" and e["src"] not in q_order:
            q_order.append(e["src"])
    for x in factors:
        if x["q"] not in q_order:
            q_order.append(x["q"])

    def order(qs: str) -> int:
        for full in {x["qfull"] for x in factors if x["q"] == qs}:
            try:
                return source_of(full)[1]
            except KeyError:
                pass
        return 99
    q_order.sort(key=order)
    h_order = list(dict.fromkeys(e["src"] for e in entries if e["type"] == "h"))
    return {"themes": theme_names, "entries": entries, "factors": factors, "qs": q_order, "hs": h_order}


PAGE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Mapping of questionnaire factors and heuristics to themes – VAUX</title>
<style>
:root{--bg:#fbfaf7;--fg:#1d1d1b;--muted:#6b6a64;--line:#e3e0d8;--card:#fff;--accent:#2f5d8a;--accent-soft:#e6eef6;
--vis:#7a4f9a;--vis-soft:#efe7f5;--inc:#2e7d4f;--inc-soft:#e3f1e8;--may:#8a6a12;--may-soft:#f6efd9;--exc:#9a3b2e;--exc-soft:#f6e6e2;
--mark:#fff3bf;--bar:#2f5d8a}
@media (prefers-color-scheme:dark){:root{--bg:#17181a;--fg:#e8e6e1;--muted:#a19f98;--line:#2d2f33;--card:#1f2124;
--accent:#8fb4dc;--accent-soft:#233140;--vis:#c6a3e0;--vis-soft:#2e2438;--inc:#7cc79a;--inc-soft:#1f3328;--may:#e0c46a;
--may-soft:#3a321a;--exc:#e39a8c;--exc-soft:#3a2522;--mark:#5a4b12;--bar:#8fb4dc}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
header{padding:28px 24px 8px;max-width:1180px;margin:0 auto}
h1{font-size:24px;margin:0 0 6px;font-weight:650;letter-spacing:-.01em}
.lead{color:var(--muted);margin:0 0 4px;max-width:920px}
main{max-width:1180px;margin:0 auto;padding:8px 24px 48px}
.controls{position:sticky;top:0;z-index:5;background:var(--bg);padding:12px 0 10px;border-bottom:1px solid var(--line);
display:flex;flex-wrap:wrap;gap:10px;align-items:center}
input[type=search]{flex:1 1 220px;min-width:200px;padding:9px 12px;border:1px solid var(--line);border-radius:8px;
background:var(--card);color:var(--fg);font:inherit}
select{max-width:260px;padding:8px 10px;border:1px solid var(--line);border-radius:8px;background:var(--card);color:var(--fg);font:inherit}
.views{display:inline-flex;border:1px solid var(--line);border-radius:8px;overflow:hidden}
.views button{font:inherit;font-size:14px;padding:7px 14px;border:0;background:var(--card);color:var(--muted);cursor:pointer}
.views button[aria-pressed=true]{background:var(--accent-soft);color:var(--accent);font-weight:600}
.count{color:var(--muted);font-size:13px;margin-left:auto}
.legend{display:flex;flex-wrap:wrap;gap:6px 16px;font-size:12.5px;color:var(--muted);padding:10px 0 4px;align-items:center}
.theme{margin:18px 0 6px}
.theme h2{font-size:17px;margin:0 0 2px;font-weight:650}
.theme .sub{color:var(--muted);font-size:13px;margin:0 0 6px}
table{width:100%;border-collapse:collapse}
th{font-size:12px;text-transform:uppercase;letter-spacing:.04em;color:var(--muted);font-weight:600;text-align:left;
padding:6px 8px;border-bottom:1px solid var(--line)}
td{padding:7px 8px;border-bottom:1px solid var(--line);vertical-align:top}
td.main{width:220px;font-weight:600}
td.main .from{font-weight:400;color:var(--muted);font-size:13px}
.chip{display:inline-block;font-size:12.5px;padding:1px 7px;border-radius:5px;background:var(--accent-soft);color:var(--accent);
margin:0 4px 4px 0;white-space:nowrap}
.chip b{font-weight:650}
.chip.h{background:var(--vis-soft);color:var(--vis)}
.dec{font-size:10.5px;font-weight:650;border-radius:3px;padding:0 4px;margin-left:5px;text-transform:uppercase;letter-spacing:.03em}
.dec.INCLUDE{background:var(--inc-soft);color:var(--inc)}.dec.MAYBE{background:var(--may-soft);color:var(--may)}
.dec.EXCLUDE{background:var(--exc-soft);color:var(--exc)}.dec.none{color:var(--muted);border:1px solid var(--line)}
.none{color:var(--muted);font-size:13px}
.matrix{overflow-x:auto;margin-top:10px}.matrix table{width:auto}
.matrix th.s{writing-mode:vertical-rl;transform:rotate(180deg);text-transform:none;letter-spacing:0;font-size:12.5px;
padding:8px 4px;height:130px;vertical-align:bottom;text-align:left}
.matrix th.s.h{color:var(--vis)}
.matrix td.c{text-align:center;padding:6px 4px;min-width:30px;font-size:13px;font-variant-numeric:tabular-nums}
.matrix td.c.on{cursor:pointer}.matrix td.c.on:hover{outline:2px solid var(--accent);outline-offset:-2px}
.matrix td.sep,.matrix th.sep{border-left:2px solid var(--line)}
.matrix td.tot{text-align:right;font-weight:600;padding-left:12px}
.code{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:13px}
mark{background:var(--mark);color:inherit;border-radius:2px}
.note{font-size:13px;color:var(--muted);margin:8px 0}
footer{max-width:1180px;margin:0 auto;padding:0 24px 32px;color:var(--muted);font-size:12.5px}
.sr{position:absolute;left:-9999px}
</style>
</head>
<body>
<header>
<h1>Mapping of questionnaire factors and heuristics to themes</h1>
<p class="lead">The mapping study behind the 13 themes. For each theme, the team chose main factors (with the
questionnaire they come from) and mapped to them the factors of other questionnaires, which often name similar
constructs differently, and the elements of visualization heuristics and guidelines. The decision next to a
factor is the consensus of the factor-relevance assessment. Insights, Collaboration and Visualization tasks
come only from the heuristics.</p>
</header>
<main>
<div class="controls" role="search">
<div class="views" role="group" aria-label="View">
<button data-v="themes" aria-pressed="true">Themes</button><button data-v="matrix" aria-pressed="false">Matrix</button><button data-v="factors" aria-pressed="false">Factors</button>
</div>
<label class="sr" for="q">Search</label>
<input id="q" type="search" placeholder="Words, e.g. trust, usefulness, NASA" autocomplete="off">
<label class="sr" for="th">Theme</label>
<select id="th"><option value="">All themes</option>__THEME_OPTIONS__</select>
<label class="sr" for="src">Source</label>
<select id="src"><option value="">All sources</option><optgroup label="Questionnaires">__Q_OPTIONS__</optgroup>
<optgroup label="Visualization heuristics">__H_OPTIONS__</optgroup></select>
<label class="sr" for="dec">Decision</label>
<select id="dec"><option value="">Any decision</option><option>INCLUDE</option><option>MAYBE</option><option>EXCLUDE</option>
<option value="unmapped">Factors not mapped (Factors view)</option></select>
<span class="count" id="count" aria-live="polite"></span>
</div>
<div class="legend"><span class="chip">questionnaire: factor</span><span class="chip h">heuristic: element</span>
<span>decision: <span class="dec INCLUDE">include</span> <span class="dec MAYBE">maybe</span> <span class="dec EXCLUDE">exclude</span>
<span class="dec none">item level</span></span></div>
<div id="view"></div>
</main>
<footer>Generated on __DATE__ by <span class="code">phase1-item-development/00_existing-scales/mapping_page.py</span>
from <span class="code">theme-factor-mapping.csv</span> and <span class="code">factors-mapped-to-themes.csv</span>; the same
data as Table <span class="code">tab:theme-factor-mapping</span>. The 73 questionnaire entries involve 65 distinct judged
factors: a factor can be mapped to more than one theme, split (NASA-TLX Temporal demand into pressure and pace) or
combined with another (NASA-TLX Performance + Effort). PREVis, BeauVis and VisEngage were assessed only at item level.</footer>
<script>
const D = __DATA__;
const $ = s => document.querySelector(s);
const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
let view = "themes";

function terms(){ const q = $("#q").value.trim(); return q ? q.toLowerCase().split(/\s+/) : []; }
function hl(text){
  let t = esc(text);
  for (const w of terms().filter(w => w.length > 1))
    t = t.replace(new RegExp("(" + w.replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + ")", "gi"), "<mark>$1</mark>");
  return t;
}
function decTags(ds){ return ds.length ? [...new Set(ds)].map(d => `<span class="dec ${d}">${d.toLowerCase()}</span>`).join("") : ""; }
function okEntry(e){
  const th = $("#th").value, src = $("#src").value, dec = $("#dec").value;
  if (th && e.theme !== th) return false;
  if (src && e.src !== src) return false;
  if (dec && dec !== "unmapped" && !(e.type === "q" && e.dec.includes(dec))) return false;
  const ws = terms(); if (!ws.length) return true;
  const hay = [e.theme, e.main, e.from, e.src, e.el, ...e.judged].join(" ").toLowerCase();
  return ws.every(w => hay.includes(w));
}
function chip(e){
  return e.type === "q"
    ? `<span class="chip" title="${esc(e.judged.length ? "Judged factor: " + e.judged.join("; ") : "")}"><b>${hl(e.src)}</b>: ${hl(e.el)}${decTags(e.dec)}</span>`
    : `<span class="chip h"><b>${hl(e.src)}</b>: ${hl(e.el)}</span>`;
}
function renderThemes(){
  const es = D.entries.filter(okEntry); let out = "";
  for (const t of D.themes){
    const te = es.filter(e => e.theme === t); if (!te.length) continue;
    const mains = [...new Set(te.map(e => e.main + "\u0001" + e.from))];
    const nq = te.filter(e => e.type === "q").length, nh = te.length - nq;
    out += `<section class="theme"><h2>${hl(t)}</h2><p class="sub">${nq} questionnaire factor${nq === 1 ? "" : "s"} · ${nh} heuristic element${nh === 1 ? "" : "s"}</p>` +
      `<table><thead><tr><th>Main factor</th><th>Corresponding factors in questionnaires</th><th>Visualization heuristics</th></tr></thead><tbody>` +
      mains.map(k => { const [mn, fr] = k.split("\u0001"); const me = te.filter(e => e.main === mn && e.from === fr);
        const qs = me.filter(e => e.type === "q"), hs = me.filter(e => e.type === "h");
        return `<tr><td class="main">${mn ? hl(mn) : "<span class='none'>(from the heuristics)</span>"}${fr && fr !== "visualization heuristics" ? `<div class="from">from ${hl(fr)}</div>` : ""}</td>` +
          `<td>${qs.map(chip).join("") || "<span class='none'>–</span>"}</td><td>${hs.map(chip).join("") || "<span class='none'>–</span>"}</td></tr>`; }).join("") +
      `</tbody></table></section>`;
  }
  $("#count").textContent = `${es.length} of ${D.entries.length} entries`;
  return out || `<p class="note">No entries with the current filters.</p>`;
}
function renderMatrix(){
  const es = D.entries.filter(okEntry);
  const cols = [...D.qs.map(s => ({s, t: "q"})), ...D.hs.map(s => ({s, t: "h"}))].filter(c => es.some(e => e.src === c.s));
  const themes = D.themes.filter(t => es.some(e => e.theme === t));
  const n = (t, s) => es.filter(e => e.theme === t && e.src === s).length;
  const mx = Math.max(1, ...themes.flatMap(t => cols.map(c => n(t, c.s))));
  let firstH = cols.findIndex(c => c.t === "h");
  const head = `<tr><th>Theme</th>${cols.map((c, i) => `<th class="s ${c.t} ${i === firstH ? "sep" : ""}">${esc(c.s)}</th>`).join("")}<th class="tot">Total</th></tr>`;
  const body = themes.map(t => `<tr><td>${esc(t)}</td>` + cols.map((c, i) => { const k = n(t, c.s);
    const items = es.filter(e => e.theme === t && e.src === c.s).map(e => e.el).join("; ");
    return k ? `<td class="c on ${i === firstH ? "sep" : ""}" data-t="${esc(t)}" data-s="${esc(c.s)}" title="${esc(items)}" style="background:color-mix(in srgb, ${c.t === "h" ? "var(--vis)" : "var(--bar)"} ${Math.round(14 + 56 * k / mx)}%, transparent);color:${k / mx > .55 ? "#fff" : "inherit"}">${k}</td>`
      : `<td class="c none ${i === firstH ? "sep" : ""}">·</td>`; }).join("") +
    `<td class="tot">${es.filter(e => e.theme === t).length}</td></tr>`).join("");
  $("#count").textContent = `${es.length} of ${D.entries.length} entries`;
  return cols.length ? `<p class="note">Number of entries per theme and source. Hover a cell for its factors; click it to open them in the Themes view.</p><div class="matrix"><table><thead>${head}</thead><tbody>${body}</tbody></table></div>`
    : `<p class="note">No entries with the current filters.</p>`;
}
function renderFactors(){
  const th = $("#th").value, src = $("#src").value, dec = $("#dec").value, ws = terms();
  const fs = D.factors.filter(f => (!src || f.q === src) && (!th || f.themes.includes(th)) &&
    (!dec || (dec === "unmapped" ? !f.mapped : f.dec === dec)) &&
    (!ws.length || ws.every(w => [f.q, f.qfull, f.factor, ...f.themes].join(" ").toLowerCase().includes(w))));
  $("#count").textContent = `${fs.length} of ${D.factors.length} judged factors`;
  const rows = fs.map(f => `<tr><td><b>${hl(f.q)}</b></td><td>${hl(f.factor)}</td>` +
    `<td>${f.dec ? `<span class="dec ${f.dec}">${f.dec.toLowerCase()}</span>` : `<span class="dec none">${f.basis ? esc(f.basis) : "no decision"}</span>`}</td>` +
    `<td>${f.themes.length ? f.themes.map(t => `<span class="chip">${hl(t)}</span>`).join("") : "<span class='none'>not mapped</span>"}</td></tr>`).join("");
  return `<p class="note">Every factor judged in the factor-relevance assessment, with its decision and the themes it was mapped to.</p>` +
    `<table><thead><tr><th>Questionnaire</th><th>Factor</th><th>Decision</th><th>Themes</th></tr></thead><tbody>${rows}</tbody></table>`;
}
function render(){
  $("#view").innerHTML = view === "themes" ? renderThemes() : view === "matrix" ? renderMatrix() : renderFactors();
}
function setView(v){ view = v; document.querySelectorAll(".views button").forEach(b => b.setAttribute("aria-pressed", b.dataset.v === v)); render(); }
document.querySelectorAll(".views button").forEach(b => b.addEventListener("click", () => setView(b.dataset.v)));
document.addEventListener("click", e => { const c = e.target.closest("td.c.on"); if (!c) return;
  $("#th").value = c.dataset.t; $("#src").value = c.dataset.s; setView("themes"); });
["#q", "#th", "#src", "#dec"].forEach(s => $(s).addEventListener("input", render));
const p = new URLSearchParams(location.search);
if (p.get("q")) $("#q").value = p.get("q");
if (p.get("view")) setView(p.get("view")); else render();
</script>
</body>
</html>
"""


def main() -> None:
    d = build()
    opt = lambda xs: "".join(f'<option value="{html.escape(x)}">{html.escape(x)}</option>' for x in xs)
    page = (PAGE.replace("__DATA__", json.dumps(d, ensure_ascii=False))
                .replace("__THEME_OPTIONS__", opt(d["themes"])).replace("__Q_OPTIONS__", opt(d["qs"]))
                .replace("__H_OPTIONS__", opt(d["hs"])).replace("__DATE__", date.today().isoformat()))
    OUT.write_text(page, encoding="utf-8")
    print(f"Written {OUT} ({len(d['entries'])} entries in {len(d['themes'])} themes, {len(d['factors'])} judged factors).")


if __name__ == "__main__":
    main()
