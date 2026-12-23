import { mkdtempSync, readFileSync, readdirSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, resolve } from "node:path";
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";
import ts from "typescript";

const here = dirname(fileURLToPath(import.meta.url));
const root = resolve(here, "../..");
const temp = mkdtempSync(resolve(tmpdir(), "kynorbit-runtime-scene-"));
try {
  const source = readFileSync(resolve(root, "viewer/src/scene/scene-document.ts"), "utf8");
  const output = ts.transpileModule(source, {
    compilerOptions: { module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2022, strict: true },
  }).outputText;
  const modulePath = resolve(temp, "scene-document.cjs");
  writeFileSync(modulePath, output, "utf8");
  const require = createRequire(import.meta.url);
  const { validateRuntimeSceneDocument } = require(modulePath);
  const schema = JSON.parse(readFileSync(resolve(root, "schemas/runtime-scene-v0.1.schema.json"), "utf8"));
  const sourceManifest = JSON.parse(readFileSync(resolve(root, "viewer/fixtures/synthetic-package/scene.json"), "utf8"));
  const results = [];
  for (const kind of ["valid", "invalid"]) {
    const dir = resolve(root, "schemas/fixtures", kind);
    const names = readdirSync(dir).filter((name) => name.startsWith("runtime-scene.v0.1.") && name.endsWith(kind === "valid" ? ".valid.json" : ".invalid.json")).sort();
    for (const name of names) {
      const document = JSON.parse(readFileSync(resolve(dir, name), "utf8"));
      const issues = validateRuntimeSceneDocument(document, sourceManifest, schema);
      results.push({
        fixture: name,
        diagnostics: issues.map(({ code, path }) => ({ code, path })).sort((a, b) => a.code.localeCompare(b.code) || a.path.localeCompare(b.path)),
      });
    }
  }
  const baseDocument = JSON.parse(readFileSync(resolve(root, "schemas/fixtures/valid/runtime-scene.v0.1.valid.json"), "utf8"));
  const duplicateManifest = structuredClone(sourceManifest);
  const assetId = baseDocument.objects[0].asset_ref.asset_id;
  duplicateManifest.assets.push({ asset_id: assetId, manifest_uri: "assets/replacement.asset.json" });
  const malformedDocument = structuredClone(baseDocument);
  const assetUri = malformedDocument.objects[0].asset_ref.manifest_uri;
  delete malformedDocument.objects[0].asset_ref.asset_id;
  const malformedManifest = structuredClone(sourceManifest);
  malformedManifest.assets = [{ manifest_uri: assetUri }];
  const trailingNewlineDocument = structuredClone(baseDocument);
  trailingNewlineDocument.scene_id += "\\n";
  const probes = [
    ["@duplicate-source-asset-id", baseDocument, duplicateManifest],
    ["@missing-source-asset-id", malformedDocument, malformedManifest],
    ["@scene-id-trailing-line-feed", trailingNewlineDocument, sourceManifest],
    ...[["@quaternion-inside-tolerance", 0.5e-6], ["@quaternion-outside-tolerance", 1.5e-6]].map(([name, delta]) => {
      const document = structuredClone(baseDocument);
      document.objects[0].local_transform.rotation = [1 + delta, 0, 0, 0];
      return [name, document, sourceManifest];
    }),
  ];
  for (const [name, document, manifest] of probes) {
    const issues = validateRuntimeSceneDocument(document, manifest, schema);
    results.push({
      fixture: name,
      diagnostics: issues.map(({ code, path }) => ({ code, path })).sort((a, b) => a.code.localeCompare(b.code) || a.path.localeCompare(b.path)),
    });
  }
  process.stdout.write(JSON.stringify(results));
} finally {
  rmSync(temp, { recursive: true, force: true });
}
