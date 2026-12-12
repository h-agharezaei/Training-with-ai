// Validate the window.LESSON data of every English lesson that uses lesson.js.
// Usage (from the repo root):  node english/tools/check-lessons.mjs
import { readdirSync, readFileSync, existsSync } from "node:fs";
import { join, dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import vm from "node:vm";

const englishDir = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const REGISTERS = new Set(["casual", "formal", "written"]);
let failures = 0;

function check(file, condition, message) {
  if (!condition) { failures += 1; console.error(`✗ ${file}: ${message}`); }
}

for (const folder of readdirSync(englishDir).filter((name) => /^\d\d-/.test(name)).sort()) {
  const file = join(folder, "index.html");
  const html = readFileSync(join(englishDir, file), "utf8");
  if (!html.includes("lesson.js")) { console.log(`· ${file}: legacy format, skipped`); continue; }

  const match = html.match(/<script>\s*(window\.LESSON\s*=[\s\S]*?)<\/script>/);
  check(file, match, "no inline window.LESSON script");
  if (!match) continue;
  const sandbox = { window: {} };
  try { vm.runInNewContext(match[1], sandbox); } catch (error) { check(file, false, `script error: ${error.message}`); continue; }
  const L = sandbox.window.LESSON;

  check(file, Number(folder.slice(0, 2)) === L.number, `number ${L.number} does not match folder`);
  check(file, L.phrases.length >= 12 && L.phrases.length <= 15, `expected 12–15 phrases, got ${L.phrases.length}`);
  for (const r of REGISTERS) check(file, L.phrases.some((p) => p.register === r), `no "${r}" phrase`);
  L.phrases.forEach((p, i) => {
    for (const key of ["category", "register", "english", "pronunciation", "translation", "usage"]) check(file, p[key], `phrase ${i + 1} missing ${key}`);
    check(file, REGISTERS.has(p.register), `phrase ${i + 1} has unknown register "${p.register}"`);
  });
  const translations = L.phrases.map((p) => p.translation);
  check(file, new Set(translations).size === translations.length, "duplicate phrase translations (quiz would be ambiguous)");
  check(file, (L.vocabulary || []).every((v) => v.en && v.fa), "vocabulary items need en and fa");
  check(file, L.mistakes.length >= 3 && L.mistakes.length <= 5, `expected 3–5 mistakes, got ${L.mistakes.length}`);
  L.mistakes.forEach((m, i) => check(file, m.wrong && m.right && m.note && m.wrong !== m.right, `mistake ${i + 1} incomplete`));
  check(file, L.dialogues.length === 2, "expected 2 dialogues");
  check(file, L.dialogues.some((d) => d.kind === "meeting") && L.dialogues.some((d) => d.kind === "message"), "need one meeting and one message dialogue");
  L.dialogues.forEach((d, i) => d.lines.forEach((line, j) => check(file, line.speaker && line.english && line.persian, `dialogue ${i + 1} line ${j + 1} incomplete`)));

  const X = L.exercises;
  check(file, X.quiz.length === 5 && new Set(X.quiz).size === 5, "quiz needs 5 distinct phrase indices");
  X.quiz.forEach((i) => check(file, Number.isInteger(i) && i >= 0 && i < L.phrases.length, `quiz index ${i} out of range`));
  check(file, X.fillBlanks.length >= 3, "need at least 3 fill-in-the-blank items");
  X.fillBlanks.forEach((f, i) => {
    check(file, f.sentence.split("___").length === 2, `blank ${i + 1} must contain exactly one ___`);
    check(file, f.options.includes(f.answer), `blank ${i + 1} answer not in options`);
    check(file, new Set(f.options).size === f.options.length, `blank ${i + 1} has duplicate options`);
    check(file, f.note, `blank ${i + 1} missing note`);
  });
  check(file, X.rewrite.length >= 2 && X.rewrite.every((r) => r.prompt && r.source && r.model), "need 2+ complete rewrite items");
  check(file, X.translate.length >= 3 && X.translate.every((t) => t.persian && t.model), "need 3+ complete translate items");
  check(file, typeof X.speaking === "string" && X.speaking.length > 40, "speaking task missing");
  const P = X.production;
  check(file, P && P.task && P.model && P.link && P.linkLabel, "production task incomplete");
  if (P && P.link) check(file, existsSync(resolve(englishDir, folder, P.link)), `production link not found: ${P.link}`);

  for (const href of html.matchAll(/href="([^"#]+)"/g)) {
    if (/^https?:/.test(href[1])) continue;
    check(file, existsSync(resolve(englishDir, folder, href[1])), `broken link: ${href[1]}`);
  }
  console.log(`✓ ${file}: ${L.phrases.length} phrases, ${L.mistakes.length} mistakes, ${L.dialogues.length} dialogues`);
}

if (failures) { console.error(`\n${failures} problem(s) found`); process.exit(1); }
console.log("\nAll lessons valid.");
