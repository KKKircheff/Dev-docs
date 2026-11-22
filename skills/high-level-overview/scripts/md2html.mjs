// md2html.mjs: Markdown overview -> standalone HTML page. No dependencies.
// usage: node scripts/md2html.mjs <overview.md> <assets/template.html> <out.html>
// Handles: #, ##, ### headings, "-" lists (one nested level), tables, **bold**, `code`, ---, paragraphs.
// A paragraph that starts with **Bottom line** or **A real run** becomes a highlighted callout.
import fs from "node:fs";
const [mdFile, tplFile, outFile] = process.argv.slice(2);
const esc = (s) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
const inline = (s) => esc(s).replace(/`([^`]+)`/g, "<code>$1</code>").replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
const lines = fs.readFileSync(mdFile, "utf8").replace(/\r/g, "").split("\n");
let html = [], para = [], title = "Overview", i = 0;
const flush = () => { if (para.length) { const t = para.join(" "); html.push(/^\*\*(Bottom line|A real run)/.test(t) ? `<div class="callout"><p>${inline(t)}</p></div>` : `<p>${inline(t)}</p>`); para = []; } };
while (i < lines.length) {
  const l = lines[i];
  if (!l.trim()) { flush(); i++; continue; }
  let m;
  if ((m = l.match(/^(#{1,3}) (.*)/))) { flush(); const n = m[1].length; if (n === 1) title = m[2]; html.push(`<h${n}>${inline(m[2])}</h${n}>`); i++; continue; }
  if (/^---\s*$/.test(l)) { flush(); html.push("<hr>"); i++; continue; }
  if (l.startsWith("|")) {
    flush(); const rows = []; while (i < lines.length && lines[i].startsWith("|")) rows.push(lines[i++]);
    const cells = (r) => r.replace(/^\||\|$/g, "").split("|").map((c) => c.trim());
    const head = cells(rows[0]), body = rows.slice(2).map(cells);
    html.push(`<div class="table-wrap"><table><thead><tr>${head.map((c) => `<th>${inline(c)}</th>`).join("")}</tr></thead><tbody>${body.map((r) => `<tr>${r.map((c) => `<td>${inline(c)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`);
    continue;
  }
  if (/^\s*- /.test(l)) {
    flush(); const items = [];
    while (i < lines.length && (/^\s*- /.test(lines[i]) || (/^\s{2,}\S/.test(lines[i]) && items.length))) {
      const x = lines[i++]; const mm = x.match(/^(\s*)- (.*)/);
      if (mm) items.push({ d: mm[1].length >= 2 ? 1 : 0, t: mm[2] }); else items[items.length - 1].t += " " + x.trim();
    }
    let out = "<ul>", open = false;
    for (let k = 0; k < items.length; k++) {
      const it = items[k];
      if (it.d === 0) { if (open) { out += "</ul>"; open = false; } if (k) out += "</li>"; out += `<li>${inline(it.t)}`; }
      else { if (!open) { out += "<ul>"; open = true; } out += `<li>${inline(it.t)}</li>`; }
    }
    if (open) out += "</ul>"; out += "</li></ul>"; html.push(out); continue;
  }
  para.push(l.trim()); i++;
}
flush();
const tpl = fs.readFileSync(tplFile, "utf8");
fs.writeFileSync(outFile, tpl.replace("<title>TITLE</title>", `<title>${esc(title)}</title>`).replace("<!-- CONTENT -->", html.join("\n")));
console.log("ok", outFile);
