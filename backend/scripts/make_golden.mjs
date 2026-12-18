// Membuat "golden data": hasil hitungan lib JS v1 pada data demo.
// Hasilnya (tests/golden/*.json) menjadi kunci jawaban untuk test rumus Python (M2).
//
// Jalankan dari folder backend:  node scripts/make_golden.mjs
//
// Penting: lib v1 di scripts/v1_lib/ disalin APA ADANYA dan tidak boleh diedit.
// Kalau rumus v1 punya kekurangan, itu tetap direkam di sini. Perbaikan rumus
// dilakukan di Python dan dicatat sebagai perbedaan yang disengaja (brief §8.1).

import { createHash } from "node:crypto";
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

import estimateBreedingValue from "./v1_lib/breedingValue.js";
import estimateGeneticCorrelation from "./v1_lib/correlationGenetic.js";
import estimateDescriptiveAnalytics from "./v1_lib/descriptive.js";
import estimateHeritability from "./v1_lib/heritability.js";

const V1_COMMIT = "f0bf3708c0434c739325673c0485deb192f1e966"; // Najmi-nofel/heritability

const FAKTOR = "sire";
const TRAITS = ["birth_weight", "weaning_weight", "average_daily_gain"];

const root = join(dirname(fileURLToPath(import.meta.url)), "..");
const csvPath = join(root, "data", "demo.csv");
const outDir = join(root, "tests", "golden");

// --- 1. Baca CSV. Semua sel berupa string, sama seperti saat user upload di v1.
//        Sel kosong menjadi "" (dianggap data hilang oleh v1).
function readCsv(path) {
  const [header, ...lines] = readFileSync(path, "utf8")
    .replace(/^﻿/, "")
    .split(/\r?\n/)
    .filter((line) => line.length > 0);
  const cols = header.split(",");
  return lines.map((line) => {
    const cells = line.split(",");
    return Object.fromEntries(cols.map((c, i) => [c, cells[i] ?? ""]));
  });
}

const rows = readCsv(csvPath);

// --- 2. Fungsi v1 mengubah isi `data` secara langsung (convertString) dan
//        memenuhi konsol dengan log. Beri tiap panggilan salinan baru
//        dan bungkam konsol supaya hasilnya terisolasi dan bersih.
function runV1(fn) {
  const saved = { log: console.log, warn: console.warn, error: console.error };
  console.log = console.warn = console.error = () => {};
  try {
    return fn(structuredClone(rows), FAKTOR, [...TRAITS]);
  } finally {
    Object.assign(console, saved);
  }
}

const results = {
  descriptive: runV1(estimateDescriptiveAnalytics),
  heritability: runV1(estimateHeritability),
  genetic_correlation: runV1(estimateGeneticCorrelation),
  breeding_value: runV1(estimateBreedingValue),
};

// --- 3. Simpan. JSON.stringify mengubah NaN/Infinity menjadi null.
mkdirSync(outDir, { recursive: true });
const write = (name, obj) =>
  writeFileSync(join(outDir, name), JSON.stringify(obj, null, 2) + "\n");

for (const [name, obj] of Object.entries(results)) {
  write(`${name}.json`, obj);
}

write("_meta.json", {
  v1_commit: V1_COMMIT,
  input: "data/demo.csv",
  input_sha256: createHash("sha256").update(readFileSync(csvPath)).digest("hex"),
  n_rows: rows.length,
  faktor: FAKTOR,
  traits: TRAITS,
});

console.log(`Selesai: ${Object.keys(results).length} file golden di ${outDir}`);
