"use strict";

const $ = (id) => document.getElementById(id);
const storageKey = "sql-klausurtrainer-v1";
const defaults = { solved: {}, drafts: {}, examDrafts: {}, examReport: null, lecture: "04", task: "04-01", examTask: null };
let saved;
try {
  saved = { ...defaults, ...JSON.parse(localStorage.getItem(storageKey) || "{}") };
} catch {
  saved = { ...defaults };
}

let catalog;
let exerciseById;
let mode = "learn";
let active;
let tables = [];
let showingRows = false;
let viewVersion = 0;
let running = false;
const dataCache = new Map();
const lastResults = new Map();

function persist() {
  try {
    localStorage.setItem(storageKey, JSON.stringify(saved));
  } catch {
    // The current session keeps working if browser storage is disabled.
  }
}

function element(tag, label, className) {
  const item = document.createElement(tag);
  if (label !== undefined) item.textContent = label;
  if (className) item.className = className;
  return item;
}

async function request(path, data) {
  const options = data === undefined ? undefined : {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  };
  const response = await fetch(path, options);
  const payload = await response.json();
  if (!response.ok) throw new Error(payload.message || "Die Anfrage ist fehlgeschlagen.");
  return payload;
}

function lectureTasks(lecture) {
  return catalog.exercises.filter((task) => task.id.startsWith(lecture + "-"));
}

function currentTasks() {
  return mode === "learn" ? lectureTasks(saved.lecture) : catalog.exam.map(({ id }) => exerciseById.get(id));
}

function renderLectures() {
  const nav = $("lectures");
  nav.replaceChildren();
  for (const lecture of catalog.lectures) {
    const tasks = lectureTasks(lecture.id);
    const count = tasks.filter((task) => saved.solved[task.id]).length;
    const selected = mode === "learn" && saved.lecture === lecture.id;
    const button = element("button", undefined, "lecture-button");
    button.type = "button";
    if (selected) button.setAttribute("aria-current", "page");
    button.append(
      element("span", "VL" + lecture.id, "lecture-code"),
      element("span", lecture.title, "lecture-title"),
      element("span", count + "/" + tasks.length, "lecture-count"),
    );
    button.addEventListener("click", () => {
      mode = "learn";
      saved.lecture = lecture.id;
      const next = tasks.find((task) => !saved.solved[task.id]) || tasks[0];
      if (!tasks.some((task) => task.id === saved.task)) saved.task = next.id;
      showTask(saved.task);
      closeMobileMenu();
    });
    nav.append(button);
  }

  $("exam-mode").setAttribute("aria-pressed", String(mode === "exam"));
  const count = catalog.exercises.filter((task) => saved.solved[task.id]).length;
  $("progress-count").textContent = count + " / " + catalog.exercises.length;
  $("progress").max = catalog.exercises.length;
  $("progress").value = count;
}

function renderHeading() {
  if (mode === "exam") {
    $("context").textContent = "PROBEKLAUSUR";
    $("page-title").textContent = "20-Punkte-Training";
    $("page-description").textContent = "Sechs Aufgaben zur Basissyntax. Die Rückmeldung erscheint nach der Auswertung.";
  } else {
    const lecture = catalog.lectures.find(({ id }) => id === saved.lecture);
    $("context").textContent = "VORLESUNG " + lecture.id;
    $("page-title").textContent = lecture.title;
    $("page-description").textContent = lecture.description;
  }
}

function renderTaskList() {
  const tasks = currentTasks();
  const select = $("task-list");
  select.replaceChildren();
  tasks.forEach((task, index) => {
    const solved = mode === "learn" && saved.solved[task.id];
    const draft = mode === "exam" && saved.examDrafts[task.id]?.trim();
    const prefix = solved ? "✓ " : draft ? "• " : "";
    const points = mode === "exam" ? " · " + catalog.exam[index].points + " P." : "";
    const option = element("option", prefix + (index + 1) + ". " + task.title + points);
    option.value = task.id;
    select.append(option);
  });
  const position = tasks.findIndex((task) => task.id === active.id);
  select.value = active.id;
  $("task-label").textContent = "Aufgabe " + (position + 1) + " von " + tasks.length;
  $("prev").disabled = position === 0;
  $("next").disabled = position === tasks.length - 1;
}

function toggleBox(name, open) {
  $(name).setAttribute("aria-expanded", String(open));
  $(name + "-box").hidden = !open;
}

async function showTask(id) {
  const version = ++viewVersion;
  active = exerciseById.get(id);
  if (mode === "learn") saved.task = id;
  else saved.examTask = id;
  persist();
  renderLectures();
  renderHeading();
  renderTaskList();
  renderExamReport();

  const exam = mode === "exam";
  $("task-title").textContent = active.title;
  $("task-prompt").textContent = active.prompt;
  $("level").textContent = exam ? catalog.exam.find((item) => item.id === active.id).points + " Punkte"
    : active.extra ? "Vertiefung" : "Basis";
  $("level").classList.toggle("extra", !exam && active.extra);
  $("sheets").textContent = exam ? "VL" + active.id.slice(0, 2) : "PDF S. " + active.sheets;
  $("sql").value = (exam ? saved.examDrafts : saved.drafts)[id] || "";
  $("sql").setSelectionRange(0, 0);
  $("sql").scrollTop = 0;
  updateLines();
  $("helper-actions").hidden = exam;
  for (const name of ["hint", "expected", "solution"]) {
    toggleBox(name, false);
    $(name).disabled = false;
    $(name + "-box").replaceChildren();
  }
  $("run-label").textContent = exam ? "Training auswerten" : "Ausführen & prüfen";
  $("run").disabled = false;
  running = false;
  renderResult(exam ? null : lastResults.get(id));

  $("task-navigation").hidden = false;
  $("workspace").hidden = false;
  $("database-content").replaceChildren(element("p", "Tabellen werden geladen …", "muted"));
  tables = [];
  try {
    if (!dataCache.has(id)) dataCache.set(id, request("/api/data/" + id));
    const data = await dataCache.get(id);
    if (version !== viewVersion) return;
    tables = data.tables;
    renderDatabase();
  } catch (error) {
    dataCache.delete(id);
    if (version === viewVersion) $("database-content").replaceChildren(element("p", error.message, "muted"));
  }
}

function tableView(columns, rows, label) {
  if (!columns.length) return element("p", "Keine Spalten vorhanden.", "muted");
  const frame = element("div", undefined, "table-frame");
  frame.tabIndex = 0;
  frame.setAttribute("role", "region");
  frame.setAttribute("aria-label", label);
  const table = element("table");
  const header = table.createTHead().insertRow();
  for (const column of columns) {
    const th = element("th", column);
    th.scope = "col";
    header.append(th);
  }
  const body = table.createTBody();
  for (const row of rows) {
    const tr = body.insertRow();
    for (const value of row) {
      tr.append(element("td", value === null ? "NULL" : String(value), value === null ? "null-value" : ""));
    }
  }
  frame.append(table);
  return frame;
}

function dataView(table, modeForTable) {
  if (table.missing) return element("p", "Wird in dieser Aufgabe angelegt.", "muted");
  if (modeForTable === "rows") {
    const contents = element("div", undefined, "table-details");
    const count = table.rows.length < table.count ? table.rows.length + " von " + table.count : table.count;
    contents.append(element("p", count + " Zeilen", "row-count"));
    contents.append(tableView(table.columns.map(({ name }) => name), table.rows, table.name));
    return contents;
  }
  const list = element("ul", undefined, "fields");
  for (const field of table.columns) {
    const item = element("li");
    const definition = element("div", undefined, "field-definition");
    definition.append(element("code", field.name), element("small", field.type || "Ausdruck"));
    const codes = element("div", undefined, "field-codes");
    if (field.pk) codes.append(element("span", "PK"));
    else if (field.required) codes.append(element("span", "NOT NULL"));
    if (field.references) codes.append(element("span", "FK"));
    item.append(definition, codes);
    if (field.references) item.append(element("small", "↳ " + field.references, "field-reference"));
    if (field.default !== null) item.append(element("small", "Standard: " + field.default, "field-reference"));
    list.append(item);
  }
  for (const index of table.indexes) {
    const label = index.unique ? "Eindeutig" : index.name;
    list.append(element("li", label + " · " + index.columns.join(", "), "index-details"));
  }
  return list;
}

function renderDatabase() {
  $("schema-tab").setAttribute("aria-pressed", String(!showingRows));
  $("rows-tab").setAttribute("aria-pressed", String(showingRows));
  if (!tables.length) return;
  const content = $("database-content");
  content.replaceChildren();
  for (const [index, table] of tables.entries()) {
    const section = element("details", undefined, "db-table");
    section.open = index === 0 || !showingRows;
    const heading = element("summary");
    heading.append(element("code", table.name));
    if (table.kind === "view") heading.append(element("span", "View", "table-kind"));
    section.append(heading, dataView(table, showingRows ? "rows" : "schema"));
    content.append(section);
  }
}

function renderOutput(target, data) {
  if (data.columns) {
    const count = data.rows.length;
    target.append(element("p", count + (count === 1 ? " Zeile" : " Zeilen"), "row-count"));
    target.append(tableView(data.columns, data.rows, "SQL-Ergebnis"));
  }
  if (data.tables) {
    for (const table of data.tables) {
      target.append(element("h3", table.name, "result-table-name"));
      if (table.missing) {
        target.append(element("p", "Tabelle nicht vorhanden.", "muted"));
        continue;
      }
      if (active.kind === "schema") target.append(dataView(table, "schema"));
      if (active.kind !== "schema" || table.kind === "view" || !table.rows.length) {
        target.append(dataView(table, "rows"));
      }
    }
  }
}

function renderResult(data) {
  $("result-card").hidden = !data;
  if (!data) return;
  const feedback = $("feedback");
  const states = {
    correct: "Richtig gelöst",
    incorrect: "Ergebnis weicht ab",
    error: "SQL konnte nicht ausgeführt werden",
    empty: "SQL fehlt",
  };
  feedback.dataset.state = data.status;
  feedback.replaceChildren(element("strong", states[data.status]), element("p", data.message));
  $("result-table").replaceChildren();
  renderOutput($("result-table"), data);
}

async function disclose(name) {
  const button = $(name);
  const box = $(name + "-box");
  if (!box.hidden) {
    toggleBox(name, false);
    return;
  }
  toggleBox(name, true);
  if (box.childElementCount) return;

  const version = viewVersion;
  button.disabled = true;
  try {
    const result = await request("/api/" + name + "/" + active.id);
    if (version !== viewVersion) return;
    if (name === "hint") {
      box.append(element("p", result.hint));
    } else if (name === "solution") {
      const pre = element("pre");
      pre.append(element("code", result.sql));
      box.append(pre);
    } else {
      renderOutput(box, result);
    }
  } catch (error) {
    if (version === viewVersion) {
      toggleBox(name, false);
      renderResult({ status: "error", message: error.message });
    }
  } finally {
    if (version === viewVersion) button.disabled = false;
  }
}

function updateLines() {
  const sql = $("sql");
  const gutter = $("line-numbers");
  gutter.textContent = sql.value.split("\n").map((_, index) => index + 1).join("\n");
  gutter.scrollTop = sql.scrollTop;
}

function renderExamReport() {
  const box = $("exam-summary");
  box.hidden = mode !== "exam" || !saved.examReport;
  box.replaceChildren();
  if (box.hidden) return;
  const { score, results } = saved.examReport;
  box.append(element("h2", score + " von 20 Punkten"));
  const list = element("ul");
  for (const item of results) {
    const task = exerciseById.get(item.id);
    const total = catalog.exam.find(({ id }) => id === item.id).points;
    const entry = element("li");
    const button = element("button", task.title, "exam-task-link");
    button.type = "button";
    button.addEventListener("click", () => showTask(item.id));
    entry.append(button, element("strong", item.points + " / " + total, "exam-points"));
    if (item.status !== "correct") {
      entry.append(element("small", item.status === "empty" ? "Ohne Antwort" : item.message));
    }
    list.append(entry);
  }
  box.append(list);
}

async function run() {
  if (!active || running) return;
  const id = active.id;
  const version = viewVersion;
  const exam = mode === "exam";
  running = true;
  $("run").disabled = true;
  $("run-label").textContent = exam ? "Wertet aus …" : "Prüft …";
  try {
    if (exam) {
      const answers = { ...saved.examDrafts };
      const report = await request("/api/exam", { answers });
      if (JSON.stringify(answers) === JSON.stringify(saved.examDrafts)) {
        saved.examReport = report;
        persist();
      }
      if (mode === "exam") {
        renderExamReport();
        if (saved.examReport) $("exam-summary").scrollIntoView({ block: "nearest", behavior: "smooth" });
      }
    } else {
      const sql = $("sql").value;
      const result = await request("/api/grade/" + id, { sql });
      if (saved.drafts[id] === sql || (!saved.drafts[id] && !sql)) lastResults.set(id, result);
      if (result.status === "correct") {
        saved.solved[id] = true;
        persist();
      }
      if (version === viewVersion) {
        if ($("sql").value === sql) renderResult(result);
        renderTaskList();
      }
      renderLectures();
    }
  } catch (error) {
    if (version === viewVersion) renderResult({ status: "error", message: error.message });
  } finally {
    if (version === viewVersion) {
      running = false;
      $("run").disabled = false;
      $("run-label").textContent = exam ? "Training auswerten" : "Ausführen & prüfen";
    }
  }
}

function closeMobileMenu() {
  $("mobile-toggle").textContent = "Vorlesungen öffnen";
  $("mobile-toggle").setAttribute("aria-expanded", "false");
  $("course-nav").classList.remove("open");
}

function navigate(step) {
  const tasks = currentTasks();
  const index = tasks.findIndex(({ id }) => id === active.id);
  if (tasks[index + step]) showTask(tasks[index + step].id);
}

$("task-list").addEventListener("change", (event) => showTask(event.target.value));
$("prev").addEventListener("click", () => navigate(-1));
$("next").addEventListener("click", () => navigate(1));
$("exam-mode").addEventListener("click", () => {
  if (!catalog) return;
  mode = "exam";
  const found = catalog.exam.find(({ id }) => id === saved.examTask);
  showTask(found?.id || catalog.exam[0].id);
  closeMobileMenu();
});
$("mobile-toggle").addEventListener("click", () => {
  const open = $("course-nav").classList.toggle("open");
  $("mobile-toggle").setAttribute("aria-expanded", String(open));
  $("mobile-toggle").textContent = open ? "Vorlesungen schließen" : "Vorlesungen öffnen";
});
$("schema-tab").addEventListener("click", () => { showingRows = false; renderDatabase(); });
$("rows-tab").addEventListener("click", () => { showingRows = true; renderDatabase(); });
$("run").addEventListener("click", run);
for (const name of ["hint", "expected", "solution"]) {
  $(name).addEventListener("click", () => disclose(name));
}

$("sql").addEventListener("input", () => {
  const drafts = mode === "exam" ? saved.examDrafts : saved.drafts;
  drafts[active.id] = $("sql").value;
  if (mode === "exam") {
    saved.examReport = null;
    renderExamReport();
    renderTaskList();
  } else {
    lastResults.delete(active.id);
  }
  renderResult(null);
  persist();
  updateLines();
});
$("sql").addEventListener("scroll", () => { $("line-numbers").scrollTop = $("sql").scrollTop; });
$("sql").addEventListener("keydown", (event) => {
  if ((event.ctrlKey || event.metaKey) && event.key === "Enter") {
    event.preventDefault();
    run();
  }
});

async function start() {
  try {
    catalog = await request("/api/catalog");
    exerciseById = new Map(catalog.exercises.map((task) => [task.id, task]));
    if (!catalog.lectures.some(({ id }) => id === saved.lecture)) saved.lecture = catalog.lectures[0].id;
    const tasks = currentTasks();
    const first = tasks.find((task) => task.id === saved.task) || tasks[0];
    await showTask(first.id);
  } catch (error) {
    $("startup-error").hidden = false;
    $("startup-error").textContent = "Die Übungen konnten nicht geladen werden. " + error.message;
  }
}
start();
