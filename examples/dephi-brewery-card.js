{
const DEPHI_STYLE = `
:host{display:block;color-scheme:dark;--bg:#101820;--panel:#17222d;--stroke:#2a3a47;--ink:#f2f5f7;--muted:#a9bccb;--mint:#77e1bd;--amber:#fac076;--red:#ff9292;font:400 15px/1.45 'Segoe UI',system-ui,sans-serif}
*{box-sizing:border-box}
.shell{max-width:1440px;margin:auto;background:var(--bg);color:var(--ink);border:1px solid var(--stroke);border-radius:22px;padding:clamp(16px,3vw,38px)}
header{display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:wrap;margin-bottom:26px}
.brand{font-size:clamp(22px,3vw,32px);font-weight:770;letter-spacing:-.05em;line-height:1.1;margin:0}
.brand span{color:var(--mint)}
label,select,button,input{font:inherit}
select,input{color:var(--ink);background:#101a24;border:1px solid #526574;border-radius:8px;padding:8px 11px;min-height:44px}
select{max-width:min(100%,300px)}
.intro{border-top:1px solid var(--stroke);padding-top:18px;margin-bottom:18px;display:flex;justify-content:space-between;align-items:flex-end;gap:12px;flex-wrap:wrap}
.intro h2{margin:0;font-size:clamp(22px,4vw,36px);line-height:1.12;letter-spacing:-.045em;overflow-wrap:anywhere}
.sub{margin:5px 0 0;color:var(--muted)}
.status{padding:5px 10px;border-radius:30px;background:#223639;color:var(--mint);white-space:nowrap;font-size:13px;font-weight:650}
.status.bad{background:#402b32;color:var(--red)}
.status.unknown{background:#23313b;color:var(--muted)}
.layout{display:grid;grid-template-columns:minmax(235px,.84fr) minmax(0,2fr);gap:14px;align-items:start}
.metrics,.bottom{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
.metric,.graph,.detail,.control{border:1px solid var(--stroke);background:var(--panel);border-radius:14px;padding:15px;min-width:0}
.metric:first-child{grid-column:span 2;background:linear-gradient(125deg,#20363b,var(--panel) 70%);border-color:#3a5958;padding:18px}
.metric h3,.graph h3,.detail h3,.control h3{margin:0;font-size:15px;font-weight:670}
.metric h3{color:var(--muted);font-size:13px}
.value{font-size:clamp(25px,3.8vw,40px);font-weight:680;line-height:1.04;letter-spacing:-.045em;font-variant-numeric:tabular-nums;margin:9px 0 5px}
.metric:first-child .value{font-size:clamp(46px,6.5vw,75px);color:var(--mint)}
.unit{font-size:.39em;color:var(--muted);letter-spacing:0;margin-inline-start:5px}
.caption,.legend,.feedback{font-size:13px;color:var(--muted);margin:7px 0 0;overflow-wrap:anywhere}
.chart-head,.toolbar,.legend{display:flex;flex-wrap:wrap;align-items:center;gap:8px}
.chart-head{justify-content:space-between;align-items:flex-start}
.toolbar{gap:4px}
button{color:var(--ink);background:#22313e;border:1px solid #425767;border-radius:8px;cursor:pointer;padding:7px 10px;min-height:40px}
button:hover{background:#314657}
button[aria-pressed=true],button.primary{color:#102920;background:var(--mint);border-color:var(--mint);font-weight:680}
button:disabled{opacity:.55;cursor:default}
button:focus-visible,select:focus-visible,input:focus-visible{outline:2px solid var(--amber);outline-offset:3px}
.plot{position:relative;margin:10px 0 0}
canvas{display:block;width:100%;height:clamp(215px,36vw,395px)}
.chart-msg{position:absolute;inset:30px 32px 38px;display:grid;place-items:center;pointer-events:none;color:var(--muted);text-align:center}
.chart-msg[hidden]{display:none}
.legend{gap:14px;margin-top:8px}
.line{display:inline-block;width:19px;border-top:2px solid var(--line);margin-right:5px;vertical-align:middle}
.line.dashed{border-top-style:dashed}
.bottom{margin-top:14px}
.detail dl{margin:8px 0 0}
.detail dl div{display:flex;gap:12px;justify-content:space-between;padding:5px 0;border-bottom:1px solid var(--stroke)}
.detail dl div:last-child{border-bottom:0}
dt{color:var(--muted)}dd{margin:0;text-align:right;overflow-wrap:anywhere}
.detail ul{padding-left:20px;margin:6px 0 0}
.detail li{padding-top:4px;overflow-wrap:anywhere}
.control{margin-top:14px}
.controls{margin-top:9px;display:flex;gap:10px;flex-wrap:wrap;align-items:center}
.feedback{min-height:1.3em}
.batch-workspace{margin-top:14px}
.cloud-history{margin-top:14px;border:1px solid var(--stroke);border-radius:8px;padding:10px}
.cloud-history summary{cursor:pointer;font-weight:650}
.analysis-summary{white-space:pre-wrap}
.analysis-form{grid-template-columns:repeat(2,minmax(0,1fr)) auto}
@media(max-width:680px){.analysis-form{grid-template-columns:1fr}}
.cloud-history canvas{height:clamp(200px,30vw,320px)}
.cloud-history-tools{display:flex;flex-wrap:wrap;gap:8px;margin-top:8px}
.cloud-history-tools label{display:grid;gap:4px;color:var(--muted);font-size:13px}
.batch-pane{margin-top:12px}
.batch-pane h4{margin:12px 0}
.archive-list,.note-list{display:grid;gap:6px;max-height:420px;overflow:auto}
.archive-row{display:flex;justify-content:space-between;align-items:center;text-align:left;gap:12px;flex-wrap:wrap}
.archive-row span,.note-list article div{color:var(--muted);font-size:13px}
.archive-nav{display:flex;justify-content:space-between;align-items:center;gap:6px;margin-top:12px}
.note-list article{border-bottom:1px solid var(--stroke);padding:8px 0}
.note-list article p{margin:4px 0;white-space:pre-wrap;overflow-wrap:anywhere}
.note-form{margin-top:10px;display:grid;grid-template-columns:1fr auto;align-items:end;gap:8px}
.note-form label{display:grid;gap:5px;color:var(--muted);font-size:13px}
.note-form textarea{width:100%;resize:vertical;color:var(--ink);background:#101a24;border:1px solid #526574;border-radius:8px;padding:8px 11px;font:inherit}
@media(max-width:500px){.note-form{grid-template-columns:1fr}}
.inline-control{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:6px;margin-top:12px;align-items:end}
.inline-control label{display:grid;gap:4px;color:var(--muted);font-size:12px}
.inline-control input{width:100%;min-width:0;padding-inline:8px}
.inline-control button{min-height:44px}
.inline-status{grid-column:1/-1;color:var(--muted);font-size:12px;margin:0;overflow-wrap:anywhere}
.inline-status:empty{display:none}
.gas-control{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:5px;margin-top:9px;color:var(--muted);font-size:12px}
.gas-control button{min-height:40px}
@media(min-width:741px) and (max-width:950px){.inline-control{grid-template-columns:1fr}}
@media(max-width:390px){.inline-control{grid-template-columns:1fr}}
@media(max-width:740px){.layout{grid-template-columns:1fr}.metrics{gap:8px}.metric:first-child .value{font-size:50px}.bottom{grid-template-columns:1fr}.graph{padding:11px}}
@media(max-width:420px){.shell{padding:12px;border-radius:14px}.metric{padding:10px}.toolbar{gap:3px}button{padding-inline:7px}canvas{height:226px}.legend{gap:8px}}
`;

const DEPHI_COLORS = ["#77e1bd", "#fac076", "#a9bafa"];
const DEPHI_TIME = [[6, "6 h"], [24, "24 h"], [96, "4 Tage"], [168, "7 Tage"]];
const dephiEscape = (value) => String(value ?? "").replace(/[&<>"']/g, (char) =>
  ({"&":"&amp;", "<":"&lt;", ">":"&gt;", '"':"&quot;", "'":"&#39;"})[char]);
const dephiNumber = (value) =>
  value !== null && value !== undefined && String(value).trim() !== "" && Number.isFinite(Number(value))
    ? Number(value) : null;

const dephiPlato = (value) => {
  const sg = dephiNumber(value);
  return sg === null || sg < 0.9 || sg > 1.2 ? null :
    ((135.997 * sg - 630.272) * sg + 1111.14) * sg - 616.868;
};
function dephiGravity(plato, min, max, step) {
  if (!Number.isFinite(plato) || !Number.isFinite(min) || !Number.isFinite(max) ||
      !(step > 0) || plato < dephiPlato(min) || plato > dephiPlato(max)) return null;
  let low = min, high = max;
  for (let i=0;i<32;i++) {
    const mid = (low+high)/2;
    if (dephiPlato(mid) < plato) low = mid;
    else high = mid;
  }
  return Number(Math.min(max, min + Math.round(((low+high)/2-min)/step)*step).toFixed(8));
}

class DephiBreweryCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({mode: "open"});
    this.groups = [];
    this.metric = "temp";
    this.hours = 96;
    this.historyRequest = 0;
    this.shadowRoot.innerHTML = `
      <style>${DEPHI_STYLE}</style>
      <article class="shell">
        <header><h1 class="brand">DEPHI <span>Brewery</span></h1>
          <select aria-label="Brewtools-Gerät" hidden></select></header>
        <div class="content"><p class="sub">Brewtools-Geräte werden geladen …</p></div>
      </article>`;
    this.select = this.shadowRoot.querySelector("select");
    this.content = this.shadowRoot.querySelector(".content");
    this.select.addEventListener("change", () => this.choose(this.select.value));
    this.observer = new ResizeObserver(() => this.draw());
  }

  setConfig(config) {
    this.config = config;
    this.selected = config.system_id == null ? null : String(config.system_id);
    if (this._hass) this.discover();
  }

  set hass(hass) {
    const reconnect = !this._hass || this._hass.connection !== hass.connection;
    this._hass = hass;
    if (reconnect && this.config) this.discover();
    else if (this.group) { this.updateReadings(); this.batchWorkspace(); }
  }

  connectedCallback() {
    this.observer.observe(this);
    this.timer = setInterval(() => {
      if (!document.hidden && this.group) this.loadHistory(false);
    }, 90000);
  }

  disconnectedCallback() {
    clearInterval(this.timer);
    this.observer.disconnect();
    this.cloudObserver?.disconnect();
    this.historyRequest += 1;
  }

  getCardSize() { return 12; }

  async discover() {
    const request = this.discoveryRequest = (this.discoveryRequest ?? 0) + 1;
    try {
      const entries = await this._hass.callWS({type:"config/entity_registry/list"});
      if (request !== this.discoveryRequest) return;
      const groups = new Map();
      for (const entry of entries) {
        if (entry.platform !== "brewtools_cloud" || entry.disabled_by) continue;
        const match = /^(\d+)_(.+)$/.exec(entry.unique_id ?? "");
        if (!match) continue;
        const [, id, key] = match;
        if (!groups.has(id)) groups.set(id, {id, entities: {}, deviceId:entry.device_id, entryId:entry.config_entry_id});
        groups.get(id).entities[key] = entry.entity_id;
      }
      const devices = this._hass.devices ?? {};
      this.groups = [...groups.values()].filter(({entities}) =>
        entities.live_temperature_selected_sensor_value || entities.live_temperature_tank);
      for (const group of this.groups) {
        const device = devices[group.deviceId];
        const fallback = this._hass.states[group.entities.online]?.attributes?.friendly_name;
        group.name = device?.name_by_user || device?.name || fallback || `Brewtools ${group.id}`;
        group.model = [device?.model, device?.sw_version].filter(Boolean).join(" · ");
      }
      this.select.replaceChildren(...this.groups.map((group) => new Option(group.name, group.id)));
      this.select.hidden = this.groups.length < 2;
      if (!this.groups.length) {
        this.empty("Keine Brewtools-Geräte gefunden.");
        return;
      }
      const defaultId = this.groups.some(({id}) => id === this.selected)
        ? this.selected : this.groups[0].id;
      this.choose(defaultId);
    } catch {
      if (request === this.discoveryRequest) this.empty("Geräteliste konnte nicht geladen werden.");
    }
  }

  empty(message) {
    this.group = null;
    this.historyRequest += 1;
    this.content.innerHTML = `<p class="sub">${dephiEscape(message)}</p><button>Erneut laden</button>`;
    this.content.querySelector("button").onclick = () => this.discover();
  }

  get entities() { return this.group.entities; }
  entity(key) { return this._hass.states[this.entities[key]]; }
  label(key) {
    const state = this.entity(key)?.state;
    return state && state !== "unknown" && state !== "unavailable" ? state : "—";
  }
  get fermentation() { return Boolean(this.entities.live_temperature_selected_sensor_value); }
  get target() { return this.entities.live_temperature_target ? "temperature_target" : "temperature_setpoint"; }

  choose(id) {
    this.group = this.groups.find((group) => group.id === id);
    if (!this.group) return;
    this.selected = id;
    this.cloudObserver?.disconnect();
    this.select.value = id;
    this.metric = "temp";
    this.series = [];
    this.content.innerHTML = `
      <div class="intro"><div><h2>${dephiEscape(this.group.name)}</h2><p class="sub device"></p></div>
        <span class="status"></span></div>
      <main class="layout"><section class="metrics" aria-label="Aktuelle Messwerte"></section>
        <section class="graph" aria-label="Messverlauf">
          <div class="chart-head"><h3>${this.fermentation ? "Gärverlauf" : "Brauprozess"}</h3>
            <div class="toolbar ranges" aria-label="Zeitraum"></div></div>
          <div class="toolbar channels" aria-label="Messgröße" style="margin-top:8px"></div>
          <div class="plot"><canvas role="img"></canvas><div class="chart-msg" hidden></div></div>
          <p class="legend"></p><p class="feedback" aria-live="off"></p>
        </section></main>
      <div class="bottom"><section class="detail batch"></section><section class="detail alarms"></section></div>
      <section class="detail batch-workspace"></section>
      <section class="control" hidden><h3>Sollwerte und Bedienung</h3><div class="controls"></div></section>`;
    this.canvas = this.content.querySelector("canvas");
    this.canvas.onpointermove = (event) => this.inspect(event);
    this.canvas.onpointerleave = () => {this.hoverTime = null; this.inspect(null);};
    this.snapshot = "";
    this.updateReadings();
    this.batchWorkspace();
    this.updateButtons();
    this.loadHistory(true);
  }

  metricCard(title, key, fallbackUnit, secondary = "") {
    const state = this.entity(key);
    const value = fallbackUnit === "°P" ? dephiPlato(state?.state) : dephiNumber(state?.state);
    const digits = fallbackUnit === "°P" ? 2 : fallbackUnit === "bar" ? 2 : 1;
    const label = value === null ? "—" : value.toLocaleString("de-DE", {maximumFractionDigits:digits});
    const unit = fallbackUnit === "°P" ? fallbackUnit : state?.attributes.unit_of_measurement ?? fallbackUnit;
    return `<div class="metric"><div class="reading"><h3>${dephiEscape(title)}</h3><div class="value">${label}${value === null ? "" : `<span class="unit">${dephiEscape(unit)}</span>`}</div>${secondary ? `<p class="caption">${dephiEscape(secondary)}</p>` : ""}</div></div>`;
  }

  timeLabel(key) {
    const seconds = dephiNumber(this.entity(key)?.state);
    if (seconds === null) return "—";
    const mins = Math.floor(seconds / 60);
    return `${Math.floor(mins / 60)}:${String(mins % 60).padStart(2,"0")}:${String(Math.floor(seconds % 60)).padStart(2,"0")}`;
  }

  details(items) {
    return `<dl>${items.map(([name,value]) => `<div><dt>${dephiEscape(name)}</dt><dd>${dephiEscape(value)}</dd></div>`).join("")}</dl>`;
  }

  updateReadings() {
    const keys = Object.keys(this.entities);
    const snapshot = keys.map((key) => this.entity(key)?.last_updated ?? "").join("|");
    if (this.snapshot === snapshot) return;
    this.snapshot = snapshot;
    const status = this.content.querySelector(".status");
    const online = this.label("online");
    status.className = `status ${online === "off" ? "bad" : online === "on" ? "" : "unknown"}`;
    status.textContent = online === "on" ? "● Online" : online === "off" ? "● Offline" : "Status unbekannt";
    this.content.querySelector(".device").textContent = this.group.model ||
      (this.fermentation ? "FCS Fermentation" : "Brewtools Brauanlage");
    const goal = this.entity(`live_${this.target}`);
    const caption = this.label(`live_${this.target}`) === "—" ? "Sollwert nicht verfügbar" :
      `Soll ${Number(goal.state).toLocaleString("de-DE")} ${goal.attributes.unit_of_measurement ?? "°C"}`;
    let cards;
    let details;
    if (this.fermentation) {
      cards = [
        this.metricCard("Regeltemperatur", "live_temperature_selected_sensor_value", "°C", caption),
        this.metricCard("Tankdruck", "live_pressure", "bar",
          `Soll ${this.label("live_pressure_setpoint").replace(".", ",")} bar`),
        this.metricCard("Dichte", "live_density_value", "°P"),
        this.metricCard("Tankvolumen", "live_calculated_tank_volume", "L"),
        this.metricCard("Rührwerk", "live_agitator_rpm", "rpm"),
      ];
      details = [["Aktiver Sud", this.label("batch_name")],
        ["Gärphase", this.label("system_qp_current_step")],
        ["Vergangene Gärzeit", this.label("system_qp_elapsed_hours") === "—" ? "—" : `${this.label("system_qp_elapsed_hours")} h`],
        ["Prozess", this.label("live_process_paused") === "on" ? "Pausiert / inaktiv"
          : this.label("live_process_paused") === "off" ? "Aktiv" : "—"]];
    } else {
      const timer = this.entities.live_timer1_time ? "live_timer1_time" : "live_timer_time_seconds";
      cards = [
        this.metricCard("Kesseltemperatur", "live_temperature_tank", "°C", caption),
        this.metricCard("Maische", "live_temperature_mash", "°C"),
        this.metricCard("Rücklauf", "live_temperature_return", "°C"),
        this.metricCard("Heizleistung", this.entities.live_heater_percent ? "live_heater_percent" : "live_heater_percentage", "%"),
        this.metricCard("Pumpendrehzahl", this.entities.live_pump1_percent ? "live_pump1_percent" : "live_pump_percentage", "%"),
      ];
      details = [["Aktiver Sud", this.label("batch_name")], ["Rezept", this.label("system_recipe_recipe_name")],
        ["Rezeptphase", this.label("live_current_recipe_stage_main_stage")], ["Timer 1", this.timeLabel(timer)]];
      if (this.entities.live_timer2_time) details.push(["Timer 2", this.timeLabel("live_timer2_time")]);
    }
    this.updateMetrics(cards);
    this.content.querySelector(".batch").innerHTML = "<h3>Sud & Prozess</h3>" + this.details(details);
    const alarms = ["alarms", "warnings"].flatMap((key) => this.entity(key)?.attributes?.alerts ?? []);
    const clear = this.label("alarms") === "off" && this.label("warnings") === "off";
    this.content.querySelector(".alarms").innerHTML = "<h3>Alarme & Warnungen</h3>" +
      (alarms.length ? `<ul>${alarms.map((alert) => `<li><strong>${dephiEscape(alert.title ?? alert.code)}</strong>${alert.message ? ` · ${dephiEscape(alert.message)}` : ""}</li>`).join("")}</ul>`
        : `<p class="sub">${clear ? "Keine aktiven Meldungen" : "Meldungsstatus nicht verfügbar"}</p>`);
    this.updateControls();
  }

  updateMetrics(cards) {
    const metrics = this.content.querySelector(".metrics");
    if (!metrics.children.length) {
      metrics.innerHTML = cards.join("");
      if (this.fermentation && this.config.allow_controls) {
        this.addNumber(metrics.children[0], this.target, "Solltemperatur (°C)");
        this.addNumber(metrics.children[1], "pressure_setpoint", "Solldruck (bar)");
        this.addGas(metrics.children[1]);
        this.addNumber(metrics.children[2], "density_manual_entry", "Manuelle Dichte (°P)");
      }
    } else {
      const updated = document.createElement("template");
      updated.innerHTML = cards.join("");
      for (const [index, item] of [...updated.content.children].entries()) {
        metrics.children[index].querySelector(".reading").replaceWith(item.querySelector(".reading"));
      }
    }
    for (const control of metrics.querySelectorAll("[data-setting]")) this.syncControl(control);
  }

  addNumber(tile, setting, label) {
    if (!this.entities[`control_${setting}`]) return;
    const form = document.createElement("form");
    form.className = "inline-control";
    form.dataset.setting = setting;
    form.innerHTML = `<label>${label}<input type="number" inputmode="decimal" required></label>
      <button class="primary" type="submit">${setting === "density_manual_entry" ? "Speichern" : "Setzen"}</button>
      <p class="inline-status" role="status"></p>`;
    const input = form.querySelector("input");
    input.addEventListener("input", () => {input.dataset.edited = "yes";});
    form.addEventListener("submit", (event) => {
      event.preventDefault();
      if (form.reportValidity() && Number.isFinite(input.valueAsNumber)) {
        let value = input.valueAsNumber;
        if (setting === "density_manual_entry") {
          const limits = this.entity("control_density_manual_entry")?.attributes ?? {};
          value = dephiGravity(value, limits.min, limits.max, limits.step);
          if (value === null) {
            form.querySelector(".inline-status").textContent = "Wert außerhalb des verfügbaren Eingabebereichs.";
            return;
          }
        }
        this.setControl(form, "number", "set_value", {value});
      }
    });
    tile.append(form);
  }

  addGas(tile) {
    if (!this.entities.control_allow_gas_in) return;
    const row = document.createElement("div");
    row.className = "gas-control";
    row.dataset.setting = "allow_gas_in";
    row.innerHTML = '<span>CO₂-Zufuhr</span><button type="button" aria-label="CO₂-Zufuhr freigeben"></button><p class="inline-status" role="status"></p>';
    const button = row.querySelector("button");
    button.onclick = () => {
      const enable = this.entity("control_allow_gas_in")?.state === "off";
      if (enable && !window.confirm("CO₂-Zufuhr am FCS freigeben?")) return;
      this.setControl(row, "switch", enable ? "turn_on" : "turn_off", {});
    };
    tile.append(row);
  }

  syncControl(control) {
    const state = this.entity(`control_${control.dataset.setting}`);
    const button = control.querySelector("button");
    const input = control.querySelector("input");
    const offline = this.label("online") !== "on" || !state || state.state === "unavailable";
    if (input) {
      const plato = control.dataset.setting === "density_manual_entry";
      for (const key of ["min", "max", "step"]) {
        const value = state?.attributes?.[key];
        if (value === undefined) continue;
        if (!plato) input[key] = value;
        else if (key === "step") input.step = "any";
        else {
          const boundary = dephiPlato(value);
          if (boundary !== null) input[key] = (key === "min" ? Math.ceil(boundary * 100) : Math.floor(boundary * 100)) / 100;
        }
      }
      if (!input.dataset.edited && this.shadowRoot.activeElement !== input) {
        const reading = plato ? dephiPlato(state?.state) : dephiNumber(state?.state);
        const value = plato && reading !== null ? Number(reading.toFixed(2)) : reading;
        input.value = value === null || value < Number(input.min) || value > Number(input.max) ? "" : value;
      }
      input.disabled = offline || control.dataset.pending === "yes";
    } else {
      const active = state?.state === "on";
      button.textContent = active ? "Ein" : state?.state === "off" ? "Aus" : "—";
      button.setAttribute("aria-pressed", String(active));
    }
    button.disabled = offline || control.dataset.pending === "yes" ||
      (!input && state?.state !== "on" && state?.state !== "off");
  }

  async setControl(control, domain, service, values) {
    const button = control.querySelector("button");
    if (button.disabled) return;
    const entity_id = this.entities[`control_${control.dataset.setting}`];
    const message = control.querySelector(".inline-status");
    control.dataset.pending = "yes";
    this.syncControl(control);
    message.textContent = "Warte auf Gerätebestätigung …";
    try {
      await this._hass.callService(domain, service, {entity_id, ...values});
      const input = control.querySelector("input");
      if (input) delete input.dataset.edited;
      message.textContent = "Befehl bestätigt. Der Iststand kommt vom Gerät.";
    } catch (error) {
      message.textContent = error?.message || "Der Befehl konnte nicht bestätigt werden.";
    } finally {
      delete control.dataset.pending;
      if (control.isConnected) this.syncControl(control);
    }
  }

  updateControls() {
    const panel = this.content.querySelector(".control");
    const controls = [[this.target,"Solltemperatur"], ["pressure_setpoint","Solldruck"],
      ["density_manual_entry","Manuelle Dichte"], ["allow_gas_in","CO₂-Freigabe"],
      ["heater_control_mode","Heizmodus"], ["timer1_time","Timer 1"],
      ["timer2_time","Timer 2"], ["timer_time_seconds","Timer"]];
    const available = this.config.allow_controls && !this.fermentation ? controls.filter(([key]) => this.entities[`control_${key}`]) : [];
    panel.hidden = !available.length;
    const container = panel.querySelector(".controls");
    const signature = available.map(([key]) => key).join("|");
    if (container.dataset.signature === signature) return;
    container.dataset.signature = signature;
    container.replaceChildren(...available.map(([key, title]) => {
      const button = document.createElement("button");
      button.textContent = title;
      button.onclick = () => this.dispatchEvent(new CustomEvent("hass-more-info", {
        detail:{entityId:this.entities[`control_${key}`]}, bubbles:true, composed:true,
      }));
      return button;
    }));
  }
  batchWorkspace() {
    const section = this.content.querySelector(".batch-workspace");
    if (!section) return;
    if (this.batchEntry !== this.group.entryId) {
      this.batchEntry = this.group.entryId;
      this.batchTab = "active";
    }
    const ready = Boolean(this._hass.services?.brewtools_cloud?.list_batches && this.group.entryId);
    const run = dephiNumber(this.entity("batch_name")?.attributes?.id);
    const signature = [this.selected, ready, this.batchTab, this.batchTab === "active" ? run : "", Boolean(this._hass.services?.brewtools_cloud?.get_batch_history), Boolean(this._hass.services?.brewtools_cloud?.analyze_fermentation)].join("|");
    if (section.dataset.signature === signature) return;
    section.dataset.signature = signature;
    this.cloudObserver?.disconnect();
    section.innerHTML = `<div class="chart-head"><h3>Sudverwaltung</h3>
      <div class="toolbar" aria-label="Sudverwaltung">
        <button data-tab="active" aria-pressed="${this.batchTab === "active"}">Aktive Sudnotizen</button>
        <button data-tab="archive" aria-pressed="${this.batchTab === "archive"}">Sudarchiv</button>
      </div></div><div class="batch-pane"></div>`;
    for (const button of section.querySelectorAll("[data-tab]")) {
      button.onclick = () => {
        this.batchTab = button.dataset.tab;
        this.batchWorkspace();
        section.querySelector('[aria-pressed="true"]')?.focus();
      };
    }
    const pane = section.querySelector(".batch-pane");
    if (!ready) {
      this.batchText(pane, "Sudnotizen und Archiv sind ab Brewtools Cloud 0.3.0 verfügbar.");
      return;
    }
    if (this.batchTab === "archive") {
      this.loadArchive(pane, 1);
    } else if (run === null) {
      this.batchText(pane, "Auf diesem Gerät ist kein aktiver Sud gemeldet.");
    } else {
      const target = {system_id:Number(this.selected)};
      this.notePanel(pane, target, run);
      this.historyPanel(pane, target);
      if (this.fermentation) this.fermentationPanel(pane, target);
    }
  }

  batchText(node, value) {
    const text = document.createElement("p");
    text.className = "sub";
    text.textContent = value;
    node.replaceChildren(text);
  }

  async batchAction(service, data = {}) {
    const result = await this._hass.callWS({
      type:"call_service", domain:"brewtools_cloud", service,
      service_data:{config_entry_id:this.group.entryId, ...data},
      return_response:true,
    });
    if (!result?.response || typeof result.response !== "object") throw Error("Keine Sud-Daten empfangen.");
    return result.response;
  }

  async loadArchive(pane, page) {
    this.cloudObserver?.disconnect();
    this.batchText(pane, "Sudarchiv wird geladen …");
    try {
      const result = await this.batchAction("list_batches", {page});
      if (!pane.isConnected) return;
      pane.innerHTML = `<div class="archive-list"></div><div class="archive-nav">
        <button data-prev ${page <= 1 ? "disabled" : ""}>Zurück</button>
        <span>Seite ${page}${Number.isInteger(result.total) ? ` · ${result.total} Sude` : ""}</span>
        <button data-next ${result.has_next ? "" : "disabled"}>Weiter</button></div>`;
      pane.querySelector("[data-prev]").onclick = () => this.loadArchive(pane, page-1);
      pane.querySelector("[data-next]").onclick = () => this.loadArchive(pane, page+1);
      const list = pane.querySelector(".archive-list");
      if (!result.batches.length) this.batchText(list, "Auf dieser Seite sind keine Sude gespeichert.");
      for (const batch of result.batches) {
        if (!Number.isInteger(batch.id)) continue;
        const button = document.createElement("button");
        button.className = "archive-row";
        button.innerHTML = `<strong>${dephiEscape(batch.name || `Sud ${batch.id}`)}</strong><span>${dephiEscape([batch.brew_date,batch.style].filter(Boolean).join(" · "))}</span>`;
        button.onclick = () => this.loadBatchDetail(pane, batch.id, page);
        list.append(button);
      }
    } catch (error) {
      if (pane.isConnected) this.batchText(pane, error?.message || "Sudarchiv konnte nicht geladen werden.");
    }
  }

  async loadBatchDetail(pane, batchId, page) {
    this.batchText(pane, "Sud wird geladen …");
    try {
      const {batch} = await this.batchAction("get_batch", {batch_id:batchId});
      if (!pane.isConnected) return;
      const reading = (value, unit) => value == null ? "—" : `${value} ${unit}`;
      const recipe = typeof batch.recipe === "string" ? batch.recipe : batch.recipe?.name ?? batch.recipe?.recipe_name;
      const details = [
        ["Bierstil",batch.style ?? "—"], ["Rezept",recipe ?? "—"], ["Braudatum",batch.brew_date ?? "—"],
        ["Volumen",reading(batch.volume,"L")], ["Alkohol",reading(batch.abv,"%")],
        ["Stammwürze",reading(dephiPlato(batch.original_gravity)?.toFixed(2),"°P")], ["Enddichte",reading(dephiPlato(batch.final_gravity)?.toFixed(2),"°P")],
      ];
      pane.innerHTML = `<button data-back>Zurück zum Archiv</button><h4>${dephiEscape(batch.name ?? `Sud ${batchId}`)}</h4>
        ${this.details(details)}
        <div class="batch-notes"></div>`;
      pane.querySelector("[data-back]").onclick = () => this.loadArchive(pane, page);
      const target = {batch_id:batchId};
      this.notePanel(pane.querySelector(".batch-notes"), target);
      this.historyPanel(pane, target);
    } catch (error) {
      if (!pane.isConnected) return;
      this.batchText(pane, error?.message || "Sud konnte nicht geladen werden.");
      const back = document.createElement("button");
      back.textContent = "Zurück zum Archiv";
      back.onclick = () => this.loadArchive(pane, page);
      pane.append(back);
    }
  }

  notePanel(pane, target, runId) {
    pane.innerHTML = `<div class="chart-head"><h4>Notizen</h4><button type="button" data-refresh>Aktualisieren</button></div>
      <div class="note-list"></div>`;
    const list = pane.querySelector(".note-list");
    const refresh = pane.querySelector("[data-refresh]");
    const reload = async () => {
      refresh.disabled = true;
      this.batchText(list, "Notizen werden geladen …");
      try {
        const {notes} = await this.batchAction("get_batch_notes", target);
        if (!list.isConnected) return;
        if (!notes.length) this.batchText(list, "Dieser Sud hat noch keine Notizen.");
        else list.innerHTML = notes.map((note) => {
          const date = new Date(note.created_at);
          const time = Number.isFinite(date.getTime()) ? date.toLocaleString("de-DE") : "";
          return `<article><div>${dephiEscape([note.author,time].filter(Boolean).join(" · "))}</div><p>${dephiEscape(note.text)}</p></article>`;
        }).join("");
      } catch (error) {
        if (list.isConnected) this.batchText(list, error?.message || "Notizen konnten nicht geladen werden.");
      } finally {
        refresh.disabled = false;
      }
    };
    refresh.onclick = reload;
    reload();
    if (!this.config.allow_controls || !this._hass.services?.brewtools_cloud?.add_batch_note) return;
    const form = document.createElement("form");
    form.className = "note-form";
    form.innerHTML = `<label>Neue Sudnotiz<textarea maxlength="2000" rows="3" required></textarea></label>
      <button type="submit" class="primary">Notiz speichern</button><p class="inline-status" role="status"></p>`;
    pane.append(form);
    form.onsubmit = async (event) => {
      event.preventDefault();
      const input = form.querySelector("textarea");
      const button = form.querySelector("button");
      const status = form.querySelector("[role=status]");
      const text = input.value.trim();
      if (!text || button.disabled) return;
      button.disabled = true;
      input.disabled = true;
      status.textContent = "Notiz wird gespeichert …";
      try {
        await this.batchAction("add_batch_note", {...target, ...(runId == null ? {} : {run_id:runId}), text});
        input.value = "";
        status.textContent = "Notiz gespeichert.";
        if (form.isConnected) await reload();
      } catch (error) {
        status.textContent = error?.message || "Speicherung konnte nicht bestätigt werden. Lade die Notizen neu.";
      } finally {
        button.disabled = false;
        input.disabled = false;
      }
    };
  }



  fermentationPanel(pane, target) {
    if (!this._hass.services?.brewtools_cloud?.analyze_fermentation) return;
    const panel = document.createElement("details");
    panel.className = "cloud-history";
    panel.innerHTML = `<summary>Gäranalyse</summary><form class="note-form analysis-form">
      <label>Stammwürze in °P (optional)<input type="number" min="0" step="any" inputmode="decimal"></label>
      <label>KI-Agent (optional)<select><option value="">Nur Messwertauswertung</option></select></label>
      <button type="submit" class="primary">Gärung auswerten</button></form>
      <p class="caption">Bei Auswahl eines KI-Agenten erhält dieser die berechneten Messwerte für die Zusammenfassung.</p>
      <div class="analysis-result" aria-live="polite"></div>`;
    pane.append(panel);
    const form = panel.querySelector("form"), input = panel.querySelector("input");
    const agent = panel.querySelector("select"), button = panel.querySelector("button");
    const result = panel.querySelector(".analysis-result");
    input.max = Math.floor(dephiPlato(1.2)*100)/100;
    for (const [id,state] of Object.entries(this._hass.states)) {
      if (id.startsWith("conversation.") && id !== "conversation.home_assistant" &&
          state.state !== "unavailable" && !(state.attributes?.supported_features & 1)) {
        agent.add(new Option(state.attributes?.friendly_name ?? id, id));
      }
    }
    form.onsubmit = async (event) => {
      event.preventDefault();
      if (button.disabled) return;
      const data = {...target};
      if (input.value) {
        data.original_gravity = dephiGravity(input.valueAsNumber, 1, 1.2, .0001);
        if (data.original_gravity === null) {
          this.batchText(result,"Stammwürze liegt außerhalb des Auswertungsbereichs.");
          return;
        }
      }
      if (agent.value) data.agent_id = agent.value;
      button.disabled = true;
      this.batchText(result,"Messwerte werden ausgewertet …");
      try {
        const {analysis:a,summary} = await this.batchAction("analyze_fermentation",data);
        if (!result.isConnected) return;
        const reading = (value,unit) => typeof value === "number"
          ? `${value.toLocaleString("de-DE",{maximumFractionDigits:2})} ${unit}` : "—";
        result.innerHTML = this.details([
          ["Dichte",reading(a.gravity_plato,"°P")], ["Gärdauer",reading(a.duration_hours,"h")],
          ["Dichteänderung 24 h",reading(a.change_24h_plato,"°P")],
          ["Dichteänderung 48 h",reading(a.change_48h_plato,"°P")],
          ["Dichte über 24 h",a.stable_24h == null ? "Zu wenige aktuelle Messpunkte"
            : a.stable_24h ? "Stabil (Spannweite höchstens 0,001 SG)" : "Veränderlich"],
          ["Temperaturabweichung",reading(a.temperature_delta_c,"°C")],
          ["Druckabweichung",reading(a.pressure_delta_bar,"bar")],
          ["Scheinbarer Vergärungsgrad",reading(a.attenuation_percent,"%")],
          ["Geschätzter Alkoholgehalt",reading(a.estimated_abv_percent,"% vol")],
        ]);
        if (summary) {
          const note = document.createElement("p");
          note.className = "sub analysis-summary";
          note.textContent = summary;
          result.append(note);
        }
      } catch (error) {
        if (result.isConnected) this.batchText(result,error?.message || "Gäranalyse konnte nicht geladen werden.");
      } finally {
        button.disabled = false;
      }
    };
  }

  historyPanel(pane, target) {
    if (!this._hass.services?.brewtools_cloud?.get_batch_history) return;
    const history = document.createElement("details");
    history.className = "cloud-history";
    history.innerHTML = '<summary>Brewtools-Messverlauf</summary><div class="history-body"></div>';
    pane.append(history);
    const body = history.querySelector(".history-body");
    history.addEventListener("toggle", async () => {
      if (!history.open || history.dataset.requested) return;
      history.dataset.requested = "true";
      this.batchText(body, "Messverlauf wird geladen …");
      try {
        const {runs} = await this.batchAction("get_batch_history", target);
        if (!history.isConnected) return;
        this.showCloudRuns(body, runs);
      } catch (error) {
        if (!history.isConnected) return;
        this.batchText(body, error?.message || "Brewtools-Messverlauf konnte nicht geladen werden.");
        delete history.dataset.requested;
      }
    });
  }

  showCloudRuns(body, runs) {
    const groups = [
      {label:"Temperatur", unit:"°C", fields:{
        temperature_selected_sensor_value:"Regeltemperatur", temperature_setpoint:"Solltemperatur",
        temperature_tank:"Kessel", temperature_target:"Solltemperatur", temperature_mash:"Maische",
        temperature_return:"Rücklauf", temperature_hlt:"HLT", temperature_pump:"Pumpe",
      }},
      {label:"Druck", unit:"bar", fields:{pressure:"Tankdruck",pressure_setpoint:"Solldruck"}},
      {label:"Dichte", unit:"°P", fields:{density_value:"Dichte",density_manual_entry:"Manuelle Dichte"}},
      {label:"Volumen", unit:"L", fields:{calculated_tank_volume:"Tankvolumen"}},
      {label:"Leistung", unit:"%", fields:{pump_percentage:"Pumpe",heater_percentage:"Heizung"}},
    ];
    const available = runs.filter((run) => Object.values(run.series).some((points) => points.length));
    if (!available.length) {
      this.batchText(body, "Brewtools hat für diesen Sud noch keine Messwerte gespeichert.");
      return;
    }
    body.innerHTML = '<div class="cloud-history-tools"><label>Durchlauf <select></select></label>' +
      '<label>Messgröße <select></select></label></div><p class="caption cloud-interval"></p>' +
      '<canvas role="img"></canvas><p class="legend"></p>';
    const [runPicker, metricPicker] = body.querySelectorAll("select");
    const canvas = body.querySelector("canvas");
    const dates = new Intl.DateTimeFormat("de-DE", {dateStyle:"medium",timeStyle:"short"});
    const formatDate = (time) => Number.isFinite(time) ? dates.format(time) : "—";
    const types = {"fcs-fermentation":"Gärung","fcs-brewing":"Brauen",btos:"Brauen"};
    runPicker.replaceChildren(...available.map((run, i) => new Option(
      `${types[run.type] ?? "Durchlauf"} · ${formatDate(Date.parse(run.started_at))}`, String(i))));
    let metrics = [];

    const render = () => {
      const run = available[Number(runPicker.value)];
      const metric = metrics[Number(metricPicker.value)];
      if (!run || !metric || !canvas.isConnected) return;
      const palette = ["#77e1bd","#fac076","#a9bafa","#ff9cba","#85d4ff","#f9db97","#afda91"];
      const lines = Object.entries(metric.fields).filter(([key]) => run.series[key]?.length)
        .map(([key, label], i) => {
          const points = run.series[key].map(([time,value]) => [
            Date.parse(time), metric.unit === "°P" ? dephiPlato(value) : dephiNumber(value),
          ]).filter(([time,value]) => Number.isFinite(time) && value !== null).sort((a,b) => a[0]-b[0]);
          return {label,color:palette[i],points,dashed:key.endsWith("setpoint") || key === "temperature_target"};
        }).filter(({points}) => points.length);
      const points = lines.flatMap((line) => line.points);
      canvas.setAttribute("aria-label", `Brewtools-Verlauf ${metric.label} in ${metric.unit}`);
      body.querySelector(".cloud-interval").textContent = points.length
        ? `${formatDate(Date.parse(run.started_at))} · ${run.interval_seconds ? `Intervall ${run.interval_seconds} s` : "Brewtools Cloud"} · ${metric.unit}`
        : "Keine gültigen Messwerte für diese Messgröße.";
      body.querySelector(".legend").innerHTML = lines.map((line) =>
        `<span><i class="line ${line.dashed ? "dashed" : ""}" style="--line:${line.color}"></i>${dephiEscape(line.label)}</span>`).join("");
      const {width:w, height:h} = canvas.getBoundingClientRect();
      if (w < 100 || h < 70) return;
      const scale = window.devicePixelRatio || 1;
      canvas.width = Math.round(w * scale);
      canvas.height = Math.round(h * scale);
      const ctx = canvas.getContext("2d");
      ctx.setTransform(scale,0,0,scale,0,0);
      if (!points.length) return;
      let start = Math.min(...points.map(([time]) => time));
      let end = Math.max(...points.map(([time]) => time));
      if (start === end) { start -= 30000; end += 30000; }
      const values = points.map(([,value]) => value);
      const min = Math.min(...values), max = Math.max(...values);
      const mid = (min+max)/2, span = Math.max(metric.unit === "bar" ? .02 : .25, (max-min)*.58);
      const left = 49, right = w-10, top = 13, bottom = h-29;
      const x = (time) => left + (time-start)/(end-start)*(right-left);
      const y = (value) => bottom - (value-mid+span)/(span*2)*(bottom-top);
      ctx.font = "12px system-ui";
      ctx.textAlign = "right";
      ctx.textBaseline = "middle";
      ctx.fillStyle = "#a9bccb";
      for (let i=0;i<5;i++) {
        const value = mid-span + i*(span/2), py = y(value);
        ctx.strokeStyle = "#344653";
        ctx.beginPath(); ctx.moveTo(left,py); ctx.lineTo(right,py); ctx.stroke();
        ctx.fillText(value.toLocaleString("de-DE",{maximumFractionDigits:2}),left-6,py);
      }
      ctx.textAlign = "center";
      const days = end-start > 86400000;
      const axisDate = new Intl.DateTimeFormat("de-DE", days ? {day:"2-digit",month:"2-digit"} : {hour:"2-digit",minute:"2-digit"});
      for (let i=0;i<3;i++) {
        const time = start+(end-start)*(i+.5)/3;
        ctx.fillText(axisDate.format(time),x(time),bottom+16);
      }
      for (const {color,points:series,dashed,label} of lines) {
        ctx.setLineDash(dashed ? [5,4] : []);
        ctx.strokeStyle = ctx.fillStyle = color;
        ctx.lineWidth = 2;
        ctx.beginPath();
        let previous = null;
        for (const [time,value] of series) {
          const gap = previous && run.interval_seconds && time-previous[0] > run.interval_seconds*3000;
          if (!previous || gap) ctx.moveTo(x(time),y(value));
          else ctx.lineTo(x(time),y(value));
          previous = [time,value];
        }
        ctx.stroke();
        if (series.length === 1 || label === "Manuelle Dichte") {
          for (const [time,value] of series) {
            ctx.beginPath(); ctx.arc(x(time),y(value),3,0,2*Math.PI); ctx.fill();
          }
        }
      }
    };

    const changeRun = () => {
      const run = available[Number(runPicker.value)];
      metrics = groups.filter((group) => Object.keys(group.fields).some((key) => run.series[key]?.length));
      metricPicker.replaceChildren(...metrics.map((metric, i) => new Option(metric.label, String(i))));
      render();
    };
    runPicker.onchange = changeRun;
    metricPicker.onchange = render;
    this.cloudObserver?.disconnect();
    this.cloudObserver = new ResizeObserver(render);
    this.cloudObserver.observe(canvas);
    changeRun();
  }



  channels() {
    const current = this.fermentation ? "live_temperature_selected_sensor_value" : "live_temperature_tank";
    const temperature = [
      {key:current, label:this.fermentation ? "Regeltemperatur" : "Kessel"},
      {key:`live_${this.target}`, label:"Solltemperatur", dashed:true},
    ];
    if (!this.fermentation) temperature.push({key:"live_temperature_mash", label:"Maische"});
    const channels = {
      temp: {label:"Temperatur", unit:"°C", minSpan:0.6, items:temperature},
    };
    if (this.fermentation) {
      channels.pressure = {label:"Druck", unit:"bar", minSpan:.15, items:[
        {key:"live_pressure", label:"Tankdruck"}, {key:"live_pressure_setpoint", label:"Solldruck", dashed:true},
      ]};
      channels.density = {label:"Dichte", unit:"°P", minSpan:1, items:[
        {key:"live_density_value",label:"Dichte"}, {key:"live_density_manual_entry",label:"Manuelle Dichte", dashed:true},
      ]};
    }
    return channels;
  }

  updateButtons() {
    const ranges = this.content.querySelector(".ranges");
    const channels = this.content.querySelector(".channels");
    function makeButton(title, active, onClick) {
      const button = document.createElement("button");
      button.textContent = title;
      button.setAttribute("aria-pressed", String(active));
      button.onclick = onClick;
      return button;
    }
    ranges.replaceChildren(...DEPHI_TIME.map(([hours, title]) =>
      makeButton(title, hours === this.hours, () => {
        if (hours === this.hours) return;
        this.hours = hours;
        this.updateButtons();
        this.content.querySelector(".ranges [aria-pressed=true]").focus();
        this.loadHistory(true);
      })));
    channels.replaceChildren(...Object.entries(this.channels()).map(([key, {label}]) =>
      makeButton(label, key === this.metric, () => {
        if (key === this.metric) return;
        this.metric = key;
        this.updateButtons();
        this.content.querySelector(".channels [aria-pressed=true]").focus();
        this.loadHistory(true);
      })));
  }

  async loadHistory(reset) {
    const chart = this.channels()[this.metric];
    const items = chart.items.filter(({key}) => this.entities[key])
      .map((item, index) => ({...item, id:this.entities[item.key], color:DEPHI_COLORS[index]}));
    const request = ++this.historyRequest;
    const end = Date.now();
    const start = end - this.hours * 3600000;
    const message = this.content.querySelector(".chart-msg");
    const legend = this.content.querySelector(".legend");
    this.canvas.setAttribute("aria-label", `${chart.label}, letzte ${this.hours} Stunden`);
    legend.innerHTML = items.map((item) => `<span><i class="line ${item.dashed ? "dashed" : ""}" style="--line:${item.color}"></i>${item.label}</span>`).join("");
    if (reset) {
      this.hoverTime = null;
      this.interval = {start, end};
      this.series = [];
      message.textContent = "Verlauf wird geladen …";
      message.hidden = false;
      this.draw();
    }
    try {
      const date = new Date(start).toISOString();
      const ids = encodeURIComponent(items.map(({id}) => id).join(","));
      const path = `history/period/${date}?filter_entity_id=${ids}&end_time=${encodeURIComponent(new Date(end).toISOString())}&minimal_response&no_attributes`;
      const rows = items.length ? await this._hass.callApi("GET", path) : [];
      if (request !== this.historyRequest) return;
      const byId = new Map(rows.filter((row) => row.length).map((row) => [row[0].entity_id,row]));
      this.series = items.map((item) => ({...item, points:(byId.get(item.id) ?? [])
        .map((record) => ({t:Date.parse(record.last_updated ?? record.last_changed), value:chart.unit === "°P" ? dephiPlato(record.state) : dephiNumber(record.state)}))
        .filter(({t}) => Number.isFinite(t)).sort((a,b) => a.t - b.t)}));
      this.interval = {start, end};
      const hasData = this.series.some(({points}) => points.some(({value}) => value !== null));
      message.textContent = "Für diesen Zeitraum sind noch keine Messwerte gespeichert.";
      message.hidden = hasData;
    } catch {
      if (request !== this.historyRequest) return;
      message.textContent = "Verlauf konnte nicht geladen werden.";
      message.hidden = false;
    }
    this.draw();
  }

  inspect(event) {
    if (!this.interval || !this.plotBounds) return;
    if (event) {
      const {left, right} = this.plotBounds;
      const fraction = Math.max(0, Math.min(1, (event.offsetX-left)/(right-left)));
      this.hoverTime = this.interval.start + fraction * (this.interval.end-this.interval.start);
    }
    this.draw();
  }

  draw() {
    if (!this.canvas?.isConnected || !this.interval) return;
    const canvas = this.canvas;
    const {width:w, height:h} = canvas.getBoundingClientRect();
    if (w < 100 || h < 70) return;
    const scale = window.devicePixelRatio || 1;
    const bw = Math.round(w*scale), bh = Math.round(h*scale);
    if (canvas.width !== bw || canvas.height !== bh) {
      canvas.width = bw;
      canvas.height = bh;
    }
    const ctx = canvas.getContext("2d");
    ctx.setTransform(scale,0,0,scale,0,0);
    ctx.clearRect(0,0,w,h);
    const chart = this.channels()[this.metric];
    const {start,end} = this.interval;
    const left = this.metric === "density" ? 57 : 47;
    const right = w - 12, top = 14, bottom = h - 29;
    this.plotBounds = {left,right};
    const values = this.series.flatMap(({points}) => points.map(({value}) => value)).filter((v) => v !== null);
    let low = Infinity, high = -Infinity;
    for (const value of values) {low = Math.min(low,value); high = Math.max(high,value);}
    if (!values.length) {low = 0; high = 1;}
    const mid = (low+high)/2, halfSpan = Math.max(chart.minSpan/2,(high-low)*.65);
    low = mid-halfSpan;
    high = mid+halfSpan;
    const x = (t) => left + (t-start)/(end-start)*(right-left);
    const y = (v) => bottom - (v-low)/(high-low)*(bottom-top);
    const ticks = w < 510 ? 3 : 5;
    const timeLabel = new Intl.DateTimeFormat("de-DE", this.hours <= 24
      ? {hour:"2-digit", minute:"2-digit"} : {day:"2-digit",month:"2-digit",...(this.hours <= 96 ? {hour:"2-digit",minute:"2-digit"} : {})});
    ctx.font = "12px system-ui";
    ctx.fillStyle = "#a9bccb";
    ctx.strokeStyle = "#344653";
    ctx.lineWidth = 1;
    ctx.textAlign = "right";
    ctx.textBaseline = "middle";
    for (let i=0;i<5;i++) {
      const value = low + i*(high-low)/4, py = y(value);
      ctx.beginPath(); ctx.moveTo(left,py);ctx.lineTo(right,py);ctx.stroke();
      ctx.fillText(value.toLocaleString("de-DE",{maximumFractionDigits:this.metric === "pressure" ? 2 : 1}),left-6,py);
    }
    ctx.textAlign = "center";
    for (let i=0;i<ticks;i++) {
      const t = start+(end-start)*(i+.5)/ticks;
      ctx.fillText(timeLabel.format(t),x(t),bottom+16);
    }
    ctx.save();
    ctx.beginPath();ctx.rect(left,top,right-left,bottom-top);ctx.clip();
    for (const series of this.series) {
      ctx.strokeStyle = series.color;
      ctx.lineWidth = series.dashed ? 1.5 : 2;
      ctx.setLineDash(series.dashed ? [6,4] : []);
      ctx.beginPath();
      let previous = null;
      for (const point of series.points) {
        if (point.value === null) {previous = null;continue;}
        if (!previous) ctx.moveTo(x(point.t),y(point.value));
        else {
          ctx.lineTo(x(point.t),y(previous.value));
          ctx.lineTo(x(point.t),y(point.value));
        }
        previous = point;
      }
      if (previous) ctx.lineTo(right, y(previous.value));
      ctx.stroke();
    }
    const feedback = this.content.querySelector(".feedback");
    if (this.hoverTime !== null && this.hoverTime !== undefined && values.length) {
      ctx.setLineDash([3,5]);
      ctx.strokeStyle = "#8da2b3";
      const px = x(this.hoverTime);
      ctx.beginPath();ctx.moveTo(px,top);ctx.lineTo(px,bottom);ctx.stroke();
      const selection = this.series.map(({label,points}) => {
        let index = points.length - 1;
        while (index >= 0 && points[index].t > this.hoverTime) index--;
        const point = points[index];
        return point && point.value !== null
          ? `${label} ${point.value.toLocaleString("de-DE", {maximumFractionDigits:2})} ${chart.unit}` : null;
      }).filter(Boolean);
      feedback.textContent = [new Date(this.hoverTime).toLocaleString("de-DE", {
        day:"2-digit", month:"2-digit", hour:"2-digit", minute:"2-digit",
      }), ...selection].join(" · ");
    } else {
      feedback.textContent = values.length ? `Einheit ${chart.unit} · Verlauf aus Home Assistant` : "";
    }
    ctx.restore();
  }
}

if (!customElements.get("dephi-brewery-card")) {
  customElements.define("dephi-brewery-card", DephiBreweryCard);
  window.customCards = window.customCards || [];
  window.customCards.push({type:"dephi-brewery-card", name:"DEPHI Brewery", description:"Brewtools-Messwerte und Verlauf"});
}

}
