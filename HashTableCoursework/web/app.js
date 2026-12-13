"use strict";

const byId = (id) => document.getElementById(id);
const setup = byId("setup");
const form = byId("controls");
const bucketList = byId("buckets");
const result = byId("result");
const calculation = byId("calculation");
const retry = byId("retry");
const captions = { put: "Добавить в таблицу", find: "Найти ключ", delete: "Удалить ключ" };
const hashNames = { additive: "Аддитивная", polynomial: "Полиномиальная" };
const coefficient = new Intl.NumberFormat("ru", { maximumSignificantDigits: 4 });
const percent = new Intl.NumberFormat("ru", { style: "percent", maximumFractionDigits: 2 });
const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
let state = null;
let editing = false;
let busy = false;

function element(tag, className, text) {
  const node = document.createElement(tag);
  node.className = className;
  node.textContent = text;
  return node;
}

function makeChain(pairs, oldPairs, activeKey) {
  const chain = element("div", "chain", "");
  if (!pairs.length) chain.append(element("span", "empty", "пусто"));
  const oldValues = new Map(oldPairs);
  pairs.forEach(([key, value], index) => {
    if (index) {
      const arrow = element("span", "link", "→");
      arrow.setAttribute("aria-hidden", "true");
      chain.append(arrow);
    }
    const node = element("span", "node", "");
    node.classList.toggle("hit", key === activeKey);
    node.classList.toggle("new", key === activeKey && oldValues.get(key) !== value);
    node.append(element("b", "", key), element("small", "", value));
    chain.append(node);
  });
  return chain;
}

function samePairs(a, b) {
  return a.length === b.length && a.every(([key, value], i) => key === b[i][0] && value === b[i][1]);
}

function drawBuckets(next, previous) {
  const rebuild = next.table_id !== previous?.table_id || next.buckets.length !== previous?.buckets.length;
  const rows = document.createDocumentFragment();
  let longest = 0;
  next.buckets.forEach((pairs, index) => {
    longest = Math.max(longest, pairs.length);
    const active = index === next.index;
    let row;
    if (rebuild) {
      row = element("li", "row", "");
      row.setAttribute("aria-label", "Корзина " + index);
      if (index < 9) {
        row.classList.add("entering");
        row.style.setProperty("--delay", index * 18 + "ms");
      }
      row.append(element("span", "index", String(index).padStart(2, "0")),
        makeChain(pairs, [], active ? next.key : null));
      rows.append(row);
    } else {
      row = bucketList.children[index];
      if (!samePairs(pairs, previous.buckets[index])) {
        row.lastElementChild.replaceWith(makeChain(pairs, previous.buckets[index], active ? next.key : null));
      } else if (active || index === previous.index) {
        row.querySelectorAll(".node").forEach((node) => {
          node.classList.toggle("hit", active && node.firstElementChild.textContent === next.key);
        });
      }
    }
    row.classList.toggle("active", active);
    if (active) row.setAttribute("aria-current", "true");
    else row.removeAttribute("aria-current");
  });
  if (rebuild) bucketList.replaceChildren(rows);
  if (next.table_id !== previous?.table_id) bucketList.scrollTop = 0;
  byId("longest").textContent = longest;
  const active = bucketList.children[next.index];
  if (active) {
    const box = bucketList.getBoundingClientRect();
    const rowBox = active.getBoundingClientRect();
    if (rowBox.top < box.top || rowBox.bottom > box.bottom) {
      bucketList.scrollTo({ top: bucketList.scrollTop + rowBox.top - box.top,
        behavior: reducedMotion.matches ? "instant" : "smooth" });
    }
  }
}

function acceptState(next) {
  const previous = state;
  state = next;
  const ready = Boolean(next.table_id);
  byId("empty-board").hidden = ready;
  byId("live-board").hidden = !ready;
  byId("capacity").textContent = ready ? "Корзин · " + next.buckets.length : "";
  byId("size").textContent = ready ? next.size : "—";
  const load = byId("load");
  load.textContent = ready ? coefficient.format(next.alpha) : "—";
  if (ready && next.alpha !== previous?.alpha && !reducedMotion.matches) {
    load.getAnimations().forEach((animation) => animation.cancel());
    load.animate([
      { opacity: .35, transform: "translateY(3px)" },
      { opacity: 1, transform: "translateY(0)" }
    ], { duration: 240, easing: "ease-out" });
  }
  byId("load-breakdown").textContent = ready
    ? next.size + " / " + next.buckets.length + " · " + percent.format(next.alpha) : "n / m";
  if (ready) {
    drawBuckets(next, previous);
    const s = next.settings;
    byId("config-summary").textContent = hashNames[s.hash_function] + " · Авторехеширование " +
      (s.auto_resize ? "включено" : "выключено");
  } else {
    bucketList.replaceChildren();
    byId("longest").textContent = "—";
  }
}

function draft() {
  return { hash_function: byId("hash-function").value, capacity: byId("initial-capacity").valueAsNumber,
    auto_resize: byId("auto-resize").checked };
}

function settingsChanged() {
  const current = state?.settings;
  const next = draft();
  return current && (next.hash_function !== current.hash_function ||
    next.capacity !== current.capacity || next.auto_resize !== current.auto_resize);
}

function updateSetup() {
  const changed = settingsChanged();
  byId("resize-hint").textContent = byId("auto-resize").checked
    ? "При α ≥ 1 следующая вставка нового ключа удвоит число корзин."
    : "Число корзин постоянно. При коллизиях растут цепочки.";
  byId("reset-hint").hidden = !changed;
  byId("cancel").hidden = !changed;
  byId("create").textContent = state?.table_id
    ? (changed ? "Применить и очистить" : "Вернуться к таблице") : "Создать таблицу";
}

function showView() {
  const inSetup = editing || !state?.table_id;
  byId("setup-view").hidden = !inSetup;
  byId("work-view").hidden = inSetup;
  if (inSetup) {
    if (state?.settings) {
      byId("hash-function").value = state.settings.hash_function;
      byId("initial-capacity").value = state.settings.capacity;
      byId("auto-resize").checked = state.settings.auto_resize;
    }
    updateSetup();
  }
}

function updateAction() {
  const action = form.elements.action.value;
  byId("value-field").hidden = action !== "put";
  byId("value").disabled = action !== "put";
  byId("submit").textContent = captions[action];
}

function lockControls(locked) {
  busy = locked;
  byId("setup-fields").disabled = locked || !state;
  byId("fields").disabled = locked || !state?.table_id || editing;
  byId("edit").disabled = locked;
  retry.disabled = locked;
}

async function api(path, data) {
  let response;
  try {
    response = await fetch(path, data ? {
      method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(data)
    } : {});
  } catch {
    throw new Error("Нет связи с сервером. Проверьте, что web_server.py запущен.");
  }
  if (!response.headers.get("content-type")?.includes("application/json")) {
    throw new Error("Откройте страницу по адресу, который вывел web_server.py.");
  }
  const payload = await response.json();
  if (!response.ok) {
    const error = new Error(payload.error || "Не удалось выполнить запрос.");
    error.state = payload.state;
    error.status = response.status;
    throw error;
  }
  return payload;
}

async function run(button, task) {
  if (busy) return;
  lockControls(true);
  retry.hidden = true;
  button.setAttribute("aria-busy", "true");
  let focus;
  try {
    focus = await task();
  } catch (error) {
    if (error.state) {
      editing = false;
      acceptState(error.state);
      showView();
    }
    result.textContent = error.message;
    calculation.textContent = "";
    retry.hidden = error.status === 400 || error.status === 409;
  } finally {
    button.removeAttribute("aria-busy");
    lockControls(false);
    if (focus) focus.focus({ preventScroll: true });
  }
}

async function loadTable() {
  if (busy) return;
  result.textContent = "Загружаем параметры…";
  calculation.textContent = "";
  result.parentElement.setAttribute("aria-busy", "true");
  try {
    await run(retry, async () => {
      acceptState(await api("/api/table"));
      editing = false;
      showView();
      result.textContent = "";
    });
  } finally {
    result.parentElement.removeAttribute("aria-busy");
  }
}

setup.addEventListener("input", updateSetup);
setup.addEventListener("submit", (event) => {
  event.preventDefault();
  const settings = draft();
  if (state?.table_id && !settingsChanged()) {
    closeSetup();
    return;
  }
  const replacing = Boolean(state?.table_id);
  run(byId("create"), async () => {
    const next = await api("/api/table", { ...settings, table_id: state.table_id });
    acceptState(next);
    editing = false;
    form.reset();
    updateAction();
    showView();
    result.textContent = replacing ? "Параметры применены. Таблица пуста." : "Таблица создана. Добавьте первую пару.";
    calculation.textContent = "";
    return byId("key");
  });
});

byId("edit").addEventListener("click", () => {
  editing = true;
  showView();
  lockControls(false);
  result.textContent = "";
  calculation.textContent = "";
  byId("hash-function").focus({ preventScroll: true });
});

function closeSetup() {
  editing = false;
  showView();
  lockControls(false);
  byId("edit").focus({ preventScroll: true });
}
byId("cancel").addEventListener("click", closeSetup);

form.addEventListener("change", (event) => {
  if (event.target.name === "action") updateAction();
});
form.addEventListener("submit", (event) => {
  event.preventDefault();
  if (!state?.table_id || editing) return;
  const data = Object.fromEntries(new FormData(form));
  data.table_id = state.table_id;
  const oldCapacity = state.buckets.length;
  run(byId("submit"), async () => {
    const next = await api("/api/operation", data);
    acceptState(next);
    const capacity = next.buckets.length;
    result.textContent = next.message + (capacity > oldCapacity
      ? " Число корзин выросло с " + oldCapacity + " до " + capacity + "." : "");
    calculation.textContent = next.hash + " mod " + capacity + " = " + next.index;
    return byId("key");
  });
});

retry.addEventListener("click", loadTable);
document.querySelector(".bar a").addEventListener("click", () => { byId("principle").open = true; });
const calculator = byId("calculator");
function revealModel() { calculator.parentElement.classList.add("model-ready"); }
calculator.addEventListener("poster-dismissed", revealModel);
calculator.addEventListener("error", () => calculator.parentElement.classList.remove("model-ready"));
if (calculator.modelIsVisible) revealModel();
loadTable();
