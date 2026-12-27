// Run with Node. HA assigns layout after the first hass setter call.
const test = require("node:test");
const assert = require("node:assert/strict");
const vm = require("node:vm");
const fs = require("node:fs");
const path = require("node:path");
test("Home Assistant layout metadata survives subsequent state changes", () => {
  const file = path.join(__dirname, "../custom_components/xiaomi_cloud_map_extractor/jonr-card.js");
  let Card;
  vm.runInNewContext(fs.readFileSync(file, "utf8"), {
    HTMLElement: class {},
    window: {},
    customElements: { get: () => undefined, define: (_, ctor) => Card = ctor }
  });
  const card = new Card();
  const el = { replaceChildren(){}, classList: { contains: () => false } };
  card.shadowRoot = { querySelector: () => el };
  card.$ = () => el;
  card.setConfig({});
  const refresh = () => {
    card.hass = { states: { [card.cfg.entity]: {state: "docked", attributes: {}} } };
  };
  refresh();
  card.layout = "grid";
  card.preview = true;
  refresh();
});
test("Zone corners are normalized and inverse rotated relative to the crop", () => {
  let Card;
  vm.runInNewContext(fs.readFileSync(path.join(__dirname,
    "../custom_components/xiaomi_cloud_map_extractor/jonr-card.js"), "utf8"), {
    HTMLElement: class {}, window: {},
    customElements: { get: () => undefined, define: (_, ctor) => Card = ctor }
  });
  const card = new Card();
  card.points = [[.4,.6],[.1,.2]];
  const expected = [[20,60,50,140],[50,40,90,100],[70,100,100,180],[30,140,70,200]];
  expected.forEach((rect,i)=>{
    card.geometry = [10,20,101,201,i*90];
    assert.deepEqual(Object.values(card._zone()),rect);
  });
  card.points.pop();
  assert.equal(card._zone(),null);
});
