import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

type Arm = "WI" | "RE" | "MT" | "CE";
interface Case { id: string; label: number; votes: Record<Arm, number[]> }
interface GazeData extends StudyData { cases: Case[]; f_per_repeat: Record<Arm, number[]>; mean_f: Record<Arm, number> }

const ARMS: Arm[] = ["WI", "RE", "MT", "CE"];
const ARM_NAMES: Record<Arm, string> = { WI: "Whole image", RE: "Random-template ensemble", MT: "Gaze templates (MT)", CE: "Whole-image cluster ensemble" };
const PREFS_KEY = "gaze-templates-bench";
const SAVED_CASE = "womens_high_heels_385";
const REPEATS = 10;

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;

const count = (v: number[], upTo = REPEATS) => v.slice(0, upTo).reduce((s, x) => s + x, 0);
const pretty = (id: string) => id.replace(/_/g, " ");
const majority = (v: number[]) => count(v) >= 5;

function strip(c: Case, shown: number, label: string): string {
  const rows = ARMS.map((arm) => {
    const cells = c.votes[arm].map((v, i) => {
      const hidden = i >= shown;
      const cls = hidden ? "cell pending" : v ? "cell yes" : "cell no";
      return `<span class="${cls}" title="Repeat ${i + 1}: ${hidden ? "not shown yet" : v ? "pointy" : "not pointy"}"></span>`;
    }).join("");
    return `<div class="strip-row arm-${arm}"><span class="arm-name">${ARM_NAMES[arm]}</span><span class="cells" aria-hidden="true">${cells}</span><span class="tally">${count(c.votes[arm], shown)} of ${shown}</span></div>`;
  }).join("");
  const truth = c.label ? "pointy" : "not pointy";
  return `<div class="strip" role="group" aria-label="${label}"><p class="truth">Majority of participants: <strong>${truth}</strong></p>${rows}</div>`;
}

function chart(data: GazeData): string {
  const w = 680, left = 260, right = 24, rowH = 44, top = 16, h = top + ARMS.length * rowH + 56;
  const x = (f: number) => left + (f / 0.5) * (w - left - right);
  const ticks = [0, 0.1, 0.2, 0.3, 0.4, 0.5].map((t) => `<line x1="${x(t)}" x2="${x(t)}" y1="${top}" y2="${h - 44}" class="grid"/><text x="${x(t)}" y="${h - 26}" class="tick" text-anchor="middle">${t.toFixed(1)}</text>`).join("");
  const rows = ARMS.map((arm, r) => {
    const y = top + r * rowH + rowH / 2;
    const m = data.mean_f[arm];
    const dots = data.f_per_repeat[arm].map((f, i) => `<circle cx="${x(f)}" cy="${y + ((i % 5) - 2) * 3}" r="4.5" class="dot dot-${arm}"/>`).join("");
    return `<text x="${left - 16}" y="${y - 2}" text-anchor="end" class="row-label">${ARM_NAMES[arm]}<tspan x="${left - 16}" dy="15" class="mean-label">mean ${m.toFixed(3)}</tspan></text>${dots}<line x1="${x(m)}" x2="${x(m)}" y1="${y - 14}" y2="${y + 14}" class="mean mean-${arm}"/>`;
  }).join("");
  const desc = ARMS.map((a) => `${ARM_NAMES[a]} mean ${data.mean_f[a].toFixed(3)}`).join(", ");
  return `<svg viewBox="0 0 ${w} ${h}" width="${w}" role="img" aria-label="Pointy F per repeat. ${desc}">${ticks}${rows}<text x="${(left + w) / 2}" y="${h - 4}" class="tick" text-anchor="middle">F on pointy</text></svg>`;
}

function render(data: GazeData): void {
  const claims = new Map(data.claims.map((c) => [c.id, c.text]));
  document.querySelectorAll<HTMLElement>("[data-claim]").forEach((el) => { el.textContent = claims.get(el.dataset.claim!) ?? ""; });
  $("#evidence-list").innerHTML = data.claims.map((c) => `<li><span class="mono">${c.id}</span> ${c.text}</li>`).join("");

  const saved = data.cases.find((c) => c.id === SAVED_CASE)!;
  $("#saved-strip").innerHTML = strip(saved, REPEATS, `Votes for ${pretty(saved.id)}`);
  $("#saved-caption").textContent = `${pretty(saved.id)}: MT said pointy in ${count(saved.votes.MT)} of ${REPEATS} repeats, CE in ${count(saved.votes.CE)} of ${REPEATS}, while most participants said not pointy. It is one of the 2 images that separate the two methods.`;
  $("#chart").innerHTML = chart(data);

  const prefs = readPrefs(PREFS_KEY, { filter: "all", a: "MT", b: "CE", caseId: SAVED_CASE });
  const valid = (a: string): a is Arm => (ARMS as string[]).includes(a);
  let state = {
    filter: ["all", "pos", "neg", "split"].includes(prefs.filter) ? prefs.filter : "all",
    a: valid(prefs.a) ? prefs.a : "MT" as Arm,
    b: valid(prefs.b) ? prefs.b : "CE" as Arm,
    caseId: data.cases.some((c) => c.id === prefs.caseId) ? prefs.caseId : SAVED_CASE,
    shown: REPEATS,
  };
  const save = () => writePrefs(PREFS_KEY, { filter: state.filter, a: state.a, b: state.b, caseId: state.caseId });

  const filterSel = $<HTMLSelectElement>("#filter");
  const armA = $<HTMLSelectElement>("#arm-a");
  const armB = $<HTMLSelectElement>("#arm-b");
  const opts = ARMS.map((a) => `<option value="${a}">${ARM_NAMES[a]}</option>`).join("");
  armA.innerHTML = opts; armB.innerHTML = opts;
  filterSel.value = state.filter; armA.value = state.a; armB.value = state.b;

  const visible = () => data.cases.filter((c) =>
    state.filter === "pos" ? c.label === 1 : state.filter === "neg" ? c.label === 0 : state.filter === "split" ? majority(c.votes.MT) !== majority(c.votes.CE) : true);

  const current = () => data.cases.find((c) => c.id === state.caseId)!;
  const selectVisibleCase = () => {
    const list = visible();
    if (list.length && !list.some((c) => c.id === state.caseId)) {
      state.caseId = list[0].id;
      state.shown = REPEATS;
    }
  };

  function drawList(): void {
    const list = visible();
    $("#list-count").textContent = `${list.length} of ${data.cases.length} images`;
    $("#case-list").innerHTML = list.map((c) => `<li><button type="button" class="case-btn" data-case="${c.id}" aria-pressed="${c.id === state.caseId}"><span>${pretty(c.id)}</span><span class="mono">MT ${count(c.votes.MT)}, CE ${count(c.votes.CE)}</span></button></li>`).join("");
  }

  function drawCase(): void {
    const c = current();
    $("#case-title").textContent = pretty(c.id);
    $("#case-strip").innerHTML = strip(c, state.shown, `Votes for ${pretty(c.id)}`);
    const a = count(c.votes[state.a]), b = count(c.votes[state.b]);
    const same = c.votes[state.a].filter((v, i) => v === c.votes[state.b][i]).length;
    $("#compare-result").textContent = state.a === state.b
      ? "Pick two different methods to compare."
      : `${ARM_NAMES[state.a]} said pointy in ${a} of ${REPEATS} repeats, ${ARM_NAMES[state.b]} in ${b} of ${REPEATS}. They gave the same answer in ${same} of ${REPEATS} repeats.`;
  }

  const playstate = $("#playstate");
  const playBtn = $<HTMLButtonElement>("#play");
  const syncMotion = () => { playBtn.hidden = reducedMotion.matches; };
  syncMotion();
  reducedMotion.addEventListener("change", syncMotion);
  const playback = new Playback(REPEATS, 600, (i) => { state.shown = i + 1; drawCase(); }, (s) => { playstate.textContent = s; });

  filterSel.addEventListener("change", () => {
    playback.pause();
    state.filter = filterSel.value;
    selectVisibleCase();
    save(); drawList(); drawCase();
  });
  armA.addEventListener("change", () => { state.a = armA.value as Arm; save(); drawCase(); });
  armB.addEventListener("change", () => { state.b = armB.value as Arm; save(); drawCase(); });
  $("#case-list").addEventListener("click", (e) => {
    const btn = (e.target as HTMLElement).closest<HTMLButtonElement>("[data-case]");
    if (!btn) return;
    playback.pause();
    state = { ...state, caseId: btn.dataset.case!, shown: REPEATS };
    save(); drawList(); drawCase();
    document.querySelector<HTMLButtonElement>(`[data-case="${state.caseId}"]`)?.focus();
  });
  playBtn.addEventListener("click", () => { playback.jump(0); playback.play(); });
  $("#pause").addEventListener("click", () => playback.pause());
  $("#reset").addEventListener("click", () => { playback.pause(); playback.jump(REPEATS - 1); });
  $("#export").addEventListener("click", () => {
    const c = current();
    downloadJson(`gaze-templates-case-${c.id}.json`, {
      attribute: "pointy", case_id: c.id, majority_label: c.label,
      compare: { a: state.a, b: state.b, a_pointy_repeats: count(c.votes[state.a]), b_pointy_repeats: count(c.votes[state.b]), repeats: REPEATS },
      votes: c.votes,
    }, data, ["C1", "C4"]);
  });

  selectVisibleCase();
  save();
  drawList();
  drawCase();
}

async function start(): Promise<void> {
  status.hidden = false;
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = (await loadData()) as GazeData;
    if (!Array.isArray(data.cases) || !data.f_per_repeat) throw new Error("unexpected data shape");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    status.hidden = true;
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

$("#retry").addEventListener("click", () => void start());
void start();
