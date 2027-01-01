/* The car card of NIO Mate. It looks like the widgets of the Mac app and says the same things in the
   same order: first what needs attention, then what is going on, and otherwise the range.
   Plain browser code without dependencies, loaded as a dashboard resource (see card.py). */

const TYPE = "nio-mate-card";
/** As in the widget: longer than the slowest usual reading. */
const STALE_MS = 3 * 3600_000;

const ZH = {
  doors: { door_front_left: "左前门", door_front_right: "右前门", door_rear_left: "左后门", door_rear_right: "右后门", trunk: "尾门", hood: "前舱盖" },
  windows: { window_front_left: "左前窗", window_front_right: "右前窗", window_rear_left: "左后窗", window_rear_right: "右后窗", sunroof: "天窗" },
  tyres: { front_left: "左前", front_right: "右前", rear_left: "左后", rear_right: "右后" },
  states: { driving: "行驶中", charging: "充电中", parked: "已驻车", swap: "换电中" },
  list: names => names.length > 3 ? `${names.slice(0, 3).join("、")}等 ${names.length} 处` : names.join("、"),
  join: "，", dot: " · ", comma: "，",
  notOpen: names => `${names}没关`, opened: names => `${names}开着`, somethingOpen: "有门窗没关", closed: "都关着",
  unlocked: "未锁车", lockedRow: "已上锁", unlockedRow: "没锁",
  tyre: (corner, value, low) => `${corner}胎压 ${value} ${low ? "偏低" : "偏高"}`, tyreShort: low => low ? "胎压偏低" : "胎压偏高",
  short: { failed: "上次读取失败", offline: "读不到车况", login: "登录已失效", paused: "已暂停记录" },
  failed: "上次读取失败", offline: "读不到车况", login: "蔚来登录已失效", paused: "已暂停记录", waiting: "等待读取", updating: "正在升级",
  full: at => `${at} 充满`, cltc: "CLTC", actual: "实估", readAt: at => `${at} 的读数`,
  battery: soc => `电量 ${soc}%`, range: text => `续航 ${text}`,
  overview: "概览", close: "关闭", open: "在 NIO Mate 里打开", read: (at, ago) => `车况时间 ${at}，${ago}`,
  groups: { state: "车辆状态", energy: "电量与续航", body: "车锁与门窗", tyres: "轮胎", temperature: "温度" },
  rows: { place: "位置", soc: "电量", range: "CLTC 续航", actual: "实估续航", achieved: "续航达成率", charging: "充电", lock: "车锁", doors: "车门", windows: "车窗", inside: "车内", outside: "车外", mileage: "总里程" },
  notCharging: "未充电", limit: soc => `上限 ${soc}%`,
  ago: minutes => minutes < 1 ? "刚刚" : minutes < 60 ? `${minutes} 分钟前` : minutes < 1440 ? `${Math.floor(minutes / 60)} 小时前` : `${Math.floor(minutes / 1440)} 天前`,
  since: minutes => minutes < 60 ? `${minutes} 分钟` : minutes < 2880 ? `${Math.floor(minutes / 60)} 小时 ${minutes % 60} 分` : `${Math.floor(minutes / 1440)} 天`,
  pick: "在编辑里选一辆车", missing: "找不到这辆车，请在编辑里重新选",
  form: { device_id: "车辆", name: "名称", range: "卡片上的续航", look: "颜色和背景", background: "背景颜色", background_image: "背景图片" },
  help: { name: "不填就用车名", background: "不选就跟随主题", background_image: "选了就盖住背景颜色" },
  about: "电量、续航和需要留意的事，样子和 Mac 小组件一样",
};
const EN = {
  doors: { door_front_left: "front left door", door_front_right: "front right door", door_rear_left: "rear left door", door_rear_right: "rear right door", trunk: "tailgate", hood: "hood" },
  windows: { window_front_left: "front left window", window_front_right: "front right window", window_rear_left: "rear left window", window_rear_right: "rear right window", sunroof: "sunroof" },
  tyres: { front_left: "Front left", front_right: "Front right", rear_left: "Rear left", rear_right: "Rear right" },
  states: { driving: "Driving", charging: "Charging", parked: "Parked", swap: "Swapping battery" },
  list: names => names.length > 3 ? `${names.slice(0, 3).join(", ")} and ${names.length - 3} more` : names.join(", "),
  join: "; ", dot: " · ", comma: ", ",
  notOpen: names => `${names} open`, opened: names => `${names} open`, somethingOpen: "Something is open", closed: "Closed",
  unlocked: "Unlocked", lockedRow: "Locked", unlockedRow: "Unlocked",
  tyre: (corner, value, low) => `${corner.toLowerCase()} tyre ${low ? "low" : "high"} at ${value}`, tyreShort: low => low ? "Tyre low" : "Tyre high",
  short: { failed: "Not updated", offline: "No readings", login: "Sign in again", paused: "Paused" },
  failed: "Last reading failed", offline: "No readings", login: "NIO sign-in expired", paused: "Recording paused", waiting: "Waiting for a reading", updating: "Updating software",
  full: at => `Full at ${at}`, cltc: "Rated", actual: "Actual", readAt: at => `Read at ${at}`,
  battery: soc => `Battery ${soc}%`, range: text => `Range ${text}`,
  overview: "Overview", close: "Close", open: "Open in NIO Mate", read: (at, ago) => `Read at ${at}, ${ago}`,
  groups: { state: "State", energy: "Battery and range", body: "Lock, doors and windows", tyres: "Tyres", temperature: "Temperature" },
  rows: { place: "Location", soc: "Battery", range: "Rated range", actual: "Actual range", achieved: "Range achieved", charging: "Charging", lock: "Lock", doors: "Doors", windows: "Windows", inside: "Inside", outside: "Outside", mileage: "Odometer" },
  notCharging: "Not charging", limit: soc => `limit ${soc}%`,
  ago: minutes => minutes < 1 ? "just now" : minutes < 60 ? `${minutes} min ago` : minutes < 1440 ? `${Math.floor(minutes / 60)} h ago` : `${Math.floor(minutes / 1440)} d ago`,
  since: minutes => minutes < 60 ? `${minutes} min` : minutes < 2880 ? `${Math.floor(minutes / 60)} h ${minutes % 60} min` : `${Math.floor(minutes / 1440)} days`,
  pick: "Choose a car in the editor", missing: "This car is gone. Choose another one in the editor",
  form: { device_id: "Car", name: "Name", range: "Range on the card", look: "Color and background", background: "Background color", background_image: "Background picture" },
  help: { name: "The name of the car if empty", background: "Follows the theme if empty", background_image: "Covers the background color" },
  about: "Battery, range and what needs attention, like the widget of the Mac app",
};
export const wordsFor = language => /^zh/i.test(language || "") ? ZH : EN;
const upper = text => text.charAt(0).toUpperCase() + text.slice(1);

/* ---------------------------------------------------------------- what the car says */

const MISSING = new Set(["unknown", "unavailable", "none", ""]);
const KW = { W: 0.001, kW: 1 };
const BAR = { bar: 1, kPa: 0.01, psi: 0.0689476, mbar: 0.001, hPa: 0.001, Pa: 0.00001 };

/** The readings of one car. `state` returns Home Assistant's state for the key of a reading, which is
    the same for both ways a car can arrive. */
export function carOf(state) {
  const text = key => { const found = state(key)?.state; return found == null || MISSING.has(found) ? null : found; };
  const number = key => { const value = Number(text(key) ?? NaN); return Number.isFinite(value) ? value : null; };
  const flag = key => ({ on: true, off: false })[state(key)?.state] ?? null;
  const time = key => { const at = Date.parse(text(key) ?? ""); return Number.isNaN(at) ? null : at; };
  const unit = key => state(key)?.attributes?.unit_of_measurement ?? "";
  const distance = key => { const value = number(key); return value == null ? null : `${Math.round(value)} ${unit(key) || "km"}`; };
  const open = names => {
    const known = Object.keys(names).filter(key => flag(key) !== null);
    return known.length ? known.filter(key => flag(key)) : null;
  };
  const power = number("charging_power");
  const unlocked = flag("locked");
  return {
    here: state("soc") != null && state("soc").state !== "unavailable",
    stopped: state("fetch_problem")?.attributes?.stopped ?? null,
    failed: flag("fetch_problem") === true,
    state: text("state"), since: time("state_since"), readAt: time("sampled_at"),
    soc: number("soc"), range: distance("range"), actual: distance("actual_range"), achieved: number("range_achieved"),
    charging: text("state") === "charging", power: power == null ? null : power * (KW[unit("charging_power")] ?? 1),
    fullAt: time("charge_full_at"), limit: number("charge_limit"),
    // Home Assistant reads "on" of a lock as unlocked.
    locked: unlocked === null ? null : !unlocked,
    doors: open(ZH.doors), windows: open(ZH.windows), updating: number("update_install") !== null,
    tyres: Object.keys(ZH.tyres).flatMap(corner => {
      const key = `tyre_${corner}`, value = number(key);
      if (value == null) return [];
      const bar = value * (BAR[unit(key)] ?? 1);
      return [{ corner, key, text: `${bar === value ? value.toFixed(1) : Math.round(value * 10) / 10} ${unit(key) || "bar"}`, low: bar < 2.2, high: bar > 3.4 }];
    }),
  };
}

const clockOf = (at, now, language) => {
  const time = { hour: "2-digit", minute: "2-digit", hour12: false }, date = new Date(at);
  const sameDay = date.toDateString() === new Date(now).toDateString();
  return new Intl.DateTimeFormat(language, sameDay ? time : { month: "numeric", day: "numeric", ...time }).format(date);
};

/** What the card shows about it. `line` is for a wide card and `short` for a narrow one. */
export function viewOf(car, { words: w, range = "cltc", now = Date.now(), language = "zh" }) {
  const shown = range === "actual" ? car.actual : car.range, other = range === "actual" ? car.range : car.actual;
  const view = {
    soc: car.soc == null ? null : Math.round(car.soc), range: shown ?? "— km", locked: car.locked,
    low: car.soc != null && car.soc <= 20 && !car.charging, tone: "", old: false, icon: "",
  };
  const say = (line, { short = line, ...more } = {}) => ({ ...view, line, short, ...more });
  if (!car.here) return say(w.offline, { short: w.short.offline, tone: "warn", old: true, low: false, locked: null });
  // These readings are old, so nothing is concluded from them.
  const why = car.stopped === "login" ? "login" : "paused";
  if (car.stopped) return say(w[why], { short: w.short[why], tone: why === "login" ? "warn" : "", old: true, low: false, locked: null });
  const parked = car.state === "parked" || car.state === "charging";
  const names = [...(car.doors ?? []).map(key => w.doors[key]), ...(car.windows ?? []).map(key => w.windows[key])];
  const tyre = car.tyres.find(({ low, high }) => low || high);
  const issues = [
    ...(parked && car.locked === false ? [[w.unlocked, w.unlocked]] : []),
    // On the road an open window is nothing special.
    ...(parked && names.length ? [[w.notOpen(w.list(names)), w.somethingOpen]] : []),
    ...(tyre ? [[w.tyre(w.tyres[tyre.corner], tyre.text, tyre.low), w.tyreShort(tyre.low)]] : []),
  ];
  if (issues.length) return say(upper(issues.map(([line]) => line).join(w.join)), { short: issues[0][1], tone: "warn" });
  if (car.failed) return say(w.failed, { short: w.short.failed, tone: "warn" });
  if (car.updating) return say(w.updating);
  if (car.state === "driving" || car.state === "swap") return say(w.states[car.state]);
  if (car.charging) {
    const full = car.fullAt && car.fullAt > now ? w.full(clockOf(car.fullAt, now, language)) : w.states.charging;
    return say([full, car.power ? `${car.power.toFixed(1)} kW` : ""].filter(Boolean).join(w.dot), { short: full, tone: "charge", icon: "bolt" });
  }
  if (car.readAt && now - car.readAt > STALE_MS) {
    const at = clockOf(car.readAt, now, language);
    return say(w.readAt(at), { short: at, icon: "clock" });
  }
  const rest = other && `${range === "actual" ? w.cltc : w.actual} ${other}`;
  return say([w.states[car.state], rest].filter(Boolean).join(w.dot) || w.waiting, { short: rest || w.states[car.state] || w.waiting });
}

/* ---------------------------------------------------------------- what it looks like */

const ICONS = {
  lock: "M12,17A2,2 0 0,0 14,15C14,13.89 13.1,13 12,13A2,2 0 0,0 10,15A2,2 0 0,0 12,17M18,8A2,2 0 0,1 20,10V20A2,2 0 0,1 18,22H6A2,2 0 0,1 4,20V10C4,8.89 4.9,8 6,8H7V6A5,5 0 0,1 12,1A5,5 0 0,1 17,6V8H18M12,3A3,3 0 0,0 9,6V8H15V6A3,3 0 0,0 12,3Z",
  unlock: "M18 1C15.24 1 13 3.24 13 6V8H4C2.9 8 2 8.89 2 10V20C2 21.11 2.9 22 4 22H16C17.11 22 18 21.11 18 20V10C18 8.9 17.11 8 16 8H15V6C15 4.34 16.34 3 18 3C19.66 3 21 4.34 21 6V8H23V6C23 3.24 20.76 1 18 1M10 13C11.1 13 12 13.89 12 15C12 16.11 11.11 17 10 17C8.9 17 8 16.11 8 15C8 13.9 8.9 13 10 13Z",
  bolt: "M11 15H6L13 1V9H18L11 23V15Z",
  clock: "M12,20A8,8 0 0,0 20,12A8,8 0 0,0 12,4A8,8 0 0,0 4,12A8,8 0 0,0 12,20M12,2A10,10 0 0,1 22,12A10,10 0 0,1 12,22C6.47,22 2,17.5 2,12A10,10 0 0,1 12,2M12.5,7V12.25L17,14.92L16.25,16.15L11,13V7H12.5Z",
  close: "M19,6.41L17.59,5L12,10.59L6.41,5L5,6.41L10.59,12L5,17.59L6.41,19L12,13.41L17.59,19L19,17.59L13.41,12L19,6.41Z",
  open: "M14,3V5H17.59L7.76,14.83L9.17,16.24L19,6.41V10H21V3M19,19H5V5H12V3H5C3.89,3 3,3.9 3,5V19A2,2 0 0,0 5,21H19A2,2 0 0,0 21,19V12H19V19Z",
};

const STYLE = `
:host { --ok: #007a77; --warn: #8f5200; --bad: #c02f2f; --ink: var(--primary-text-color, #141414); --dim: var(--secondary-text-color, #5e5e5e); display: block; height: 100%; }
:host([dark]) { --ok: #45cbb8; --warn: #f0b04a; --bad: #ff8080; }
/* Without a transition, so that the color can be read right after it was set. */
ha-card { container: car / inline-size; height: 100%; overflow: hidden; background-position: center; background-size: cover; transition: none; }
ha-card[ink] { --ink: #1b1b1b; --dim: #4c4c4c; --ok: #007a77; --warn: #8f5200; --bad: #c02f2f; }
ha-card[ink^=light] { --ink: #fff; --dim: rgb(255 255 255 / 82%); --ok: #6fe3d2; --warn: #ffc866; --bad: #ff9c9c; }
ha-card[ink="dark plain"] { --ink: #000; }
ha-card[ink$=plain] { --dim: var(--ink); --ok: var(--ink); --warn: var(--ink); --bad: var(--ink); }
svg { display: block; flex: none; width: 14px; height: 14px; fill: currentColor; }
button { border: 0; padding: 0; background: none; color: inherit; font: inherit; text-align: start; cursor: pointer; }
button:focus-visible, a:focus-visible { outline: 2px solid var(--ok); outline-offset: -2px; border-radius: 8px; }
.car { box-sizing: border-box; display: grid; grid-template: "name name lock" auto "picture picture picture" minmax(48px, 1fr) "soc range range" auto "bar bar bar" auto "line line line" auto / 1fr auto 14px; column-gap: 6px; width: 100%; height: 100%; min-height: 164px; padding: 12px 14px; color: var(--ink); font-variant-numeric: tabular-nums; }
.name { grid-area: name; overflow: hidden; font-size: 13px; font-weight: 600; line-height: 18px; text-overflow: ellipsis; white-space: nowrap; }
.lock { grid-area: lock; align-self: center; color: var(--dim); }
.picture { grid-area: picture; position: relative; margin: 3px 0; }
.picture img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: contain; object-position: 50% 100%; }
.picture img:not([src]) { display: none; }
.soc { grid-area: soc; align-self: baseline; font-size: 30px; font-weight: 600; line-height: 34px; letter-spacing: -.03em; white-space: nowrap; }
.soc small { margin-inline-start: 1px; color: var(--dim); font-size: .55em; font-weight: 500; letter-spacing: 0; }
.range { grid-area: range; align-self: baseline; font-size: 14px; font-weight: 500; line-height: 20px; white-space: nowrap; }
.bar { grid-area: bar; height: 5px; margin: 4px 0 7px; border-radius: 3px; background: color-mix(in srgb, var(--ink) 15%, transparent); overflow: hidden; }
.bar i { display: block; height: 100%; border-radius: 3px; background: var(--ok); transition: width .3s; }
.line { grid-area: line; display: flex; align-items: center; gap: 3px; min-width: 0; color: var(--dim); font-size: 12px; line-height: 16px; }
.line span { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.line svg { width: 12px; height: 12px; }
.full { display: none; }
.low .soc, .low .soc small { color: var(--bad); }
.low .bar i { background: var(--bad); }
.charge .line { color: var(--ok); }
.warn .line { color: var(--warn); font-weight: 600; }
.warn .unlocked { color: var(--warn); }
.old :is(.picture, .soc, .range, .bar) { opacity: .45; }
.old .picture { filter: grayscale(1); }
/* Three cars in a row on a phone. */
@container car (max-width: 139px) { .car { padding: 10px; } .picture img { object-position: 50% 50%; } .soc { font-size: 22px; line-height: 26px; } .range { font-size: 11px; } .line { font-size: 11px; } }
@container car (max-width: 105px) { .car { column-gap: 3px; padding: 10px 8px; } .soc { font-size: 20px; } .range { font-size: 10px; } }
@container car (min-width: 290px) {
  /* The line reaches into the column of the picture, so that its length does not change the picture. */
  .car { grid-template: "name picture picture" auto "soc picture picture" 1fr "range picture picture" auto "bar bar bar" auto "line line lock" auto / auto 1fr 14px; column-gap: 12px; padding: 14px 16px; }
  .name { max-width: 45cqw; }
  .picture { justify-self: end; width: 100%; max-width: 300px; margin: 0; }
  .soc { align-self: end; font-size: 40px; line-height: 44px; }
  .range { align-self: start; font-size: 16px; font-weight: 600; line-height: 20px; }
  .bar { margin: 9px 0 8px; }
  .line { font-size: 13px; line-height: 18px; }
  .line .full { display: -webkit-box; -webkit-box-orient: vertical; -webkit-line-clamp: 2; white-space: normal; } .short { display: none; }
  .lock { align-self: end; margin-bottom: 2px; }
}
.note { display: grid; place-items: center; height: 100%; min-height: 120px; padding: 16px; box-sizing: border-box; color: var(--dim); text-align: center; }
dialog { box-sizing: border-box; width: min(440px, 100vw - 24px); max-height: min(780px, 100dvh - 24px); padding: 0; border: 0; border-radius: 24px; background: var(--ha-dialog-surface-background, var(--card-background-color, #fff)); color: var(--ink); overflow: auto; overscroll-behavior: contain; }
dialog::backdrop { background: rgb(0 0 0 / 45%); }
header { position: sticky; top: 0; z-index: 1; display: flex; align-items: center; gap: 6px; padding: 12px 12px 8px; background: inherit; }
header > :is(button, a) { display: grid; place-items: center; width: 44px; height: 44px; color: inherit; }
header svg { width: 24px; height: 24px; }
header div { flex: 1; min-width: 0; }
header small { display: block; overflow: hidden; color: var(--dim); font-size: 12px; line-height: 16px; text-overflow: ellipsis; white-space: nowrap; }
h2 { margin: 0; font-size: 20px; font-weight: 500; line-height: 26px; }
.body { padding: 0 20px 20px; font-variant-numeric: tabular-nums; }
.read { margin: 0; padding: 8px 12px; border-radius: 10px; background: color-mix(in srgb, var(--ink) 6%, transparent); color: var(--dim); font-size: 13px; }
h3 { margin: 16px 0 2px; color: var(--dim); font-size: 13px; font-weight: 500; }
.row { display: flex; align-items: center; gap: 16px; width: 100%; min-height: 42px; }
.row ha-state-icon { flex: none; width: 24px; height: 24px; color: var(--state-icon-color, var(--dim)); }
.row span { flex: 1; min-width: 0; }
.row b { color: var(--dim); font-weight: 400; text-align: end; }
.row.warn b, .tyre.warn b { color: var(--warn); font-weight: 600; }
.tyres { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; padding-top: 6px; }
.tyre { display: grid; grid-template-columns: 1fr auto; padding: 8px 12px; border-radius: 10px; background: color-mix(in srgb, var(--ink) 6%, transparent); color: var(--dim); font-size: 12px; }
.tyre b { color: var(--ink); font-size: 14px; font-weight: 500; }
.tyre span { grid-column: 1 / -1; }
`;

const el = (tag, props = {}, ...children) => {
  const node = Object.assign(document.createElement(tag), props);
  node.append(...children.filter(child => child != null && child !== ""));
  return node;
};
const icon = name => {
  const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg"), path = document.createElementNS(svg.namespaceURI, "path");
  svg.setAttribute("viewBox", "0 0 24 24");
  svg.setAttribute("aria-hidden", "true");
  path.setAttribute("d", ICONS[name]);
  svg.append(path);
  return svg;
};

/** Devices of this integration, and cars that arrive over MQTT. */
const isCar = device => device?.identifiers?.some(([domain, id]) => domain === "nio_mate" || domain === "mqtt" && /^nio_mate_[0-9a-f]{24}$/.test(id));

/** What to write for a color: "teal" is that of the theme, as in Home Assistant's own cards. */
export const colorOf = name => /^[a-z-]+$/.test(name) ? `var(--${name}-color, ${name})` : name;

/** Which text color can be read on a background, as the browser reports it; null when it is see-through.
    On colors that are neither light nor dark no tint can be read, so there is only the text color. */
export const inkOn = color => {
  const [r, g, b, opacity = 1] = color.match(/[\d.]+/g)?.map(Number) ?? [];
  if (b === undefined || opacity < .5) return null;
  const [x, y, z] = (color.startsWith("color(") ? [r * 255, g * 255, b * 255] : [r, g, b]).map(part => { const value = part / 255; return value <= .04045 ? value / 12.92 : ((value + .055) / 1.055) ** 2.4; });
  const light = .2126 * x + .7152 * y + .0722 * z;
  return `${light > .18 ? "dark" : "light"}${light > .08 && light < .75 ? " plain" : ""}`;
};

/** The keys are at the end of the unique ids, whichever way the car arrives. */
export const keysOf = (entries, deviceId) => Object.fromEntries(entries
  .filter(entry => entry.device_id === deviceId && !entry.disabled_by && ["nio_mate", "mqtt"].includes(entry.platform))
  .flatMap(entry => { const key = /^(?:nio_mate_)?[0-9a-f]{24}_(.+)$/.exec(entry.unique_id ?? "")?.[1]; return key ? [[key, entry.entity_id]] : []; }));

let registry = null;
/** Asked for once by all cards, and again when something was renamed or added. */
const entries = hass => {
  if (registry?.of !== hass.entities) registry = { of: hass.entities, list: hass.callWS({ type: "config/entity_registry/list" }) };
  return registry.list;
};

const Base = globalThis.HTMLElement ?? class {};

class NioMateCard extends Base {
  #config; #hass; #ids = null; #askedFor; #seen = []; #picture = {}; #backdrop = ""; #backdropOf = ""; #timer;
  /** Set by Home Assistant while the card is being edited. */
  preview = false;

  static getStubConfig(hass) {
    return { device_id: Object.values(hass.devices ?? {}).find(isCar)?.id ?? "", range: "cltc" };
  }

  static getConfigForm() {
    const w = wordsFor(document.documentElement.lang || navigator.language);
    const options = [{ value: "cltc", label: w.cltc }, { value: "actual", label: w.actual }];
    return {
      schema: [
        { name: "device_id", required: true, selector: { device: { filter: [{ integration: "nio_mate" }, { integration: "mqtt", manufacturer: "NIO" }] } } },
        { name: "name", selector: { text: {} } },
        { name: "range", selector: { select: { mode: "box", options } } },
        { name: "look", type: "expandable", flatten: true, title: w.form.look, icon: "mdi:palette", schema: [
          { name: "background", selector: { ui_color: {} } },
          { name: "background_image", selector: { media: { accept: ["image/*"], clearable: true, image_upload: true, hide_content_type: true } } },
        ] },
      ],
      computeLabel: ({ name }) => w.form[name],
      computeHelper: ({ name }) => w.help[name],
    };
  }

  setConfig(config) {
    if (!config || typeof config !== "object") throw new Error("Invalid configuration");
    this.#config = config;
    this.#ids = null;
    this.#askedFor = null;
    this.#seen = [];
    if (this.#hass) this.hass = this.#hass;
  }

  /** A picture from the media library has to be looked up, once for each that is chosen. */
  async #findBackdrop() {
    const chosen = this.#config?.background_image, picture = String(chosen?.media_content_id ?? chosen ?? "");
    if (picture === this.#backdropOf) return;
    this.#backdropOf = picture;
    const found = picture.startsWith("media-source:")
      ? await this.#hass.callWS({ type: "media_source/resolve_media", media_content_id: picture }).then(({ url }) => url, () => "")
      : picture;
    if (this.#backdropOf !== picture) return;
    this.#backdrop = found && (this.#hass.hassUrl?.(found) ?? found);
    this.#render();
  }

  getCardSize() { return 4; }
  getGridOptions() { return { columns: 12, rows: 3, min_columns: 4, min_rows: 3, max_rows: 5 }; }

  connectedCallback() {
    // Times such as "5 minutes ago" go on without a new reading.
    this.#timer = setInterval(() => this.#render(), 60_000);
    if (this.#hass) this.#render();
  }

  disconnectedCallback() {
    clearInterval(this.#timer);
    this.#close();
  }

  set hass(hass) {
    this.#hass = hass;
    this.#findBackdrop();
    const device = this.#config?.device_id;
    if (device && this.#askedFor !== hass.entities) {
      const asked = this.#askedFor = hass.entities;
      entries(hass).then(list => {
        if (this.#askedFor !== asked || this.#config.device_id !== device) return;
        this.#ids = keysOf(list, device);
        this.#seen = [];
        this.hass = this.#hass;
      }, () => { registry = null; this.#askedFor = null; });
    }
    // Home Assistant calls this for every change in the house.
    const seen = [this.#ids, hass.language, hass.themes, hass.selectedTheme, hass.devices?.[device], ...Object.values(this.#ids ?? {}).map(id => hass.states[id])];
    if (seen.length === this.#seen.length && seen.every((value, at) => value === this.#seen[at])) return;
    this.#seen = seen;
    this.#render();
  }

  get #dialog() { return this.shadowRoot?.querySelector("dialog"); }
  get #words() { return wordsFor(this.#hass.locale?.language ?? this.#hass.language); }
  #state = key => this.#hass.states[this.#ids?.[key]];

  #build() {
    const root = this.attachShadow({ mode: "open" });
    const card = document.createElement("ha-card"), dialog = el("dialog");
    // A click next to it closes it.
    dialog.addEventListener("click", event => { if (event.target === dialog) this.#close(); });
    dialog.addEventListener("cancel", event => { event.preventDefault(); this.#close(); });
    root.append(el("style", { textContent: STYLE }), card, dialog);
  }

  #render() {
    if (!this.#hass || !this.#config || !this.isConnected) return;
    if (!this.shadowRoot) this.#build();
    const w = this.#words, card = this.shadowRoot.querySelector("ha-card"), { background } = this.#config, image = this.#backdrop;
    this.toggleAttribute("dark", Boolean(this.#hass.themes?.darkMode));
    card.style.backgroundColor = typeof background === "string" ? colorOf(background) : "";
    card.style.backgroundImage = image ? `linear-gradient(rgb(0 0 0 / 45%), rgb(0 0 0 / 62%)), url(${JSON.stringify(image)})` : "";
    const ink = image ? "light" : card.style.backgroundColor ? inkOn(getComputedStyle(card).backgroundColor) : null;
    if (ink) card.setAttribute("ink", ink); else card.removeAttribute("ink");

    if (!this.#config.device_id) return card.replaceChildren(el("div", { className: "note", textContent: w.pick }));
    if (!this.#ids) return;
    if (!this.#ids.soc) return card.replaceChildren(el("div", { className: "note", textContent: w.missing }));

    const language = this.#hass.locale?.language ?? this.#hass.language, now = Date.now();
    const car = carOf(this.#state), view = viewOf(car, { words: w, range: this.#config.range, now, language });
    const device = this.#hass.devices?.[this.#config.device_id];
    const name = this.#config.name || device?.name_by_user || device?.name || "NIO Mate";
    if (!card.querySelector(".car")) {
      const button = el("button", { type: "button", className: "car" }, el("span", { className: "name" }), el("span", { className: "lock" }), el("span", { className: "picture" }, el("img", { alt: "", draggable: false })),
        el("span", { className: "soc" }), el("span", { className: "range" }), el("span", { className: "bar" }, el("i")), el("span", { className: "line" }));
      button.addEventListener("click", () => this.#open());
      button.querySelector("img").addEventListener("error", event => event.target.removeAttribute("src"));
      card.replaceChildren(button);
    }
    const button = card.querySelector(".car"), part = part => button.querySelector(`.${part}`);
    button.className = ["car", view.tone, view.low && "low", view.old && "old"].filter(Boolean).join(" ");
    const lock = view.locked === null ? "" : view.locked ? w.lockedRow : w.unlocked;
    button.setAttribute("aria-label", [name, view.soc === null ? "" : w.battery(view.soc), w.range(view.range), lock, view.line].filter(Boolean).join(w.comma));
    part("name").textContent = name;
    part("lock").className = `lock${view.locked === false ? " unlocked" : ""}`;
    part("lock").replaceChildren(...view.locked === null ? [] : [icon(view.locked ? "lock" : "unlock")]);
    part("soc").replaceChildren(String(view.soc ?? "—"), el("small", { textContent: "%" }));
    part("range").textContent = view.range;
    part("bar").firstChild.style.width = `${Math.min(Math.max(view.soc ?? 0, 0), 100)}%`;
    part("line").replaceChildren(...view.icon ? [icon(view.icon)] : [], el("span", { className: "full", textContent: view.line }), el("span", { className: "short", textContent: view.short }));
    this.#showPicture(part("picture").firstChild);
    if (this.#dialog.open) this.#fill(car, name, w, language, now);
  }

  /** The address changes every few minutes, the picture only with the state of the entity. */
  #showPicture(img) {
    const entity = this.#state("picture"), address = entity?.attributes.entity_picture;
    const key = address && `${entity.entity_id} ${entity.state}`;
    if (img.hasAttribute("src") && this.#picture.key === key || this.#picture.address === address) return;
    this.#picture = { key, address };
    if (address) img.src = this.#hass.hassUrl?.(address) ?? address; else img.removeAttribute("src");
  }

  #open() {
    this.#dialog.showModal();
    this.#render();
    // The editor takes going back for leaving it, and asks about unsaved changes.
    if (this.preview) return;
    // The back button of a phone closes the overview instead of leaving the page.
    history.pushState({ ...history.state, [TYPE]: true }, "");
    addEventListener("popstate", () => this.#dialog.close(), { once: true });
  }

  async #close() {
    if (!this.#dialog?.open) return;
    this.#dialog.close();
    if (!history.state?.[TYPE]) return;
    const gone = new Promise(done => { addEventListener("popstate", done, { once: true }); setTimeout(done, 500); });
    history.back();
    await gone;
  }

  async #more(key) {
    const entityId = this.#ids[key];
    await this.#close();
    this.dispatchEvent(new CustomEvent("hass-more-info", { detail: { entityId }, bubbles: true, composed: true }));
  }

  /** Everything about the car. Each line leads to the history of that reading. */
  #fill(car, name, w, language, now) {
    const format = key => { const state = this.#state(key); return !state || MISSING.has(state.state) ? null : this.#hass.formatEntityState?.(state) ?? state.state; };
    const minutes = at => Math.max(0, Math.floor((now - at) / 60_000));
    const row = (key, label, value, warn = false) => {
      if (value == null || !this.#state(key)) return null;
      const glyph = document.createElement("ha-state-icon");
      Object.assign(glyph, { hass: this.#hass, stateObj: this.#state(key) });
      const line = el("button", { type: "button", className: `row${warn ? " warn" : ""}` }, glyph, el("span", { textContent: label }), el("b", { textContent: value }));
      line.addEventListener("click", () => this.#more(key));
      return line;
    };
    const group = (title, ...lines) => lines.some(Boolean) ? [el("h3", { textContent: title }), ...lines] : [];
    const parked = car.state === "parked" || car.state === "charging";
    const openings = (list, names) => list && (list.length ? upper((parked ? w.notOpen : w.opened)(w.list(list.map(key => names[key])))) : w.closed);
    const fence = this.#state("geofence")?.state;
    const place = fence && !MISSING.has(fence) ? fence : format("location");
    const charging = car.charging
      ? [car.power ? `${car.power.toFixed(1)} kW` : w.states.charging, car.fullAt && car.fullAt > now ? w.full(clockOf(car.fullAt, now, language)) : ""]
      : [w.notCharging, car.limit == null ? "" : w.limit(Math.round(car.limit))];
    const tyres = car.tyres.map(({ corner, key, text, low, high }) => {
      const tyre = el("button", { type: "button", className: `tyre${low || high ? " warn" : ""}` }, el("span", { textContent: w.tyres[corner] }), el("b", { textContent: text }), format(`tyre_temp_${corner}`));
      tyre.addEventListener("click", () => this.#more(key));
      return tyre;
    });
    const url = this.#hass.devices?.[this.#config.device_id]?.configuration_url;
    const close = el("button", { type: "button", title: w.close, ariaLabel: w.close }, icon("close"));
    close.addEventListener("click", () => this.#close());
    const top = this.#dialog.scrollTop;
    this.#dialog.ariaLabel = `${name} ${w.overview}`;
    this.#dialog.replaceChildren(
      el("header", {}, close, el("div", {}, el("small", { textContent: name }), el("h2", { textContent: w.overview })),
        /^https?:/.test(url ?? "") ? el("a", { href: url, target: "_blank", rel: "noreferrer", title: w.open, ariaLabel: w.open }, icon("open")) : null),
      el("div", { className: "body" },
        car.readAt ? el("p", { className: "read", textContent: w.read(clockOf(car.readAt, now, language), w.ago(minutes(car.readAt))) }) : null,
        ...group(w.groups.state,
          row("state", w.states[car.state] ?? w.waiting, car.since ? w.since(minutes(car.since)) : ""),
          row("location", w.rows.place, place),
          row("mileage", w.rows.mileage, format("mileage"))),
        ...group(w.groups.energy,
          row("soc", w.rows.soc, format("soc"), car.soc != null && car.soc <= 20 && !car.charging),
          row("range", w.rows.range, format("range")),
          row("actual_range", w.rows.actual, format("actual_range")),
          row("range_achieved", w.rows.achieved, format("range_achieved")),
          row(car.charging ? "charging_power" : "charging", w.rows.charging, charging.filter(Boolean).join(w.comma))),
        ...group(w.groups.body,
          row("locked", w.rows.lock, car.locked === null ? null : car.locked ? w.lockedRow : w.unlockedRow, parked && car.locked === false),
          row("doors_open", w.rows.doors, openings(car.doors, w.doors), parked && car.doors?.length > 0),
          row("windows_open", w.rows.windows, openings(car.windows, w.windows), parked && car.windows?.length > 0)),
        ...(tyres.length ? group(w.groups.tyres, el("div", { className: "tyres" }, ...tyres)) : []),
        ...group(w.groups.temperature, row("inside_temp", w.rows.inside, format("inside_temp")), row("outside_temp", w.rows.outside, format("outside_temp")))));
    this.#dialog.scrollTop = top;
  }
}

if (globalThis.customElements && !customElements.get(TYPE)) {
  customElements.define(TYPE, NioMateCard);
  const w = wordsFor(document.documentElement.lang || navigator.language);
  (window.customCards ??= []).push({
    type: TYPE, name: "NIO Mate", description: w.about, preview: true, documentationURL: "https://github.com/icekale/ha-nio-mate",
    // Offered when somebody picks the battery level of a car.
    getEntitySuggestion: (hass, entityId) => {
      const device = hass.entities?.[entityId]?.device_id;
      const battery = hass.states[entityId]?.attributes.device_class === "battery" && hass.entities[entityId].entity_category == null;
      return battery && isCar(hass.devices?.[device]) ? { config: { type: `custom:${TYPE}`, device_id: device } } : null;
    },
  });
}
