#!/usr/bin/env node
// Regenerates press-mentions/index.json from every press-mentions/<slug>/meta.yaml.
//
// Output is deterministic:
//   - entries sorted by date (descending), slug ascending as tiebreaker
//   - fixed key order in every entry
//   - 2-space JSON indent, trailing newline
//
// Requires Node >= 20 and the pinned `yaml` package (see package.json).

import { existsSync, readdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { parse } from "yaml";

const scriptDir = dirname(fileURLToPath(import.meta.url));
const repoRoot = dirname(scriptDir);
const pressDir = join(repoRoot, "press-mentions");
const outPath = join(pressDir, "index.json");

const slugs = readdirSync(pressDir, { withFileTypes: true })
  .filter((dirent) => dirent.isDirectory())
  .map((dirent) => dirent.name)
  .sort();

const str = (value) => (value === undefined || value === null ? undefined : String(value));

const entries = [];
for (const slug of slugs) {
  const metaPath = join(pressDir, slug, "meta.yaml");
  if (!existsSync(metaPath)) continue;

  const meta = parse(readFileSync(metaPath, "utf8"));

  // `uuid` comes from the asrp.media database for pieces recovered from its dump. Pieces added later from
  // outside outlets have no such record: they get `uuid: null` rather than an invented identifier.
  if (meta.uuid === undefined && meta.id !== slug) {
    throw new Error(`${metaPath}: no "uuid" and "id" does not match the folder name`);
  }

  // title map: en from `title`, ru from `title_ru`, plus every `title_LANG` -> LANG.
  const title = {};
  if (str(meta.title) !== undefined) title.en = str(meta.title);
  if (str(meta.title_ru) !== undefined) title.ru = str(meta.title_ru);
  for (const key of Object.keys(meta).sort()) {
    if (!key.startsWith("title_") || key === "title_ru") continue;
    title[key.slice("title_".length)] = str(meta[key]);
  }

  entries.push({
    uuid: str(meta.uuid) ?? null,
    slug,
    status: str(meta.status),
    date: str(meta.date),
    outlet: str(meta.outlet),
    language: str(meta.language),
    original_source_url: str(meta.original_source_url),
    title,
    tags: meta.tags ?? [],
    cluster_ids: meta.cluster_ids ?? [],
    translations: meta.translations ?? [],
  });
}

entries.sort((a, b) => {
  if (a.date !== b.date) return a.date < b.date ? 1 : -1; // date descending
  return a.slug < b.slug ? -1 : a.slug > b.slug ? 1 : 0; // stable tiebreaker
});

writeFileSync(outPath, JSON.stringify(entries, null, 2) + "\n");
console.log(`wrote ${outPath} (${entries.length} entries)`);
