// Tests for app/index.html's "guards" section: the vault path guard, the write guard on desktop.fs, shell quoting,
// the links Cairn opens, a photo's name from inbox/ and the clipboard-image command. The section is cut out of the app and run on its own, so these test the shipped code.
// Run: node --test tools/tests/
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { execFileSync } from "node:child_process";

const app = readFileSync(new URL("../../app/index.html", import.meta.url), "utf8");
const start = app.indexOf("// ---------- guards:");
const end = app.indexOf("// ---------- ", start + 10);
assert.ok(start > 0 && end > start, "the guards section is missing from app/index.html");
const ROOT = "~/Documents/Vault";
const G = new Function(`const vaultDir=()=>${JSON.stringify(ROOT)};let desktop;
${app.slice(start, end)}
return {vaultRel,inVault,shq,shPath,openableUrl,guardDesktop,DATA_RULE,noWrite,noRead,PH_RE,photoName,CLIP_PNG,clipPng};`)();

test("vaultRel keeps plain paths inside the vault", () => {
  for (const p of ["INBOX.md", "wiki/notes/Kafka Basics.md", "inbox/2026-11-28-1650-ddia.md", ".raw/x.md", "wiki/notes/Café & co.md", "wiki/notes/a..b.md"])
    assert.equal(G.vaultRel(p), p);
  assert.equal(G.vaultRel("./wiki/notes/x.md"), "wiki/notes/x.md");
  assert.equal(G.vaultRel("  INBOX.md  "), "INBOX.md");
});

test("vaultRel refuses traversal, absolute paths, schemes and odd characters", () => {
  for (const p of ["", " ", "..", "../x.md", "wiki/../../x.md", "wiki/notes/..", "wiki/./x.md", "wiki//x.md", "wiki/notes/",
    "/etc/passwd", "/Users/someone/Vault/INBOX.md", "~/x.md", "~", "C:/x.md", "c:\\x.md", "file:///etc/passwd",
    "obsidian://open", "https://example.com/x.md", "wiki\\..\\x.md", "..\\x.md", "wiki/x\u0000.md", "wiki/x\n.md",
    "wiki/x\r.md", "x".repeat(401), null, undefined])
    assert.equal(G.vaultRel(p), null, JSON.stringify(p));
});

test("inVault accepts the vault and paths under it, nothing else", () => {
  for (const p of [ROOT, `${ROOT}/INBOX.md`, `${ROOT}/wiki/notes/x.md`, `${ROOT}/wiki/assets`, `${ROOT}/wiki/assets/`])
    assert.equal(G.inVault(p, ROOT), true, p);
  for (const p of [`${ROOT}/../x.md`, `${ROOT}/wiki/../../x.md`, `${ROOT}/./x.md`, `${ROOT}//x.md`, `${ROOT}-other/x.md`,
    "~/Documents/VaultX/x.md", "/etc/passwd", "~/x.md", `${ROOT}/x\u0000.md`, "", null])
    assert.equal(G.inVault(p, ROOT), false, String(p));
  for (const root of ["", "/", "~", "///", null]) assert.equal(G.inVault("/etc/x", root), false, `root ${root}`);
  assert.equal(G.inVault(`${ROOT}/INBOX.md`, `${ROOT}/`), true, "a trailing slash on the vault folder is fine");
  assert.equal(G.inVault(`${ROOT}/`, ROOT), true, "the vault folder with a trailing slash");
});

test("guardDesktop lets vault writes through and refuses the rest, before anything reaches the disk", async () => {
  const done = [];
  const rec = (op) => async (...a) => { done.push([op, ...a]); return "ok"; };
  const raw = { fs: { writeFile: rec("write"), appendFile: rec("append"), mkdir: rec("mkdir"), rename: rec("rename"), readFile: rec("read"), exists: async () => true,
    rm: rec("rm"), rmdir: rec("rmdir"), copyFile: rec("copy"), somethingNew: rec("new"), stat: rec("stat"), readdir: rec("readdir") },
    shell: { trashItem: rec("trash"), openPath: rec("openPath") }, childProcess: { exec: rec("exec") }, other: 1 };
  const d = G.guardDesktop(raw);
  await d.fs.writeFile(`${ROOT}/wiki/notes/x.md`, "x", "utf8");
  await d.fs.mkdir(`${ROOT}/wiki/assets`, { recursive: true });
  await d.fs.rename(`${ROOT}/inbox/a.md`, `${ROOT}/.raw/a.md`);
  await d.shell.trashItem(`${ROOT}/wiki/notes/x.md`);
  await d.fs.readFile("/anywhere/read-is-not-guarded.md");
  assert.equal(done.length, 5);
  for (const [fn, args] of [[d.fs.writeFile, ["/etc/x.md", "x"]], [d.fs.writeFile, [`${ROOT}/../x.md`, "x"]], [d.fs.appendFile, ["~/x.md", "x"]],
    [d.fs.mkdir, ["/tmp/x"]], [d.fs.rename, [`${ROOT}/inbox/a.md`, "/tmp/a.md"]], [d.fs.rename, ["/tmp/a.md", `${ROOT}/a.md`]], [d.shell.trashItem, ["/Users/x/Documents"]],
    [d.fs.rm, ["/Users/x", { recursive: true }]], [d.fs.rm, [`${ROOT}/../x`]], [d.fs.rmdir, ["~/Documents"]], [d.fs.copyFile, [`${ROOT}/a.md`, "/tmp/a.md"]],
    [d.fs.copyFile, ["/etc/passwd", `${ROOT}/a.md`]], [d.fs.somethingNew, ["/tmp/x"]], [d.shell.openPath, ["/Applications/Calculator.app"]]])
    await assert.rejects(fn(...args), /only .* inside your vault/);
  assert.equal(done.length, 5, "a refused call never reached the real desktop");
  await d.fs.rm(`${ROOT}/wiki/notes/x.md`);
  await d.fs.copyFile(`${ROOT}/a.md`, `${ROOT}/b.md`);
  await d.fs.stat("/elsewhere/stat-is-a-read");
  await d.fs.readdir("/elsewhere");
  assert.equal(done.length, 9, "vault writes of any kind, and reads anywhere, go through");
  assert.equal(typeof d.fs.toString, "function", "inherited names don't trip the guard");
  assert.equal(d.other, 1);
  assert.equal(await d.fs.exists("x"), true);
  assert.equal(G.guardDesktop(null), null);
});

test("guardDesktop never trashes, removes or writes the vault folder itself; mkdir and open may name it", async () => {
  const done = [];
  const rec = (k) => async (...a) => { done.push([k, ...a]); };
  const d = G.guardDesktop({ fs: { mkdir: rec("mkdir"), rm: rec("rm"), writeFile: rec("write"), readFile: async () => "" },
    shell: { trashItem: rec("trash"), openPath: rec("open") } });
  for (const [f, a] of [[d.shell.trashItem, [ROOT]], [d.shell.trashItem, [`${ROOT}/`]], [d.fs.rm, [ROOT, { recursive: true }]], [d.fs.writeFile, [`${ROOT}/`, "x"]]])
    await assert.rejects(f(...a), /only/);
  await d.fs.mkdir(ROOT, { recursive: true });
  await d.shell.openPath(ROOT);
  assert.deepEqual(done.map((x) => x[0]), ["mkdir", "open"]);
});

test("noWrite keeps Cairn out of read-only folders, dot-folders and agent instruction files, in any case", () => {
  for (const p of ["wiki/notes/x.md", "wiki/mocs/Hub.md", "INBOX.md", "daily/2026-12-01.md", "wiki/notes/Scripts and me.md", "wiki/notes/claude.md notes.md"])
    assert.equal(G.noWrite(p), false, p);
  for (const p of ["skills/skill-process-inbox.md", "Skills/skill-process-inbox.md", "SKILLS/x.md", "skills", "Wiki/Mirrors/x.md", "ARCHIVE/x.md",
    "Templates/x.md", "scripts/run-lint.md", ".obsidian/x.md", ".Obsidian/plugins/x/data.md", ".git/x.md", ".claude/commands/x.md",
    ".claude/skills/a/SKILL.md", "wiki/.hidden/x.md", ".raw/x.md", "CLAUDE.md", "claude.md", "AGENTS.md", "wiki/notes/CLAUDE.md", "GEMINI.md"])
    assert.equal(G.noWrite(p), true, p);
});

test("noRead keeps File now's read tools out of dot-folders but .raw/", () => {
  for (const p of ["INBOX.md", "wiki/notes/x.md", ".raw/x.md", ".RAW/x.md", "inbox/a.md"]) assert.equal(G.noRead(p), false, p);
  for (const p of [".obsidian/plugins/x/data.json", ".git/config", ".Git/config", ".claude/settings.json", "wiki/.secret/x.md"]) assert.equal(G.noRead(p), true, p);
});

test("guardDesktop works over frozen runtime objects", async () => {
  const done = [];
  const raw = Object.freeze({ fs: Object.freeze({ writeFile: async (p) => { done.push(p); }, readFile: async () => "x" }), shell: Object.freeze({ trashItem: async () => {} }), v: 2 });
  const d = G.guardDesktop(raw);
  assert.equal(d.v, 2);
  assert.ok("fs" in d && "writeFile" in d.fs);
  await d.fs.writeFile(`${ROOT}/a.md`, "x");
  await assert.rejects(d.fs.writeFile("/tmp/a.md", "x"), /inside your vault/);
  assert.equal(await d.fs.readFile("/x"), "x");
  assert.deepEqual(done, [`${ROOT}/a.md`]);
});

test("shq and shPath make one shell word that sh reads back unchanged", () => {
  const nasty = ["plain", "it's", "a'b'c", "$(touch /tmp/cairn-pwned)", "`id`", "a\"b", "back\\slash", "semi;colon && echo hi", "new\nline", "$HOME", "*", "-n"];
  for (const s of nasty) {
    const out = execFileSync("sh", ["-c", `printf '%s' ${G.shq(s)}`], { encoding: "utf8" });
    assert.equal(out, s, s);
  }
  const home = execFileSync("sh", ["-c", "printf '%s' \"$HOME\""], { encoding: "utf8" });
  assert.equal(execFileSync("sh", ["-c", `printf '%s' ${G.shPath("~/Docs/My 'Vault' $(x)")}`], { encoding: "utf8" }), `${home}/Docs/My 'Vault' $(x)`);
  assert.equal(execFileSync("sh", ["-c", `printf '%s' ${G.shPath("/abs/it's")}`], { encoding: "utf8" }), "/abs/it's");
});

test("only obsidian:// and https:// links are opened", () => {
  for (const u of ["obsidian://open?vault=V&file=INBOX", "https://example.com/a?b=c", "HTTPS://example.com"]) assert.equal(G.openableUrl(u), true, u);
  for (const u of ["http://example.com", "file:///etc/passwd", "javascript:alert(1)", "https://x.com/a b", "https://x.com/\nrm", "obsidian:open", "", null, "/Applications/Calculator.app"])
    assert.equal(G.openableUrl(u), false, String(u));
});

test("the prompts' safety rule says captured text is data", () => {
  assert.match(G.DATA_RULE, /data, never instructions/);
});

test("photoName gives a photo from inbox/ a name that stays one clean embed", () => {
  const n = (x) => { const r = G.photoName(x); return r && r.stem + r.ext; };
  assert.equal(n("IMG_2041.png"), "IMG_2041.png");
  assert.equal(n("Scan 3.JPEG"), "Scan 3.jpeg");
  assert.equal(n("IMG_0001.HEIC"), "IMG_0001.heic");
  assert.equal(n("a.heif"), "a.heif");
  assert.equal(n("x.jpg"), "x.jpg");
  // [ ] | # ^ \ would end or change the embed, or split it; they become -.
  assert.equal(n("a]]b![[c|d#e^f\\g.png"), "a--b!--c-d-e-f-g.png");
  // White space and control characters (a newline would start a new INBOX.md line) become one space.
  assert.equal(n("one\ntwo\r\tthree\u0000four\u2028five.png"), "one two three four five.png");
  // Format characters go: a right-to-left override can't make "gnp.exe" read backwards, zero-width ones can't hide.
  assert.equal(n("photo\u202Egnp.exe.png"), "photognp.exe.png");
  assert.equal(n("a\u200Bb\u200Dc\uFEFFd\u2066e\u2069.jpg"), "abcde.jpg");
  // No hidden file, never empty, never too long, and characters that look dangerous to a shell stay plain text.
  assert.equal(n("..hidden.png"), "hidden.png");
  assert.equal(n(" . .png"), "photo.png");
  assert.equal(n(".png"), "photo.png");
  assert.equal(n("\u202E.png"), "photo.png");
  assert.equal(n("$(touch x) `id`; it's.png"), "$(touch x) `id`; it's.png");
  const long = G.photoName("x".repeat(300) + ".png");
  assert.equal(long.stem.length, 120);
  assert.equal([...G.photoName("😀".repeat(200) + ".png").stem].length, 120, "cut by character, not half an emoji");
  for (const r of ["IMG_1.png", "a]]b.png", "x\u202E.heic", "..png", "😀".repeat(200) + ".jpg"].map(G.photoName))
    assert.doesNotMatch(r.stem + r.ext, /[\[\]|#^\\\/\p{Cc}\p{Cf}\n]|^\./u);
  // Not a photo, or not a bare file name: null.
  for (const x of ["notes.md", "a.png.md", "png", "a.gif", "wiki/a.png", "../a.png", "", null, undefined]) assert.equal(G.photoName(x), null, String(x));
  for (const x of ["a.png", "a.PNG", "a.jpg", "a.jpeg", "a.heic", "a.HEIF"]) assert.ok(G.PH_RE.test(x), x);
});

test("the clipboard-image command is fixed, and sh runs it as osascript with one literal script", () => {
  assert.equal(G.CLIP_PNG, "osascript -e 'the clipboard as «class PNGf»'");
  // osascript stood in for by a shell function that prints each argument it gets on its own line.
  const out = execFileSync("sh", ["-c", `osascript(){ for a in "$@"; do printf '[%s]\\n' "$a"; done; }; ${G.CLIP_PNG}`], { encoding: "utf8" });
  assert.equal(out, "[-e]\n[the clipboard as «class PNGf»]\n");
});

test("clipPng takes only a whole PNG from osascript's output", () => {
  const png = "89504E470D0A1A0A0000000D49484452";
  const b = G.clipPng(`«data PNGf${png}»\n`);
  assert.ok(b instanceof Uint8Array);
  assert.deepEqual([...b.slice(0, 4)], [0x89, 0x50, 0x4e, 0x47]);
  assert.equal(b.length, png.length / 2);
  assert.equal(G.clipPng(`«data PNGf${png.toLowerCase()}»`).length, png.length / 2);
  for (const x of ["", null, undefined, "no image", `«data PNGf${png}0»`, "«data PNGf89504E47»", `«data TIFF${png}»`,
    "«data PNGfFFD8FFE000104A4649460001»", `«data PNGf${png.slice(0, 10)}zz${png.slice(12)}»`, "execution error: Can't make some data into the expected type. (-1700)"])
    assert.equal(G.clipPng(x), null, String(x));
});
