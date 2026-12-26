// Run with Node. HA assigns layout after the first hass setter call.
const test = require("node:test");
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
