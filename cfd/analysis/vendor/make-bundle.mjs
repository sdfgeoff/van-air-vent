// Builds three-bundle.js: three.js core + the WebGL module entry + OrbitControls,
// merged into ONE classic script so the exported viewer HTML stays a single
// self-contained file (no ES modules, no import maps, no network).
//
// The vendored sources are three.js r184's split build (MIT), copied from
// shockwave-slicer/gcode-viewer/vendor. Transforms applied:
//   three.core.min.js    export{A as B,...}      -> return {B:A,...}   (inside an IIFE -> const THREE)
//   three.module.min.js  export{...}from"core"   -> dropped (already on THREE via the core)
//                        import{A as a,...}from  -> const {A:a,...} = THREE;
//                        export{A as B,...}      -> Object.assign(THREE,{B:A,...})
//   OrbitControls.js     import{...}from         -> const {...} = THREE;
//                        export{OrbitControls}   -> return OrbitControls;
// Each source is wrapped in its own strict-mode IIFE because the minified files
// reuse short top-level names; ESM semantics (module scope, strict mode) are
// preserved by the wrappers.
//
// Regenerate after updating the vendored files:  node make-bundle.mjs
import { readFileSync, writeFileSync } from "node:fs";
import { dirname } from "node:path";
import { fileURLToPath } from "node:url";

const dir = dirname(fileURLToPath(import.meta.url));
const read = (p) => readFileSync(`${dir}/${p}`, "utf8");
const items = (list) => list.split(",").map((s) => s.trim()).filter(Boolean);
// "local as public" list -> object literal {public: local, ...}
const namespace = (list) =>
  `{${items(list).map((s) => {
    const [local, pub] = s.split(/\s+as\s+/);
    return `${pub ?? local}:${local}`;
  }).join(",")}}`;
// "public as local" list -> destructuring {public: local, ...}
const bindings = (list) =>
  `{${items(list).map((s) => {
    const [pub, local] = s.split(/\s+as\s+/);
    return `${pub}:${local ?? pub}`;
  }).join(",")}}`;
// Public names a bare/aliased export list offers.
const exported = (list) =>
  new Set(items(list).map((s) => (s.split(/\s+as\s+/)[1] ?? s.split(/\s+as\s+/)[0]).trim()));

const IMPORT = /import\s*\{([^}]*)\}\s*from\s*["'][^"']*["'];?/;
const REEXPORT = /export\s*\{[^}]*\}\s*from\s*["'][^"']*["'];?/g;
const EXPORT = /export\s*\{([^}]*)\};?/;

const core = read("three.core.min.js");
const mod = read("three.module.min.js");
const orbit = read("OrbitControls.js");

// The core must export every name the other two files import.
const coreExports = exported(core.match(EXPORT)[1]);
for (const [name, src] of [["three.module.min.js", mod], ["OrbitControls.js", orbit]]) {
  const missing = items(src.match(IMPORT)[1])
    .map((s) => s.split(/\s+as\s+/)[0].trim())
    .filter((pub) => !coreExports.has(pub));
  if (missing.length)
    throw new Error(`${name} imports names the core does not export: ${missing.join(", ")}`);
}

const bundle = `/*! three.js r${coreExports.has("REVISION") ? (core.match(/REVISION\\s*=\\s*"(\\d+)"/)?.[1] ?? "184") : "184"} (MIT License, https://threejs.org)
 * Vendored split build (three.core.min.js + three.module.min.js) and the
 * OrbitControls addon, transformed by make-bundle.mjs into a single classic
 * script for offline single-file inlining. Do not edit; regenerate with:
 *   node make-bundle.mjs
 */
const THREE = (function () {
  "use strict";
${core.replace(EXPORT, (_, list) => `return ${namespace(list)};`)}
})();
(function () {
  "use strict";
${mod
  .replace(REEXPORT, "")
  .replace(IMPORT, (_, list) => `const ${bindings(list)} = THREE;`)
  .replace(EXPORT, (_, list) => `Object.assign(THREE, ${namespace(list)});`)}
})();
const OrbitControls = (function () {
  "use strict";
${orbit
  .replace(IMPORT, (_, list) => `const ${bindings(list)} = THREE;`)
  .replace(EXPORT, (_, list) => `return ${items(list).pop().split(/\s+as\s+/).pop().trim()};`)}
})();
`;
writeFileSync(`${dir}/three-bundle.js`, bundle);
console.log(`three-bundle.js written (${(bundle.length / 1024).toFixed(0)} KiB)`);