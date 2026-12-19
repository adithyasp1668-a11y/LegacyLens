const $ = (id) => document.getElementById(id);
const paths = {
  upload: "M12 16V3m-5 5 5-5 5 5M4 14v6h16v-6",
  play: "M6 4v16l13-8Z",
  copy: "M9 9h11v12H9zM15 6V3H4v12h2",
  edit: "M4 16 16 4l4 4L8 20H4zM13 7l4 4",
  shield: "M12 2 3 6v6q0 6 9 10 9-4 9-10V6ZM8 12l3 3 5-6",
  spark: "M10 3Q10 12 2 12q8 0 8 9 0-9 8-9-8 0-8-9M19 2v6m-3-3h6",
};
document
  .querySelectorAll("[data-icon]")
  .forEach((e) =>
    e.insertAdjacentHTML(
      "afterbegin",
      '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linejoin="round" stroke-linecap="round"><path d="' +
        paths[e.dataset.icon] +
        '"/></svg>',
    ),
  );
const esc = (s) =>
  String(s)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;");
let aiInfo = null;
let source = "",
  candidate = "",
  data = null,
  editing = false,
  ready = false,
  busy = false;
let runs = JSON.parse(localStorage.getItem("lensHistoryV2") || "[]");
function highlight(s) {
  return s
    .split("\n")
    .map(
      (line, i) =>
        "<div><i>" +
        (i + 1) +
        "</i>" +
        esc(line).replace(
          /"[^"]*"|\b(?:IF|AND|OR|ELSE|END-IF|ACCEPT|DISPLAY|STOP RUN|PIC|PROGRAM-ID|IDENTIFICATION DIVISION|DATA DIVISION|WORKING-STORAGE SECTION|PROCEDURE DIVISION|def|if|else|and|or|return|\d+)\b/g,
          (t) => {
            let tag = t.startsWith('"') ? "ins" : /^\d/.test(t) ? "u" : "em";
            return "<" + tag + ">" + t + "</" + tag + ">";
          },
        ) +
        "</div>",
    )
    .join("");
}
function showCode() {
  $("original").innerHTML = highlight(source);
  $("lines").textContent = source.split("\n").length + " lines";
  $("target").innerHTML = '<pre id="python">' + highlight(candidate) + "</pre>";
  $("edit").lastChild.textContent = "Edit";
  editing = false;
}
function editCode() {
  if (editing) {
    candidate = $("editor").value;
    showCode();
    return;
  }
  editing = true;
  data = null;
  originLabel = "Manual edit";
  render();
  $("target").innerHTML =
    '<textarea aria-label="Python draft" id="editor" spellcheck="false"></textarea>';
  $("editor").value = candidate;
  $("editor").focus();
  $("edit").lastChild.textContent = "Done";
}
function dialog(title, html) {
  $("modal").innerHTML =
    '<button class="right" style="float:right" onclick="$(&quot;modal&quot;).close()">Close</button><h2>' +
    title +
    "</h2>" +
    html;
  $("modal").showModal();
}
let samples = {},
  extra = [],
  originLabel = "Sample draft",
  moduleName = "loan_check",
  metrics = null;
function guide() {
  dialog(
    "Migration guide",
    '<p>Try Repair failures on the loan draft. Compare the original and repaired runs, inspect the rules and review the Python before approving.</p><p>Local translation derives the Python directly from the source. Gemini proposes its own conditions and outputs when enabled. Test results apply only to the displayed inputs.</p><p>Import free-format ASCII COBOL using the sample layout, one statement per line. Use 1–3 unsigned PIC 9(n) fields with widths 1–8, ACCEPT, nested IF / ELSE / END-IF and DISPLAY with double-quoted labels. Put each AND or OR condition on its own line. Keep single spaces between tokens. No comments, loops, file access or arithmetic.</p><p>In Python, edit comparisons, connectors and output strings while preserving the line layout. History retains the last 30 runs on this device including code. Use public data only.</p><button onclick="download(\'loan_check.cob\',samples.loan_check)">Download COBOL template</button><button onclick="location.reload()">Reset sample</button>',
  );
}
function choose(id) {
  if (!samples[id]) return;
  data = null;
  source = samples[id];
  extra = [];
  moduleName = id;
  candidate = id === "loan_check" ? baseline : "";
  $("name").textContent = id + ".cob";
  $("example").value = id;
  originLabel = "Sample draft";
  editing = false;
  showCode();
  run(id === "loan_check" ? "verify" : "local");
}
function upload() {
  dialog(
    "Import COBOL",
    '<p>Choose a decision module up to 8 KB. See Guide for the supported layout. Import runs local translation and verification.</p><input id="file" type="file" accept=".cob,.cbl">',
  );
  $("file").onchange = async (e) => {
    const f = e.target.files[0];
    if (!f) return;
    if (f.size > 8000) return alert("Maximum file size is 8 KB.");
    const text = (await f.text()).replaceAll("\r\n", "\n").trim();
    if (busy) return;
    $("modal").close();
    source = text;
    data = null;
    candidate = "";
    extra = [];
    moduleName = "custom";
    $("name").textContent = f.name;
    $("example").value = "custom";
    showCode();
    run("local");
  };
}
async function copyCode(s) {
  try {
    await navigator.clipboard.writeText(s);
    message("Copied to clipboard.");
  } catch {
    dialog("Copy manually", "<pre>" + esc(s) + "</pre>");
  }
}
function message(s, error = false) {
  $("notice").className = error ? "error" : "";
  $("notice").textContent = s;
}
const count = (d) => d.rows.filter((r) => r.ok).length;
function render() {
  document.querySelector(".detail")?.remove();
  const passed = data ? count(data) : 0,
    ok = data && passed === data.rows.length;
  $("approve").disabled = !ok || data.approved;
  for (const id of ["report", "rules", "custom"]) $(id).disabled = !data;
  $("fix").disabled = !data || ok;
  $("status").textContent = data
    ? originLabel +
      " · " +
      (data.approved
        ? "Approved"
        : ok
          ? "Awaiting review"
          : "Mismatch detected")
    : "Unverified draft";
  $("summary").textContent = data ? data.ms + " ms" : "Pending";
  $("pyname").textContent = (data?.name || moduleName) + ".py";
  if (!data) {
    $("results").innerHTML =
      '<p style="padding:0 20px">Run verification to compare the current draft.</p>';
    return;
  }
  if (!ok) {
    for (const n of data.differences || [])
      $("python").children[n - 1].className = "mismatch";
    const mismatch = data.rows.find((r) => !r.ok);
    $("status").textContent =
      originLabel + " · " + (data.rows.length - passed) + " mismatches";
    $("target").insertAdjacentHTML(
      "beforeend",
      '<div class="detail"><b>First mismatch</b><p>' +
        data.fields
          .map((n, i) => esc(n) + " = " + mismatch.inputs[i])
          .join(" · ") +
        '</p><div class="row wrap"><span class="badge pass">Expected ' +
        esc(mismatch.original) +
        '</span><span class="badge fail">Got ' +
        esc(mismatch.actual) +
        "</span></div></div>",
    );
  }
  const rows = data.rows;
  const visible = rows
    .map((r, i) => ({ ...r, i }))
    .filter(
      (r) =>
        !$("filter").selectedIndex ||
        r.ok === ($("filter").selectedIndex === 2),
    )
    .sort((a, b) => a.ok - b.ok);
  $("results").innerHTML =
    '<div class="row stats"><div><b>' +
    Math.round((100 * passed) / rows.length) +
    '%</b><span>Output parity</span></div><div class="track">' +
    rows
      .map(
        (r, i) =>
          '<a href="#tc' +
          i +
          '" onclick="resetFilter()" class="' +
          (r.ok ? "" : "bad") +
          '" title="' +
          esc(r.inputs.join(", ")) +
          '"></a>',
      )
      .join("") +
    "</div><div><b>" +
    rows.length +
    '</b><span>Tests</span></div><div><b style="color:#078265">' +
    passed +
    '</b><span>Passed</span></div><div><b style="color:#cb4557">' +
    (rows.length - passed) +
    "</b><span>Failed</span></div></div><table><tr><th>Test case</th>" +
    data.fields.map((n) => "<th>" + esc(n) + "</th>").join("") +
    "<th>COBOL output</th><th>Python output</th><th>Status</th></tr>" +
    visible
      .map(
        (r) =>
          '<tr id="tc' +
          r.i +
          '"><td>' +
          (r.i >= data.generated ? "Custom " : "TC-") +
          String(r.i + 1).padStart(2, "0") +
          "</td>" +
          r.inputs.map((n) => "<td>" + n + "</td>").join("") +
          "<td>" +
          esc(r.original) +
          "</td><td>" +
          esc(r.actual) +
          '</td><td><span class="badge ' +
          (r.ok ? 'pass">✓ Passed' : 'fail">× Failed') +
          "</span></td></tr>",
      )
      .join("") +
    "</table>" +
    (visible.length
      ? ""
      : '<p style="margin-left:20px">No matching tests.</p>');
}
function resetFilter() {
  if ($("filter").selectedIndex) {
    $("filter").selectedIndex = 0;
    render();
  }
}
async function request(route, repair = false) {
  const res = await fetch("/" + route, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ source, candidate, extra, repair }),
  });
  const value = await res.json();
  if (value.error) {
    if (value.usage) metrics = value.usage;
    throw Error(value.error);
  }
  return value;
}
function record(error = "") {
  runs.unshift({
    date: new Date().toISOString(),
    file: $("name").textContent,
    source,
    candidate,
    extra,
    originLabel,
    metrics,
    data,
    error,
  });
  runs = runs.slice(0, 30);
  try {
    localStorage.setItem("lensHistoryV2", JSON.stringify(runs));
  } catch {
    message("Browser storage full. Export this run now.", true);
  }
}
let baseline = "";
async function run(route = "verify") {
  if (busy) return;
  if (editing) editCode();
  busy = true;
  message("");
  document
    .querySelectorAll("main button,header button,select")
    .forEach((b) => (b.disabled = true));
  const start = performance.now();
  const previous = { data, candidate, metrics, originLabel };
  try {
    if (route === "sample") {
      const sample = await request("sample");
      samples = sample.samples;
      baseline = sample.candidate;
      source = samples.loan_check;
      candidate = baseline;
      ready = sample.ready;
      $("mode").textContent = ready ? "Gemini configured" : "Local mode";
    }
    const repairing = route === "repair";
    const attempts = repairing ? 3 : 1;
    for (let i = 0; i < attempts; i++) {
      metrics = null;
      data = null;
      render();
      document
        .querySelectorAll("main button")
        .forEach((b) => (b.disabled = true));
      $("summary").textContent = "Running…";
      if (route === "local") {
        originLabel = "Local translator";
        candidate = (await request("local")).candidate;
      }
      if (route === "ai" || repairing) {
        originLabel = repairing
          ? "Gemini repair " + (i + 1)
          : "Gemini translation";
        message(originLabel + " in progress…");
        const { candidate: proposal, ...info } = await request("ai", repairing);
        candidate = proposal;
        metrics = info;
      }
      showCode();
      data = await request("verify");
      data.elapsedMs = Math.round(performance.now() - start);
      record();
      if (!repairing || count(data) === data.rows.length) break;
    }
    $("filter").selectedIndex = 0;
    if (metrics)
      message(
        metrics.model +
          " · " +
          metrics.tokens +
          " tokens · " +
          metrics.retries +
          " retries · " +
          originLabel +
          (metrics.estimatedUSD != null
            ? " · Estimated $" + metrics.estimatedUSD
            : " · Pricing unset"),
      );
    else if (route === "local")
      message(
        "Local translation complete. Inspect the business rules before approving.",
      );
  } catch (e) {
    data = null;
    message(e.message, true);
    record(e.message);
    if ((route === "ai" || route === "repair") && previous.data) {
      data = previous.data;
      candidate = previous.candidate;
      metrics = previous.metrics;
      originLabel = previous.originLabel;
    }
  } finally {
    busy = false;
    document
      .querySelectorAll("main button,header button,select")
      .forEach((b) => (b.disabled = false));
    showCode();
    render();
  }
}
function historyView() {
  const list = runs
    .map(
      (r, i) =>
        "<tr><td>" +
        esc(r.file) +
        "<br><small>" +
        new Date(r.date).toLocaleString() +
        "</small></td><td>" +
        esc(r.originLabel) +
        "<br><small>" +
        esc(r.metrics?.model || "") +
        "</small></td><td>" +
        (r.data
          ? count(r.data) +
            " / " +
            r.data.rows.length +
            "<br>" +
            r.data.ms +
            " ms"
          : esc(r.error)) +
        '</td><td><button onclick="restore(' +
        i +
        ')">Restore</button></td></tr>',
    )
    .join("");
  dialog(
    "Run history",
    "<p>Compare results for the same source and inputs. Times show verification only. Restore reruns locally.</p><table><tr><th>Module</th><th>Method</th><th>Matched</th><th></th></tr>" +
      list +
      '</table><button onclick="download(\'history.json\',JSON.stringify(runs,null,2))">Export history</button><button onclick="clearHistory()">Clear history</button>',
  );
}
function clearHistory() {
  if (confirm("Clear saved runs on this device?")) {
    runs = [];
    localStorage.removeItem("lensHistoryV2");
    $("modal").close();
  }
}
function restore(i) {
  const r = runs[i];
  source = r.source;
  candidate = r.candidate;
  extra = r.extra;
  originLabel = "Restored draft";
  $("name").textContent = r.file;
  $("example").value =
    Object.keys(samples).find((k) => samples[k] === source) || "custom";
  $("modal").close();
  showCode();
  run();
}
function ai() {
  dialog(
    "Gemini translation",
    ready
      ? '<p>Send the current source and a Python layout to Google Gemini for a new draft. Only use public or synthetic programs.</p><button class="primary" onclick="startMode(\'ai\')">Translate and verify</button>'
      : "<p>Set GEMINI_API_KEY on the server and restart. With Docker Compose, copy .env.example to .env and add the key there. Keep it out of chat and Git.</p><button onclick=\"startMode('local')\">Use local translation</button>",
  );
}
function startMode(mode) {
  $("modal").close();
  run(mode);
}
function repair() {
  dialog(
    "Repair failed cases",
    '<p>The local translator can regenerate this draft from the COBOL rules. All cases will be rerun and the previous version stays in history.</p><button class="primary" onclick="startMode(\'local\')">Repair locally</button>' +
      (ready
        ? "<p>Gemini repair sends the source, draft and mismatches to Google for up to three proposals. Only use public data.</p><button onclick=\"startMode('repair')\">Repair with Gemini</button>"
        : ""),
  );
}
function mapping() {
  dialog(
    "Business rules & source mapping",
    "<p>Select a rule to locate it in both programs. These are the original rules. Review any output differences separately.</p><table><tr><th>COBOL</th><th>Python</th><th>Source rule</th></tr>" +
      data.rules
        .map(
          (r, i) =>
            '<tr class="rule" onclick="locate(' +
            i +
            ')"><td>' +
            r.start +
            (r.start !== r.end ? "–" + r.end : "") +
            "</td><td>" +
            r.python +
            "</td><td>" +
            esc(r.rule) +
            "</td></tr>",
        )
        .join("") +
      "</table>",
  );
}
function locate(i) {
  $("modal").close();
  showCode();
  const r = data.rules[i];
  for (let k = r.start; k <= r.end; k++)
    $("original").children[k - 1].className = "focus";
  $("python").children[r.python - 1].className = "focus";
  for (const id of ["original", "python"])
    $(id).querySelector(".focus").scrollIntoView({ block: "nearest" });
}
function tests() {
  dialog(
    "Additional test inputs",
    "<p>" +
      data.generated +
      " boundary cases run automatically. Add up to 20 rows, comma separated in this order.</p><b>" +
      data.fields
        .map((n, i) => esc(n) + " (0–" + data.limits[i] + ")")
        .join(", ") +
      '</b><textarea id="testinput" aria-label="Additional cases">' +
      extra.map((row) => row.join(",")).join("\n") +
      '</textarea><button class="primary" onclick="applyCases()">Run with these inputs</button>',
  );
}
function applyCases() {
  const rows = $("testinput")
    .value.split("\n")
    .filter((s) => s.trim())
    .map((s) =>
      s.split(",").map((x) => (/^\d+$/.test(x.trim()) ? Number(x) : NaN)),
    );
  if (
    rows.length > 20 ||
    rows.some(
      (r) =>
        r.length !== data.fields.length ||
        r.some((x, i) => !Number.isInteger(x) || x > data.limits[i]),
    )
  )
    return alert("Check the number of fields, limits and row count.");
  extra = rows;
  startMode("verify");
}
function download(name, text) {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([text]));
  a.download = name;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}
function save() {
  download(
    "verification.json",
    JSON.stringify(
      { source, candidate, originLabel, metrics, extra, ...data },
      null,
      2,
    ),
  );
}
function reject() {
  if (confirm("Discard this draft? Previous runs stay in history.")) {
    candidate = "";
    data = null;
    showCode();
    render();
    message(
      "Draft rejected. Use Local translation or Gemini for a new proposal.",
    );
  }
}
function approveDraft() {
  data.approved = true;
  record();
  render();
  download(data.name + ".py", candidate);
}
run("sample");
