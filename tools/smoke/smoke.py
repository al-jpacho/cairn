"""Smoke test: open every view of Cairn on the demo vault (Capture, the inbox hub's tabs, Next
actions, Recent changes, the Audit tab's orphan list, the weekly review, Plan with Today, every Map view and lens, every graph lens and 3D, Agent, Search and Ask,
Stats, Settings and Help), do one safe thing in each, and fail on
any console error or uncaught exception.

usage: python3 tools/smoke/smoke.py   Chrome from CAIRN_CHROME, else /usr/bin/google-chrome, else
                                      Playwright's own Chromium. CAIRN_APP tests another copy of
                                      the app instead of app/index.html.

It builds the same test page as the screenshots (tools/screenshots/build_test_page.py with
fake-vault.js), so the vault is made up, the Claude APIs are stand-ins and the clock is pinned to
1 Dec 2026 23:30. Each step that writes checks the vault changed, presses Undo and checks every file
is back as it was. Nothing touches a real vault, Claude or Todoist.
"""
import asyncio
import json
import os
import subprocess
import sys
import tempfile
import time

from playwright.async_api import async_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
SHOTS = os.path.join(REPO, "tools", "screenshots")
ARGS = ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--hide-scrollbars"]
PAGE = dict(timezone_id="Europe/London", locale="en-US")
# Text files only: the demo images are Uint8Arrays and never change.
FILES = 'JSON.stringify(Object.fromEntries(Object.entries(window.__files).filter(([k,v])=>typeof v==="string")))'


def chrome():
    c = os.environ.get("CAIRN_CHROME", "/usr/bin/google-chrome")
    return c if os.path.exists(c) else None


def build(out):
    subprocess.run([sys.executable, "-I", os.path.join(SHOTS, "build_test_page.py"),
                    os.environ.get("CAIRN_APP", os.path.join(REPO, "app/index.html")),
                    os.path.join(SHOTS, "empty.js"), out], check=True)
    t = open(out).read()
    assert "intro:true," in t, "can't turn off the opening animation: intro:true, isn't in the app any more"
    open(out, "w").write(t.replace("intro:true,", "intro:false,", 1))


class Smoke:
    def __init__(self, browser, url):
        self.b, self.url, self.errors, self.passed = browser, url, [], []

    async def page(self, w=960, h=840):
        pg = await self.b.new_page(viewport={"width": w, "height": h}, **PAGE)
        name = self.step
        pg.on("pageerror", lambda e: self.errors.append(f"{name}: uncaught {e}"))
        pg.on("console", lambda m: m.type == "error" and self.errors.append(f"{name}: console {m.text}"))
        # Nothing leaves the machine: the web fonts (the only outside request) get an empty answer,
        # so a run gives the same result offline or when the font service is down.
        await pg.route(lambda u: not u.startswith(("file:", "data:", "blob:")),
                       lambda r: r.fulfill(status=200, body="", content_type="text/css"))
        await pg.goto(self.url)
        await pg.wait_for_function("window.claude && document.querySelector('#t')")
        await pg.wait_for_timeout(1500)
        return pg

    async def files(self, pg):
        return json.loads(await pg.evaluate(FILES))

    async def diff(self, pg, before, want_change):
        # Writes are async: wait up to 5 s for the vault to settle into the expected state.
        for _ in range(50):
            after = await self.files(pg)
            d = sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k))
            if bool(d) == want_change:
                break
            await pg.wait_for_timeout(100)
        return d

    async def changed(self, pg, before, what):
        d = await self.diff(pg, before, True)
        assert d, f"{what}: nothing in the vault changed"
        return d

    async def same(self, pg, before, what):
        d = await self.diff(pg, before, False)
        assert not d, f"{what}: Undo left these files changed: {d}"

    async def run(self, name, fn):
        self.step = name
        t0 = time.time()
        n, pg = len(self.errors), None
        try:
            pg = await self.page()
            await fn(pg)
            await pg.wait_for_timeout(300)
            if len(self.errors) > n:
                print(f"FAIL {name}: " + "; ".join(e.split(": ", 1)[1] for e in self.errors[n:]))
                return
            self.passed.append(name)
            print(f"ok   {name} ({time.time() - t0:.1f}s)")
        except Exception as e:
            self.errors.append(f"{name}: {e}")
            print(f"FAIL {name}: {e}")
        finally:
            if pg:
                await pg.close()


# How many sampled pixels of the graph canvas differ from its corner: zero means nothing drew.
INKED = """(()=>{const c=document.getElementById("gC"),x=c.getContext("2d"),d=x.getImageData(0,0,c.width,c.height).data,w=c.width;
 let n=0;const bg=d.slice(0,4).join();for(let y=0;y<c.height;y+=7)for(let i=0;i<w;i+=7){const k=(y*w+i)*4;if(d.slice(k,k+4).join()!==bg)n++}return n})()"""


async def inked(pg, what):
    await pg.wait_for_timeout(600)
    assert await pg.evaluate(INKED) > 20, f"the graph drew nothing in {what}"


async def capture(s, pg):
    """Type, undo with the keyboard; then save a line to INBOX.md and take it back with Undo."""
    await pg.click("#t")
    await pg.keyboard.type("Smoke test capture", delay=2)
    assert "Smoke test capture" in await pg.inner_text("#t")
    for _ in range(4):
        await pg.keyboard.press("ControlOrMeta+z")
    assert "Smoke test" not in await pg.inner_text("#t"), "⌘Z didn't undo typing"
    before = await s.files(pg)
    await pg.keyboard.type("Smoke test line", delay=2)
    await pg.click("#saveBtn")
    await pg.wait_for_selector("#undo:not([hidden])")
    assert "INBOX.md" in " ".join(await s.changed(pg, before, "Save"))
    await pg.click("#undo")
    await s.same(pg, before, "Save, then Undo")


async def hub(s, pg):
    """Every inbox hub tab draws something."""
    await pg.click("#browseBtn")
    for v in ["waiting", "needs", "next", "plan", "run", "rw", "audit", "week"]:
        await pg.click(f'#ptabs button[data-v="{v}"]')
        await pg.wait_for_timeout(500)
        sel = await pg.get_attribute(f'#ptabs button[data-v="{v}"]', "aria-selected")
        assert sel == "true", f"hub tab {v} didn't open"


async def next_actions(s, pg):
    """Tick a ready task, then Undo: the note and its hub log are back as they were."""
    await pg.click("#browseBtn")
    await pg.click('#ptabs button[data-v="next"]')
    await pg.wait_for_selector(".natask:not(.nablocked) button.tick")
    before = await s.files(pg)
    await pg.click(".natask:not(.nablocked) button.tick >> nth=0")
    await pg.wait_for_selector(".natask.pgone button:text('Undo')")
    await s.changed(pg, before, "Tick in Next actions")
    await pg.click(".natask.pgone button:text('Undo')")
    await s.same(pg, before, "Next actions tick, then Undo")


async def due_dates(s, pg):
    """Dated tasks: the overdue chip opens Next actions' date groups, each task in its group; a tick in Next actions or
    on the Map clears the chip, and Undo brings it back."""
    await pg.wait_for_selector("#vstat .vlate")
    await pg.click("#vstat .vlate")
    await pg.wait_for_selector(".nawhen")
    groups = await pg.evaluate("""(()=>{const out={};let g=null;for(const e of document.querySelectorAll('#pane .nag, #pane .natask')){
      if(e.classList.contains('nag'))g=e.classList.contains('nawhen')?e.firstChild.textContent.replace(/^[▾▸] 📅 /,''):null;
      else if(g)(out[g]=out[g]||[]).push(e.querySelector('.ptext').textContent)}return out})()""")
    for g, task in [("Overdue", "Draft the usage-based tiers"), ("Today", "Pick the pricing page copy"),
                    ("This week", "Submit to three CFPs")]:
        assert any(task in x for x in groups.get(g, [])), f"{task!r} isn't under {g}: {groups}"
    before = await s.files(pg)
    await pg.click(".nawhen + .nanote + .natask button.tick")
    await pg.wait_for_selector(".natask.pgone button:text('Undo')")
    await pg.wait_for_function("!document.querySelector('#vstat .vlate')")
    await pg.click(".natask.pgone button:text('Undo')")
    await s.same(pg, before, "Overdue tick, then Undo")
    await pg.wait_for_selector("#vstat .vlate")
    # The same from the Map: the chip follows a tick made outside Next actions.
    for _ in range(3):
        if await pg.is_hidden("#browse"):
            break
        await pg.keyboard.press("Escape")
        await pg.wait_for_timeout(150)
    await pg.click('button[data-m="map"]')
    await pg.wait_for_selector("#lmBoard .lmreg")
    await pg.click('#lmViews button[data-v="timeline"]')
    await pg.click('#lmBoard .lmtask:has-text("Draft the usage-based tiers")')
    await pg.click(".lmrow button.tick:not([disabled])")
    await pg.wait_for_selector(".lmrow.pgone button:text('Undo')")
    await pg.wait_for_function("!document.querySelector('#vstat .vlate')", timeout=8000)
    await pg.click(".lmrow.pgone button:text('Undo')")
    await s.same(pg, before, "Map tick of the overdue task, then Undo")
    await pg.wait_for_selector("#vstat .vlate", state="attached", timeout=8000)
    # A task added on the Map with a past date counts too (a write through lmEdit, not naSetLine).
    n0 = await pg.evaluate("parseInt(document.querySelector('#vstat .vlate').textContent)")
    await pg.click('#lmViews button[data-v="regions"]')
    await pg.click('.lmreg[data-area*="Finance"] .lmchip')
    await pg.fill(".lmadd input:not([type=date])", "Smoke overdue task")
    await pg.fill(".lmadd input[type=date]", "2026-11-02")
    await pg.click(".lmadd button[type=submit]")
    await pg.wait_for_function(f"parseInt(document.querySelector('#vstat .vlate')?.textContent)==={n0 + 1}", timeout=8000)


async def orphans(s, pg):
    """Audit's notes nothing links to: link one from a suggested note, then Undo both writes."""
    await pg.click("#browseBtn")
    await pg.click('#ptabs button[data-v="audit"]')
    await pg.wait_for_selector(".orrow .rchip")
    before = await s.files(pg)
    await pg.click(".orrow .rchip >> nth=0")
    await pg.wait_for_selector(".orrow button:text-is('Undo')")
    d = await s.changed(pg, before, "Orphan link")
    assert any(k.endswith("wiki/log.md") for k in d), "the orphan link wasn't logged"
    await pg.click(".orrow button:text-is('Undo')")
    await s.same(pg, before, "Orphan link, then Undo")


async def weekly_review(s, pg):
    """This week's weekly review: write daily/YYYY-Www.md, then Undo moves it out."""
    await pg.click("#browseBtn")
    await pg.click('#ptabs button[data-v="week"]')
    await pg.wait_for_selector(".wrbox .wrstep")
    before = await s.files(pg)
    await pg.click(".wrrow button.primary")
    await pg.wait_for_selector(".wrrow button:text-is('Undo')")
    d = await s.changed(pg, before, "Weekly review")
    assert any("/daily/" in k and "-W" in k for k in d), f"no weekly note written: {d}"
    await pg.click(".wrrow button:text-is('Undo')")
    await s.same(pg, before, "Weekly review, then Undo")


async def recent_changes(s, pg):
    """Recent changes (⌥9): a save and a tick show up; a changed file blocks Undo; undo both and every file is back."""
    before = await s.files(pg)
    await pg.click("#t")
    await pg.keyboard.type("Smoke test recent change", delay=2)
    await pg.click("#saveBtn")
    await pg.wait_for_selector("#undo:not([hidden])")
    await pg.click("#browseBtn")
    await pg.click('#ptabs button[data-v="next"]')
    await pg.click(".natask:not(.nablocked) button.tick >> nth=0")
    await pg.wait_for_selector(".natask.pgone button:text('Undo')")
    await pg.click('#ptabs button[data-v="changes"]')
    await pg.wait_for_selector(".rcrow")
    assert await pg.locator(".rcrow").count() >= 2, "Recent changes doesn't list the save and the tick"
    # Take the saved line out behind Cairn's back (as filing would): its row must stop offering Undo.
    inbox = await pg.evaluate('Object.keys(window.__files).find(k=>k.endsWith("/INBOX.md"))')
    held = await pg.evaluate("k=>{const v=window.__files[k];window.__files[k]=v.split('\\n').filter(l=>!l.includes('Smoke test recent change')).join('\\n');return v}", inbox)
    await pg.click('#ptabs button[data-v="changes"]')
    await pg.wait_for_selector(".rcrow .rcno")
    await pg.evaluate("([k,v])=>{window.__files[k]=v}", [inbox, held])
    await pg.click('#ptabs button[data-v="changes"]')
    await pg.wait_for_function("!document.querySelector('.rcrow .rcno')")
    for _ in range(2):
        await pg.click(".rcrow button:text-is('Undo') >> nth=0")
        await pg.wait_for_timeout(400)
    await s.same(pg, before, "Recent changes, both undone")


async def recent_guards(s, pg):
    """Recent changes never undoes over newer text: a saved note that changed since can't be trashed, and two
    orphan links in a row can each still be undone from the list."""
    before = await s.files(pg)
    await pg.click("#t")
    await pg.keyboard.type("Smoke note for undo\nsecond line", delay=2)
    await pg.click("#saveBtn")
    await pg.wait_for_selector("#undo:not([hidden])")
    note = await pg.evaluate('Object.keys(window.__files).find(k=>/\\/inbox\\/.*smoke-note-for-undo/.test(k))')
    assert note, "the note wasn't saved to inbox/"
    await pg.evaluate("k=>{window.__files[k]+='edited in Obsidian\\n'}", note)
    await pg.click("#browseBtn")
    await pg.click('#ptabs button[data-v="changes"]')
    await pg.wait_for_selector(".rcrow .rcno")
    await pg.keyboard.press("Escape")
    await pg.click("#undo")
    await pg.wait_for_timeout(400)
    assert note in await pg.evaluate("Object.keys(window.__files)"), "Undo trashed a note that changed since it was saved"
    await pg.evaluate("k=>{delete window.__files[k]}", note)
    before = await s.files(pg)
    await pg.click("#browseBtn")
    await pg.click('#ptabs button[data-v="audit"]')
    await pg.wait_for_selector(".orrow .rchip")
    await pg.click(".orrow .rchip >> nth=0")
    await pg.wait_for_selector(".orrow button:text-is('Undo')")
    await pg.click(".orrow .rchip >> nth=0")
    await pg.wait_for_function("document.querySelectorAll('.orrow button').length>=2&&[...document.querySelectorAll('.orrow button')].filter(b=>b.textContent==='Undo').length>=2")
    await pg.click('#ptabs button[data-v="changes"]')
    await pg.wait_for_selector(".rcrow")
    assert not await pg.locator(".rcrow:nth-child(-n+4) .rcno").count(), "a second orphan link blocked the first one's Undo"
    for _ in range(2):
        await pg.click(".rcrow button:text-is('Undo') >> nth=0")
        await pg.wait_for_timeout(400)
    await s.same(pg, before, "Two orphan links, both undone from Recent changes")


async def recent_views(s, pg):
    """Recent changes with File now and Plan: a run whose file changed after the list was drawn is refused (nothing is
    overwritten), and after a Plan tick is undone from the list, Plan's own Undo still undoes the tick before it."""
    before = await s.files(pg)
    await pg.keyboard.press("Control+Shift+F")
    await pg.wait_for_selector("#agentView button:text-is('Undo')", timeout=20000)
    await pg.wait_for_function("!document.body.classList.contains('busy')", timeout=20000)
    await pg.wait_for_timeout(1000)
    await pg.keyboard.press("Escape")
    changed = [k for k in await s.diff(pg, before, True) if k.endswith(".md") and not k.endswith("INBOX.md") and k in before]
    assert changed, "File now changed no note"
    await pg.click("#browseBtn")
    await pg.click('#ptabs button[data-v="changes"]')
    await pg.wait_for_selector(".rcrow:has(.rcview:text-is('File now')) button:text-is('Undo')")
    await pg.evaluate("k=>{window.__files[k]+='\\nedited in Obsidian after the run\\n'}", changed[0])
    await pg.click(".rcrow:has(.rcview:text-is('File now')) button:text-is('Undo')")
    await pg.wait_for_timeout(800)
    await pg.wait_for_selector(".rcrow:has(.rcview:text-is('File now')) .nawait")
    assert "edited in Obsidian after the run" in await pg.evaluate("k=>window.__files[k]", changed[0]), \
        "Undo of the run overwrote a note changed after the list was drawn"
    # Plan: two routine ticks, the newer undone from the list, then Plan's Undo takes back the older one.
    await pg.click('#ptabs button[data-v="plan"]')
    await pg.wait_for_selector(".dysheet button.dyc")
    base = await s.files(pg)
    for _ in range(2):
        await pg.click('.dysheet button.dyc:not(.on):not([aria-disabled="true"]) >> nth=-1')
        await pg.wait_for_selector(".plundo button:text('Undo')")
        await pg.wait_for_timeout(400)
    await pg.click('#ptabs button[data-v="changes"]')
    await pg.click(".rcrow button:text-is('Undo') >> nth=0")
    await pg.wait_for_timeout(500)
    await pg.click('#ptabs button[data-v="plan"]')
    await pg.wait_for_selector(".plundo button:text('Undo')")
    await pg.click(".plundo button:text('Undo')")
    await s.same(pg, base, "Two Plan ticks: the newer undone from Recent changes, the older from Plan")


async def plan(s, pg):
    """Plan with Today: tick a routine day in the check sheet, then Undo."""
    await pg.click("#browseBtn")
    await pg.click('#ptabs button[data-v="plan"]')
    await pg.wait_for_selector(".dysheet button.dyc")
    assert await pg.locator(".plc").count() >= 81, "the Harada chart didn't draw"
    before = await s.files(pg)
    await pg.click('.dysheet button.dyc:not(.on):not([aria-disabled="true"]) >> nth=-1')
    await pg.wait_for_selector(".plundo button:text('Undo')")
    await s.changed(pg, before, "Routine tick")
    await pg.click(".plundo button:text('Undo')")
    await s.same(pg, before, "Routine tick, then Undo")


async def life_map(s, pg):
    """Every Map view and lens draws; tick a task from an area's panel, then Undo."""
    await pg.click('button[data-m="map"]')
    await pg.wait_for_selector("#lmBoard .lmreg")
    if await pg.is_visible("#lmKeyBtn"):
        await pg.click("#lmKeyBtn")
    for v in ["graph", "timeline", "board", "outline", "regions"]:
        await pg.click(f'#lmViews button[data-v="{v}"]')
        await pg.wait_for_timeout(400)
        assert (await pg.inner_text("#lmBoard")).strip(), f"Map view {v} is empty"
        if v == "timeline":
            assert await pg.locator("#lmBoard .lmtask .lmdue").count(), "the Timeline shows no task dates"
    for k in "12345":
        await pg.focus("#lmBoard")
        await pg.keyboard.press(k)
        await pg.wait_for_timeout(250)
    await pg.keyboard.press("1")
    await pg.wait_for_timeout(300)
    await pg.click('.lmreg[data-area*="Finance"] .lmchip')
    await pg.wait_for_selector(".lmrow button.tick:not([disabled])")
    before = await s.files(pg)
    await pg.click(".lmrow button.tick:not([disabled]) >> nth=0")
    await pg.wait_for_selector(".lmrow.pgone button:text('Undo')")
    await s.changed(pg, before, "Tick on the Map")
    await pg.click(".lmrow.pgone button:text('Undo')")
    await s.same(pg, before, "Map tick, then Undo")


async def map_edits(s, pg):
    """Edit a task in place on the Map, move one on the Board, add one from the Board; each then Undo."""
    await pg.click('button[data-m="map"]')
    await pg.wait_for_selector("#lmBoard .lmreg")
    if await pg.is_visible("#lmKeyBtn"):
        await pg.click("#lmKeyBtn")
    await pg.click('.lmreg[data-area*="Finance"] .lmrh')
    await pg.click('.lmn[aria-label^="Task: Budget for the 10k"]')
    before = await s.files(pg)
    await pg.keyboard.press("e")
    await pg.fill("#lmSide form.lmedit input:not([type=date])", "Budget for the 10k race entry and kit")
    await pg.keyboard.press("Enter")
    await pg.wait_for_selector("#lmUndo button")
    await s.changed(pg, before, "Task edit on the Map")
    await pg.click("#lmUndo button")
    await pg.wait_for_timeout(600)
    await s.same(pg, before, "Task edit, then Undo")
    await pg.click('#lmViews button[data-v="board"]')
    await pg.wait_for_selector(".lmbcard select")
    await pg.select_option('.lmbcard:has-text("Budget for the 10k") select', "prog")
    await pg.wait_for_selector("#lmUndo button")
    await s.changed(pg, before, "Status change on the Board")
    await pg.click("#lmUndo button")
    await pg.wait_for_timeout(600)
    await s.same(pg, before, "Board status change, then Undo")
    await pg.click('.lmbcol[data-to="ready"] .lmbadd')
    await pg.fill("form.lmbform input:not([type=date])", "Smoke test task")
    await pg.keyboard.press("Enter")
    await pg.wait_for_selector('.lmbcard:has-text("Smoke test task")')
    await s.changed(pg, before, "Add from the Board")
    await pg.click("#lmUndo button")
    await pg.wait_for_timeout(600)
    await s.same(pg, before, "Board add, then Undo")


async def graph(s, pg):
    """The knowledge graph draws in every lens, including Path between notes, and in 3D."""
    await pg.click('button[data-m="graph"]')
    await pg.wait_for_timeout(1200)
    await inked(pg, "All notes")
    for v in ["local", "clusters", "bridges", "needs", "timeline", "tags", "path", "all"]:
        await pg.select_option("#gView", v)
        await inked(pg, v)
    await pg.click("#gC", position={"x": 5, "y": 5})
    await pg.keyboard.press("3")
    await pg.wait_for_timeout(800)
    await inked(pg, "3D")


async def agent(s, pg):
    """Agent: ask for a write on the stand-in Claude, Approve it, then Undo it from its card."""
    await pg.click('button[data-m="agent"]')
    await pg.fill("#aIn", "Add a line about consumer lag to my Kafka note")
    before = await s.files(pg)
    await pg.keyboard.press("Enter")
    await pg.wait_for_selector("#agentView button:text-is('Approve')")
    await pg.click("#agentView button:text-is('Approve')")
    await pg.wait_for_selector("#agentView button:text-is('Undo')")
    await s.changed(pg, before, "Approved agent write")
    # Recent changes lists the approved write too.
    await pg.click("#browseBtn")
    await pg.click('#ptabs button[data-v="changes"]')
    await pg.wait_for_function("[...document.querySelectorAll('.rcrow .rcview')].some(x=>x.textContent==='Agent')")
    for _ in range(3):
        if await pg.evaluate("document.getElementById('browse').hidden"):
            break
        await pg.keyboard.press("Escape")
        await pg.wait_for_timeout(200)
    await pg.click("#agentView button:text-is('Undo')")
    await pg.wait_for_selector("#agentView .acstate:text-is('Undone')")
    await s.same(pg, before, "Agent write, then Undo")


async def search_and_ask(s, pg):
    """Vault search finds a note; Ask answers from the stand-in Claude with its sources."""
    await pg.click("#searchBtn")
    await pg.keyboard.type("kafka", delay=10)
    await pg.wait_for_function("document.body.innerText.includes('Kafka Basics')")
    # Filters: typed, then a chip toggled off again.
    await pg.fill("#sQ", "type:goal")
    await pg.wait_for_function("[...document.querySelectorAll('#sList li strong')].some(x=>x.textContent==='Run a 10k')")
    await pg.fill("#sQ", "/img")
    await pg.wait_for_function("[...document.querySelectorAll('#sList li strong')].some(x=>x.textContent==='Lisbon trip')")
    await pg.click('#sChips button:text-is("Images")')
    assert "/img" not in await pg.input_value("#sQ"), "the Images chip didn't toggle /img off"
    # Enter straight after typing opens the new words' top result, never one listed for the old words.
    await pg.fill("#sQ", "kafka")
    await pg.wait_for_function("document.querySelector('#sList li strong')?.textContent.startsWith('Kafka')")
    await pg.fill("#sQ", "type:daily")
    await pg.keyboard.press("Enter")
    await pg.wait_for_function("document.body.innerText.includes('Rest day after the flight.')")  # 2026-12-01, newest daily
    assert "Kafka" not in await pg.inner_text("#tabs"), "Enter opened a result listed for the previous words"
    await pg.click("#searchBtn")
    await pg.click('#smode button[data-v="ask"]')
    await pg.fill("#sQ", "What do my notes say about CDC?")
    await pg.keyboard.press("Enter")
    await pg.wait_for_function("document.getElementById('askOut').innerText.includes('Change Data Capture')")


async def settings_and_help(s, pg):
    """Settings and Help open, show their contents, and close with Escape."""
    await pg.click("#settingsBtn")
    await pg.wait_for_selector("#vault", state="visible")
    assert await pg.input_value("#vault"), "Settings shows no vault path"
    await pg.keyboard.press("Escape")
    await pg.wait_for_timeout(300)
    await pg.click("#helpBtn")
    await pg.wait_for_selector("#help:not([hidden])")
    assert (await pg.inner_text("#helpGrid")).strip(), "Help is empty"
    await pg.keyboard.press("Escape")
    await pg.wait_for_selector("#help", state="hidden")


async def stats(s, pg):
    await pg.click('button[data-m="stats"]')
    await pg.wait_for_timeout(1200)
    await pg.wait_for_selector("#sTiles .tile")
    assert await pg.locator("#sTiles .tile").count() >= 3, "Stats shows no headline numbers"


async def main():
    with tempfile.TemporaryDirectory() as d:
        out = os.path.join(d, "test.html")
        build(out)
        async with async_playwright() as p:
            c = chrome()
            b = await p.chromium.launch(executable_path=c, args=ARGS) if c else await p.chromium.launch(args=ARGS)
            s = Smoke(b, "file://" + out)
            t0 = time.time()
            for name, fn in [("capture", capture), ("inbox hub tabs", hub), ("next actions", next_actions), ("recent changes", recent_changes), ("recent changes guards", recent_guards), ("recent changes with views", recent_views), ("due dates", due_dates), ("orphans", orphans),
                             ("weekly review", weekly_review),
                             ("plan and today", plan), ("life map", life_map), ("map edits and board", map_edits),
                             ("graph", graph), ("agent", agent),
                             ("search and ask", search_and_ask), ("stats", stats),
                             ("settings and help", settings_and_help)]:
                await s.run(name, lambda pg, fn=fn: fn(s, pg))
            await b.close()
    print(f"\n{len(s.passed)} passed in {time.time() - t0:.1f}s")
    if s.errors:
        print("\nProblems:")
        for e in s.errors:
            print("  -", e)
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
