#!/usr/bin/env node
// Smoke test for the web interface: runs the page's script against a stub of the browser
// and fails if it throws before reaching its end (a typo there leaves a blank page on the
// Link), then checks how it edits the menu's settings. Takes the page as built, so with tools/dev_server.py running:
//
//     curl -s http://localhost:8064/ | node tools/check_ui.js
//     curl -s --compressed http://sc64link.local/ | node tools/check_ui.js
const page = require("fs").readFileSync(0, "utf8");
const script = page.match(/<script>\n"use strict";([\s\S]*)<\/script>/);
if (!script) { console.log("no script found in the page"); process.exit(1); }
const any = () => new Proxy(function () {}, {
  get: (t, k) => k === Symbol.toPrimitive ? () => "" : k === "length" ? 0 : k === "forEach" || k === "map" ? () => [] : any(),
  apply: () => any(), construct: () => any(), set: () => true });
Object.assign(globalThis, { document: any(), history: any(), localStorage: { getItem: () => null, setItem() {} },
  location: { port: "", protocol: "http:", hash: "#home", reload() {} }, matchMedia: () => ({ matches: false }),
  fetch: () => new Promise(() => {}), setInterval: () => 0, addEventListener() {} });
Object.defineProperty(globalThis, "navigator", { value: { languages: ["en"] }, configurable: true });
globalThis.window = globalThis;
let page_;
try { page_ = new Function(script[1] + "\nreturn { iniGet, iniSet };")(); console.log("the page's script runs to its end"); }
catch (error) { console.log("the page's script stops: " + error.message); process.exit(1); }

// The switches of the menu's config.ini (issue #5): as the menu writes it, with the pair of
// lines older versions of the page left behind, without the key, without the section.
const assert = require("assert"), { iniGet, iniSet } = page_;
const written = "[menu]\r\npal60 = false\r\nbgm_enabled = true\r\n[menu_beta_flag]\r\nrumble_enabled = true\r\n";
assert.equal(iniGet(written, "pal60"), "false");
assert.equal(iniGet(written, "pal6"), null);
assert.equal(iniSet(written, "pal60", true), written.replace("pal60 = false", "pal60 = true"));
assert.equal(iniSet(written, "rumble_enabled", false), written.replace("rumble_enabled = true", "rumble_enabled = false"));
const twice = "[menu]\npal60=1\nfirst_run = false\npal60 = false\n";
assert.equal(iniGet(twice, "pal60"), "false");
assert.equal(iniSet(twice, "pal60", true), "[menu]\nfirst_run = false\npal60 = true\n");
assert.equal(iniSet("[menu]\r\nfirst_run = false\r\n", "pal60", true), "[menu]\r\npal60 = true\r\nfirst_run = false\r\n");
assert.equal(iniSet("[menu]", "pal60", true), "[menu]\npal60 = true\n");
assert.equal(iniSet("", "pal60", false), "[menu]\npal60 = false\n");
console.log("the menu's settings are read and written as the menu does");
