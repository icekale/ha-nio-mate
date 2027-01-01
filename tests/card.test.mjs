// What the card says, from the states of both ways a car can arrive. Run: node --test tests/
import assert from "node:assert/strict";
import { test } from "node:test";
import { carOf, colorOf, inkOn, keysOf, viewOf, wordsFor } from "../custom_components/nio_mate/www/nio-mate-card.js";

process.env.TZ = "Asia/Shanghai";
const now = Date.parse("2027-01-01T18:47:00+08:00"), zh = wordsFor("zh-Hans"), en = wordsFor("en-GB");
const at = clock => new Date(`2027-01-01T${clock}:00+08:00`).toISOString();
const km = { unit_of_measurement: "km" }, bar = { unit_of_measurement: "bar" };
const parked = {
  soc: "78", range: ["466", km], actual_range: ["371", km], state: "parked", sampled_at: at("18:42"), locked: "off", fetch_problem: "off",
  door_front_left: "off", door_front_right: "off", trunk: "off", hood: "off", window_front_left: "off", sunroof: "off",
  tyre_front_left: ["2.4", bar], tyre_front_right: ["2.4", bar], update_install: "unknown",
};
const look = (changes = {}, options = {}) => {
  const states = { ...parked, ...changes };
  const car = carOf(key => key in states ? { state: [states[key]].flat()[0], attributes: [states[key]].flat()[1] ?? {} } : undefined);
  return { car, ...viewOf(car, { words: zh, now, language: "zh-CN", ...options }) };
};

test("平时只说状态和另一个续航", () => {
  const view = look();
  assert.deepEqual([view.soc, view.range, view.line, view.short, view.tone, view.locked], [78, "466 km", "已驻车 · 实估 371 km", "实估 371 km", "", true]);
  const actual = look({}, { range: "actual" });
  assert.deepEqual([actual.range, actual.short], ["371 km", "CLTC 466 km"]);
});

test("没锁、没关和胎压低都说，窄的只说最要紧的", () => {
  const view = look({ locked: "on", door_front_left: "on", sunroof: "on", tyre_front_right: ["2.1", bar] });
  assert.equal(view.line, "未锁车，左前门、天窗没关，右前胎压 2.1 bar 偏低");
  assert.deepEqual([view.short, view.tone, view.locked], ["未锁车", "warn", false]);
  assert.equal(look({ sunroof: "on" }).short, "有门窗没关");
  const all = Object.fromEntries(["door_front_left", "door_front_right", "trunk", "hood", "sunroof"].map(key => [key, "on"]));
  assert.equal(look(all).line, "左前门、右前门、尾门等 5 处没关");
  assert.equal(look({ locked: "on", sunroof: "on" }, { words: en }).line, "Unlocked; sunroof open");
});

test("行驶时开窗和没锁很平常，胎压低仍然要说", () => {
  const view = look({ state: "driving", locked: "on", window_front_left: "on" });
  assert.deepEqual([view.line, view.tone], ["行驶中", ""]);
  assert.equal(look({ state: "driving", tyre_front_left: ["3.6", bar] }).line, "左前胎压 3.6 bar 偏高");
});

test("充电时说几点充满和功率，两种单位一样", () => {
  const charging = { state: "charging", charge_full_at: at("21:40") };
  for (const power of [["11000", { unit_of_measurement: "W" }], ["11.0", { unit_of_measurement: "kW" }]]) {
    const view = look({ ...charging, charging_power: power });
    assert.deepEqual([view.line, view.short, view.tone, view.icon], ["21:40 充满 · 11.0 kW", "21:40 充满", "charge", "bolt"]);
  }
  assert.equal(look({ state: "charging", charge_full_at: "unknown" }).line, "充电中");
  // 过了预计的时间还在充
  assert.equal(look({ state: "charging", charge_full_at: at("18:00") }).short, "充电中");
});

test("电量低标红，充电时不标", () => {
  assert.equal(look({ soc: "20" }).low, true);
  assert.equal(look({ soc: "20", state: "charging" }).low, false);
});

test("读数旧了、停止读取、连不上，各有说法，旧读数不据此提醒", () => {
  const old = look({ sampled_at: at("14:05") });
  assert.deepEqual([old.line, old.short, old.icon, old.old], ["14:05 的读数", "14:05", "clock", false]);
  const ended = look({ locked: "on", sunroof: "on", soc: "10", fetch_problem: ["on", { stopped: "login" }] });
  assert.deepEqual([ended.line, ended.tone, ended.old, ended.low, ended.locked], ["蔚来登录已失效", "warn", true, false, null]);
  assert.deepEqual([look({ fetch_problem: ["off", { stopped: "paused" }] }).line], ["已暂停记录"]);
  assert.equal(look({ fetch_problem: "on" }).line, "上次读取失败");
  const away = look({ soc: "unavailable" });
  assert.deepEqual([away.line, away.old, away.soc], ["读不到车况", true, null]);
});

test("没有上报的不当作关着，也不当作 0", () => {
  const { car, range } = look({ range: "unknown", door_front_left: "unknown", door_front_right: "unknown", trunk: "unknown", hood: "unknown", locked: "unknown", tyre_front_left: "unknown" });
  assert.deepEqual([car.doors, car.windows, car.locked, range, car.tyres.length], [null, [], null, "— km", 1]);
});

test("换成别的单位时，胎压的界限不变", () => {
  const psi = value => [String(value), { unit_of_measurement: "psi" }];
  assert.equal(look({ tyre_front_left: psi(30), tyre_front_right: psi(34) }).line, "左前胎压 30 psi 偏低");
  assert.equal(look({ tyre_front_left: psi(34), tyre_front_right: psi(34) }).tone, "");
  assert.equal(look({ range: ["290", { unit_of_measurement: "mi" }] }).range, "290 mi");
});

test("两种接法的实体都认得，别的设备和停用的不算", () => {
  const id = "1d04e9d8e8538f999b4f3f68", entry = (platform, unique_id, entity_id, more = {}) => ({ platform, unique_id, entity_id, device_id: "car", disabled_by: null, ...more });
  const entries = [
    entry("nio_mate", `${id}_soc`, "sensor.a"), entry("mqtt", `nio_mate_${id}_tyre_front_left`, "sensor.b"),
    entry("mqtt", `nio_mate_${id}_range`, "sensor.c", { disabled_by: "user" }), entry("nio_mate", `${id}_range`, "sensor.d", { device_id: "other" }),
    entry("template", `${id}_mileage`, "sensor.e"), entry("mqtt", "something_else", "sensor.f"),
  ];
  assert.deepEqual(keysOf(entries, "car"), { soc: "sensor.a", tyre_front_left: "sensor.b" });
});

test("背景浅用深色字，背景深用浅色字，不深不浅的只用一种颜色", () => {
  const inks = ["rgb(255, 255, 255)", "rgb(180, 188, 196)", "rgb(20, 33, 61)", "rgb(0 0 0)", "color(srgb 0.95 0.95 0.95)", "rgba(0, 0, 0, 0)", "none"].map(inkOn);
  assert.deepEqual(inks, ["dark", "dark plain", "light", "light", "dark", null, null]);
  // 青、蓝、红和深紫
  assert.deepEqual(["rgb(0, 188, 212)", "rgb(33, 150, 243)", "rgb(244, 67, 54)", "rgb(110, 65, 171)"].map(inkOn), ["dark plain", "dark plain", "dark plain", "light plain"]);
  assert.deepEqual(["teal", "deep-purple", "#123456", "rgb(1 2 3)"].map(colorOf), ["var(--teal-color, teal)", "var(--deep-purple-color, deep-purple)", "#123456", "rgb(1 2 3)"]);
});
