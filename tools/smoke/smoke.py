"""Smoke test: open every view of Cairn on the demo vault (Capture, the inbox hub's tabs, photos in
inbox/, the clipboard image shortcut, the Audit tab's orphan list, Today (its check-in and lists, Next actions and weekly review),
Plan (its overview of charts and one chart), every Map view and lens, every graph lens and 3D, Agent, Search and Ask, ⌥1–8 from any view,
Go to rows in ⌘K, Stats, Settings and Help), do one safe thing in each, and fail on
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
import traceback

from playwright.async_api import async_playwright

try:  # axe-core, bundled in this package; the accessibility step needs it
    import axe_playwright_python
    AXE = os.path.join(os.path.dirname(axe_playwright_python.__file__), "axe.min.js")
except ImportError:
    AXE = None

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

    async def page(self, w=960, h=840, init=None):
        pg = await self.b.new_page(viewport={"width": w, "height": h}, **PAGE)
        if init:  # runs before the page's own scripts, e.g. window.__pin to start the clock on another day
            await pg.add_init_script(init)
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
            # Name the step's line, so a timeout in CI says which wait it was.
            at = next((f" (smoke.py:{f.lineno})" for f in reversed(traceback.extract_tb(e.__traceback__)) if os.path.abspath(f.filename) == os.path.abspath(__file__)), "")
            self.errors.append(f"{name}: {e}{at}")
            print(f"FAIL {name}{at}: {e}")
        finally:
            if pg:
                await pg.close()


# How many sampled pixels of the graph canvas differ from its corner: zero means nothing drew.
INKED = """(()=>{const c=document.getElementById("gC"),x=c.getContext("2d"),d=x.getImageData(0,0,c.width,c.height).data,w=c.width;
 let n=0;const bg=d.slice(0,4).join();for(let y=0;y<c.height;y+=7)for(let i=0;i<w;i+=7){const k=(y*w+i)*4;if(d.slice(k,k+4).join()!==bg)n++}return n})()"""


async def inked(pg, what):
    await pg.wait_for_timeout(600)
    assert await pg.evaluate(INKED) > 20, f"the graph drew nothing in {what}"


# Only violations axe rates serious or critical fail the run; moderate and minor ones are left to judgement.
AXE_RUN = """async () => (await axe.run(document, {resultTypes: ["violations"]})).violations
  .filter(v => v.impact === "serious" || v.impact === "critical")
  .map(v => `${v.id} (${v.impact}): ${v.nodes.slice(0, 3).map(n => n.target.join(" ")).join(", ")}`)"""


async def accessibility(s, pg):
    """axe-core on every view in the dark and light themes: no serious or critical violations (contrast included)."""
    assert AXE, "pip install axe-playwright-python (it carries axe-core) to run the accessibility step"
    # Known and not covered yet (also on main, outside this step's states; see SYNCING): a search list that scrolls
    # (#sList) and a capture box longer than the window (.cm-scroller) fail scrollable-region-focusable, and Tab can
    # leave the Help and Search overlays for the page behind. Add a state here once each is fixed.
    bad = []

    async def check(where):
        if not await pg.evaluate("!!window.axe"):
            await pg.add_script_tag(path=AXE)
        bad.extend(f"{where}: {v}" for v in await pg.evaluate(AXE_RUN))

    for theme in ["dark", "light"]:
        if theme == "light":
            await pg.keyboard.press("Escape")
            await pg.click('button[data-m="capture"]')
            await pg.click("#themeBtn")
            await pg.wait_for_timeout(800)  # past every colour transition (the streak chip's included) before axe reads contrast
            assert await pg.evaluate("document.documentElement.classList.contains('lt')"), "the theme button didn't switch to light"
        await check(f"{theme} capture")
        if theme == "dark":  # two note tabs, each with its close control
            await pg.focus("#t")
            await pg.keyboard.type("x")
            await pg.keyboard.press("Meta+t")
            await pg.wait_for_timeout(300)
            await check(f"{theme} capture with two tabs")
        await pg.evaluate("window.__addPhotos()")  # the Waiting tab with photos waiting for their words
        await pg.click("#browseBtn")
        for v in ["waiting", "needs", "run", "rw", "audit"]:
            await pg.click(f'#ptabs button[data-v="{v}"]')
            await pg.wait_for_timeout(600)
            await check(f"{theme} hub {v}")
        for _ in range(3):
            if await pg.is_hidden("#browse"):
                break
            await pg.keyboard.press("Escape")
            await pg.wait_for_timeout(150)
        # Today: axe checks contrast only on screen, so each card is scrolled into view in turn.
        await pg.click('button[data-m="today"]')
        await pg.wait_for_selector("#tdCheckB .dysheet")
        for card in ["tdCheck", "tdNext", "tdWeek"]:
            await pg.evaluate(f"document.getElementById('{card}').scrollIntoView({{block:'start'}})")
            await pg.wait_for_timeout(300)
            await check(f"{theme} today {card}")
        # Plan: the overview, with Show finished on, then one chart.
        await pg.click('button[data-m="plan"]')
        await pg.wait_for_selector("#plBody .plcard")
        await pg.click("#plBody .plhead button[aria-pressed]")
        await pg.wait_for_function("document.querySelectorAll('#plBody .plcard.fin').length > 0")
        await check(f"{theme} plan overview")
        await pg.click("#plBody .plhead button[aria-pressed]")
        await pg.click("#plBody .plcard >> nth=0")
        await pg.wait_for_selector("#plBody .plc")
        await check(f"{theme} plan one chart")
        await pg.click('button[data-m="map"]')
        await pg.wait_for_selector("#lmBoard .lmreg")
        # The arrows' SVG lies over the Map's text, so axe can't read the colours under it and calls contrast
        # "incomplete". The SVG is transparent and takes no clicks: hide it while checking, so the text is checked.
        await pg.add_style_tag(content=".lmedges{display:none!important}")
        for v in ["regions", "graph", "timeline", "board", "outline"]:
            await pg.click(f'#lmViews button[data-v="{v}"]')
            await pg.wait_for_timeout(500)
            await check(f"{theme} map {v}")
        await pg.click('#lmViews button[data-v="regions"]')
        for lens in ["all", "now", "neglect", "week"]:  # each lens de-emphasises different items
            await pg.click(f'#lmLens button[data-l="{lens}"]')
            await pg.wait_for_timeout(400)
            await check(f"{theme} map lens {lens}")
        await pg.click('#lmViews button[data-v="regions"]')
        await pg.click(".lmreg .lmrh >> nth=0")
        await pg.wait_for_timeout(500)
        await pg.click(".lmchip >> nth=0")
        await pg.wait_for_timeout(500)
        await check(f"{theme} map area and panel")
        await pg.click("#lmCrumb button")
        await pg.click('.lmreg[data-area*="Finance"] .lmchip')  # a panel with blocked tasks
        await pg.wait_for_timeout(500)
        await check(f"{theme} map panel with blocked tasks")
        for m in ["graph", "agent", "stats"]:
            await pg.click(f'button[data-m="{m}"]')
            await pg.wait_for_timeout(1000)
            await check(f"{theme} {m}")
        await pg.wait_for_selector("#sWeek .wstats")
        await pg.evaluate("document.getElementById('sWeek').scrollIntoView({block:'start'})")
        await pg.wait_for_timeout(300)
        await check(f"{theme} stats last 7 days")
        await pg.click('button[data-m="capture"]')
        for btn, where in [("#settingsBtn", "settings"), ("#helpBtn", "help")]:
            await pg.click(btn)
            await pg.wait_for_timeout(400)
            await check(f"{theme} {where}")
            await pg.keyboard.press("Escape")
            await pg.wait_for_timeout(200)
        await pg.click("#searchBtn")
        await pg.keyboard.type("kafka")
        await pg.wait_for_timeout(500)
        await check(f"{theme} search")
        await pg.fill("#sQ", "week")  # Go to rows above the notes
        await pg.wait_for_selector("#sList li.sgo")
        await check(f"{theme} search with go to rows")
        await pg.fill("#sQ", "/img ")  # results with image thumbnails
        await pg.wait_for_selector("#sList .ithumb")
        await check(f"{theme} search /img")
    assert not bad, "accessibility violations:\n  " + "\n  ".join(bad)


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
    """The inbox hub has its five triage tabs, and each draws something."""
    await pg.click("#browseBtn")
    assert await pg.locator("#ptabs button").count() == 5, "the hub should have 5 tabs"
    for v in ["waiting", "needs", "run", "rw", "audit"]:
        await pg.click(f'#ptabs button[data-v="{v}"]')
        await pg.wait_for_timeout(500)
        sel = await pg.get_attribute(f'#ptabs button[data-v="{v}"]', "aria-selected")
        assert sel == "true", f"hub tab {v} didn't open"


async def next_actions(s, pg):
    """Today's Next actions: the due groups, then every task; tick a ready one, then Undo: the note and its hub log are back."""
    await pg.keyboard.press("ControlOrMeta+d")
    await pg.wait_for_selector("#tdNextB .nawhen")
    assert not await pg.locator("#tdNextB .pgroup:not(.nawhen)").count(), "Today's Next actions should show only what's due"
    await pg.click("#tdNextB [data-k=td-all]")
    await pg.wait_for_selector("#tdNextB .pgroup:not(.nawhen)")
    await pg.wait_for_selector("#tdNextB .natask:not(.nablocked) button.tick")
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
    assert await pg.evaluate("document.body.classList.contains('today')"), "the overdue chip didn't open Today"
    groups = await pg.evaluate("""(()=>{const out={};let g=null;for(const e of document.querySelectorAll('#tdNextB .nag, #tdNextB .natask')){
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
    await pg.wait_for_selector("#vstat .vlate", state="attached")  # in Capture's footer, hidden while Today shows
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
    """The weekly review on Today: write daily/YYYY-Www.md, then Undo moves it out."""
    await pg.keyboard.press("ControlOrMeta+d")
    await pg.wait_for_selector("#tdWeek .wrbox[open] .wrstep")
    before = await s.files(pg)
    await pg.click(".wrrow button.primary")
    await pg.wait_for_selector(".wrrow button:text-is('Undo')")
    d = await s.changed(pg, before, "Weekly review")
    assert any("/daily/" in k and "-W" in k for k in d), f"no weekly note written: {d}"
    await pg.click(".wrrow button:text-is('Undo')")
    await s.same(pg, before, "Weekly review, then Undo")


async def photos(s, pg):
    """Photos in inbox/: two Adds clicked together each get their INBOX.md line, and each Undo works. Each photo keeps
    its row, so a double Enter, a double-click on a photo's Add or a double-click on an Undo changes that photo only."""
    await pg.evaluate("window.__addPhotos()")
    await pg.click("#browseBtn")
    await pg.click('#ptabs button[data-v="waiting"]')
    await pg.wait_for_selector("#brwPhotos input >> nth=1")
    before = await s.files(pg)
    inbox = next(k for k in before if k.endswith("/INBOX.md"))
    one, two = "· photo · Smoke test photo one ![[IMG_2041.png]]", "· photo · Smoke test photo two ![[IMG_2042.heic]]"
    where = "Object.keys(window.__files).filter(k=>k.includes('/%s/')&&/IMG_204[12]/.test(k)).map(k=>k.split('/').pop()).sort()"

    async def state():
        text = (await s.files(pg))[inbox]
        return one in text, two in text, await pg.evaluate(where % "wiki/assets"), await pg.locator("#brwPhotos button[data-d]").count()

    async def double_click(sel):
        # The way a hand does it: a click, then the second click of a double-click on the same point.
        b = await pg.locator(sel).bounding_box()
        x, y = b["x"] + b["width"] * 0.6, b["y"] + b["height"] * 0.5
        await pg.mouse.click(x, y)
        await pg.wait_for_timeout(150)
        await pg.mouse.click(x, y, click_count=2)
        await pg.wait_for_timeout(500)

    async def settled():  # past the 600 ms in which a just-drawn button ignores a press
        await pg.wait_for_timeout(700)

    await pg.fill('#brwPhotos input[data-n="IMG_2041.png"]', "Smoke test photo one")
    await pg.fill('#brwPhotos input[data-n="IMG_2042.heic"]', "Smoke test photo two")
    # Both Add buttons in the same tick: they must queue, not write over each other's line.
    await pg.evaluate("document.querySelectorAll('#brwPhotos .phform button').forEach(b=>b.click())")
    await pg.wait_for_function("document.querySelectorAll('#brwPhotos button[data-d]').length===2")
    await s.changed(pg, before, "Two photos added")
    assert await state() == (True, True, ["IMG_2041.png", "IMG_2042.heic"], 2), f"two Adds together: {await state()}"
    await settled()
    for name in ["IMG_2041.png", "IMG_2042.heic"]:
        await pg.click(f'#brwPhotos button[data-d="{name}"]')
        await pg.wait_for_selector(f'#brwPhotos input[data-n="{name}"]')
    await s.same(pg, before, "Two photos added, then both undone")
    assert await pg.evaluate(where % "inbox") == ["IMG_2041.png", "IMG_2042.heic"], "Undo didn't move both photos back"
    assert await pg.input_value('#brwPhotos input[data-n="IMG_2041.png"]') == "Smoke test photo one", "Undo lost the words"

    # Enter twice: the second press lands on the new Undo and must not undo the add.
    await settled()
    await pg.fill('#brwPhotos input[data-n="IMG_2041.png"]', "Smoke test photo one")
    await pg.focus('#brwPhotos input[data-n="IMG_2041.png"]')
    await pg.keyboard.press("Enter")
    await pg.wait_for_selector('#brwPhotos button[data-d="IMG_2041.png"]')
    await pg.keyboard.press("Enter")
    await pg.wait_for_timeout(400)
    assert await state() == (True, False, ["IMG_2041.png"], 1), f"a second Enter undid the photo just added: {await state()}"
    await settled()
    await pg.click('#brwPhotos button[data-d="IMG_2041.png"]')
    await s.same(pg, before, "Photo added with Enter, then Undo")

    # A double-click on the second photo's Add adds that photo only, though the first one's box has words too.
    await settled()
    for name, words in [("IMG_2041.png", "Smoke test photo one"), ("IMG_2042.heic", "Smoke test photo two")]:
        await pg.fill(f'#brwPhotos input[data-n="{name}"]', words)
    await double_click('#brwPhotos .phform:has(input[data-n="IMG_2042.heic"]) button')
    assert await state() == (False, True, ["IMG_2042.heic"], 1), f"a double-click on the second Add: {await state()}"
    # With both added, a double-click on the first Undo undoes that photo only.
    await settled()
    await pg.click('#brwPhotos .phform:has(input[data-n="IMG_2041.png"]) button')
    await pg.wait_for_selector('#brwPhotos button[data-d="IMG_2041.png"]')
    await settled()
    first = await pg.get_attribute("#brwPhotos button[data-d] >> nth=0", "data-d")
    other = "IMG_2042.heic" if first == "IMG_2041.png" else "IMG_2041.png"
    await double_click("#brwPhotos button[data-d] >> nth=0")
    got = await state()
    assert got[2] == [other] and got[3] == 1, f"a double-click on the first Undo ({first}) should undo it only: {got}"
    await settled()
    await pg.click(f'#brwPhotos button[data-d="{other}"]')
    await s.same(pg, before, "Photos added and undone")

    # A redraw while an Add is running, on a slow disk: the photo has left inbox/ but isn't added yet, and its row must
    # stay where it was ("Adding…"), with the other row unmoved.
    await settled()
    rows = "[...document.querySelectorAll('#brwPhotos .phrow')].map(r=>r.dataset.n+'@'+Math.round(r.getBoundingClientRect().y))"
    at = await pg.evaluate(rows)
    await pg.fill('#brwPhotos input[data-n="IMG_2042.heic"]', "Smoke test photo two")
    await pg.evaluate("window.__slowRename={match:'IMG_2042',ms:1500}")
    await pg.click('#brwPhotos .phform:has(input[data-n="IMG_2042.heic"]) button')
    await pg.wait_for_function("!Object.keys(window.__files).some(k=>k.endsWith('/inbox/IMG_2042.heic'))")
    await pg.click('#ptabs button[data-v="needs"]')
    await pg.click('#ptabs button[data-v="waiting"]')
    await pg.wait_for_timeout(300)
    assert await pg.evaluate(rows) == at, f"rows moved during an Add: {at} then {await pg.evaluate(rows)}"
    assert "Adding" in await pg.inner_text('#brwPhotos .phrow[data-n="IMG_2042.heic"]'), "the photo being added lost its row"
    await pg.wait_for_selector('#brwPhotos button[data-d="IMG_2042.heic"]', timeout=5000)
    assert await pg.evaluate(rows) == at, "rows moved after the Add"
    await pg.evaluate("window.__slowRename=null")
    await settled()
    await pg.click('#brwPhotos button[data-d="IMG_2042.heic"]')
    await s.same(pg, before, "Slow Add, then Undo")

    # Two photos with the same name (a phone that always saves image.png): the second is added as image-2.png, focus goes
    # to its own Undo, and Enter there undoes that one only.
    inb = "~/Documents/Obsidian Vault/inbox/"
    drop = f"window.__files['{inb}image.png']=window.__files['{inb}IMG_2041.png'].slice()"

    async def redraw():
        await pg.click('#ptabs button[data-v="needs"]')
        await pg.click('#ptabs button[data-v="waiting"]')

    await settled()
    await pg.evaluate(drop)
    await redraw()
    await pg.fill('#brwPhotos input[data-n="image.png"]', "First image")
    await pg.focus('#brwPhotos input[data-n="image.png"]')
    await pg.keyboard.press("Enter")
    await pg.wait_for_selector('#brwPhotos button[data-d="image.png"]')
    await pg.evaluate(drop)
    await settled()
    await redraw()
    await pg.fill('#brwPhotos input[data-n="image.png"]', "Second image")
    await pg.focus('#brwPhotos input[data-n="image.png"]')
    await pg.keyboard.press("Enter")
    await pg.wait_for_selector('#brwPhotos button[data-d="image-2.png"]')
    await pg.wait_for_timeout(100)
    assert await pg.evaluate("document.activeElement.dataset.d") == "image-2.png", "focus isn't on the second image.png's Undo"
    await settled()
    await pg.keyboard.press("Enter")
    await pg.wait_for_selector('#brwPhotos input[data-n="image.png"]')
    text = (await s.files(pg))[inbox]
    assets = "Object.keys(window.__files).filter(k=>/\\/wiki\\/assets\\/image(-2)?\\.png$/.test(k)).map(k=>k.split('/').pop())"
    assert "· photo · First image ![[image.png]]" in text and "Second image" not in text, "Enter undid the wrong image.png"
    assert await pg.evaluate(assets) == ["image.png"], f"wrong files in wiki/assets: {await pg.evaluate(assets)}"
    assert await pg.locator('#brwPhotos button[data-d="image.png"]').count() == 1, "the first image.png lost its Undo"
    # Clean up: move the second image.png out of inbox/ (as you would in Finder), then undo the first.
    await pg.evaluate(f"delete window.__files['{inb}image.png']")
    await settled()
    await redraw()
    await pg.click('#brwPhotos button[data-d="image.png"]')
    await pg.wait_for_selector('#brwPhotos input[data-n="image.png"]')
    await s.same(pg, before, "Two photos named image.png, then Undo")


async def clip_image(s, pg):
    """⌘⇧I: the clipboard's image (from the stand-in osascript) lands in a new capture, saved to wiki/assets."""
    await pg.click("#t")
    await pg.keyboard.press("ControlOrMeta+Shift+I")
    await pg.wait_for_function("document.getElementById('t').innerText.includes('![[capture-')")


async def check_sheet(s, pg):
    """Today's check-in: every active chart's routines, grouped by chart; its top 3 suggestions come from every active chart;
    tick a routine day in the check sheet, then Undo."""
    await pg.keyboard.press("ControlOrMeta+d")
    await pg.wait_for_selector("#tdCheckB .dysheet button.dyc")
    assert not await pg.locator("#todayView .plc").count(), "Today still shows a chart"
    groups = await pg.evaluate("[...document.querySelectorAll('#tdCheckB .dysheet th.dygrph')].map(x => x.textContent)")
    assert groups == ["Run a 10k", "Speak at a data conference"], f"the check sheet's charts: {groups}"
    assert "Renovate the kitchen" not in await pg.inner_text("#tdCheckB"), "a finished chart reached Today"
    sug = await pg.evaluate("[...document.querySelectorAll('#tdCheckB .dychips[role=group]')].map(x => x.getAttribute('aria-label'))")
    assert "Suggestions from Run a 10k" in sug and "Suggestions from Speak at a data conference" in sug, f"the top 3 suggestions: {sug}"
    before = await s.files(pg)
    await pg.click('.dysheet button.dyc:not(.on):not([aria-disabled="true"]) >> nth=-1')
    await pg.wait_for_selector(".plundo button:text('Undo')")
    await s.changed(pg, before, "Routine tick")
    await pg.click(".plundo button:text('Undo')")
    await s.same(pg, before, "Routine tick, then Undo")


async def plan(s, pg):
    """Plan: ⌥8 opens the overview (a card per active chart, one in focus, Show finished for the rest); arrows and ↵ open a
    chart full size and remember it; space ticks an action, then Undo; Esc goes back to its card, then to Capture; New chart's
    Cancel goes back to the overview."""
    await pg.keyboard.press("Alt+8")
    await pg.wait_for_function(PLAN)
    await pg.wait_for_selector("#plBody .plcard")
    assert await pg.evaluate("document.querySelector('#modeSw button[aria-selected=true]').dataset.m") == "plan"
    assert await pg.locator("#plBody .plcard").count() == 2, "the overview should show the two active charts"
    assert await pg.evaluate("document.activeElement?.classList.contains('plcard')"), "no chart card has the focus"
    await pg.click("#plBody .plhead button[aria-pressed]")
    await pg.wait_for_function("document.querySelectorAll('#plBody .plcard').length === 3")
    await pg.click("#plBody .plhead button[aria-pressed]")
    await pg.wait_for_function("document.querySelectorAll('#plBody .plcard').length === 2")
    await pg.focus("#plBody .plcard >> nth=0")
    await pg.keyboard.press("ArrowRight")
    name = await pg.evaluate("document.activeElement.querySelector('.plcname').textContent")
    await pg.keyboard.press("Enter")
    await pg.wait_for_selector("#plBody .plc")
    assert await pg.locator("#plBody .plc").count() == 81, "the chart didn't draw"
    assert await pg.inner_text("#plBody .pltitle") == name
    assert (await pg.evaluate("localStorage.getItem('cairn.plan')")).endswith(f"/{name}.md"), "cairn.plan isn't the chart opened"
    assert await pg.evaluate("!!document.activeElement?.closest('.plwrap')"), "the grid didn't get the focus"
    before = await s.files(pg)
    await pg.focus("#plBody .plc.act:not(.done):not(.rt):not(.empty):not(.ghost) >> nth=0")
    await pg.keyboard.press(" ")
    await pg.wait_for_selector("#plBody .plundo button:text('Undo')")
    await s.changed(pg, before, "Tick on the chart")
    await pg.click("#plBody .plundo button:text('Undo')")
    await s.same(pg, before, "Chart tick, then Undo")
    await pg.wait_for_function("!!document.activeElement?.closest('.plwrap')")
    await pg.keyboard.press("Escape")
    await pg.wait_for_function("document.activeElement?.classList.contains('plcard') && document.activeElement.querySelector('.plcname').textContent === "
                               + json.dumps(name))
    # ⌥8 again lands on that card, the one opened last.
    await pg.click('button[data-m="capture"]')
    await pg.keyboard.press("Alt+8")
    await pg.wait_for_function("document.activeElement?.querySelector?.('.plcname')?.textContent === " + json.dumps(name))
    await pg.click('#plBody button:text-is("New chart")')
    await pg.wait_for_function("document.activeElement?.matches('#plBody .plnew input[aria-label=Goal]')")
    await pg.click('#plBody .plnew button:text-is("Cancel")')
    await pg.wait_for_function("document.activeElement?.classList.contains('plcard')")
    await pg.keyboard.press("Escape")
    await pg.wait_for_function("!" + PLAN)


# Today's daily note (1 Dec, the pinned day) in the demo vault, and its text.
DAY = "Object.keys(window.__files).find(k => k.endsWith('/daily/2026-12-01.md'))"


async def today_lists(s, pg):
    """Today's Top 3, Next 3 and Also today: the Next up chip, ⌥↑, a pick to a list whose heading is missing (it goes in
    straight after the list above), one item in one list only; each then Undo."""
    day = lambda: pg.evaluate(f"window.__files[{DAY}]")
    undo = "#tdCheckB .plundo button:text('Undo')"
    await pg.keyboard.press("ControlOrMeta+d")
    await pg.wait_for_selector('#tdCheckB .dyitem button.tick[data-k^="n3-"]')
    # A top 3 item is done and the top 3 has room: the first open Next 3 item is offered, not moved.
    chip = '#tdCheckB button.dychip[data-k^="nu-"]'
    assert "Reply to the landlord" in await pg.inner_text(chip), "no Next up chip for the first Next 3 item"
    before = await s.files(pg)
    await pg.click(chip)
    await s.changed(pg, before, "Next up")
    t = await day()
    assert t.index("- [ ] Reply to the landlord") < t.index("## Next 3"), "Next up didn't move the item into the top 3"
    assert "- [x] Unpack and do the laundry" in t, "a done top 3 line went missing"
    await pg.click(undo)
    await s.same(pg, before, "Next up, then Undo")
    # ⌥↑ on an open Also today item moves it to Next 3 and keeps the keyboard on it there.
    await pg.focus('#tdCheckB .dyitem:has-text("Return the library books") button.tick')
    await pg.keyboard.press("Alt+ArrowUp")
    await s.changed(pg, before, "⌥↑")
    await pg.wait_for_function("document.activeElement?.dataset.k?.startsWith('n3-')")
    t = await day()
    assert t.index("## Next 3") < t.index("- [ ] Return the library books") < t.index("## Also today"), "⌥↑ didn't move it to Next 3"
    await pg.click(undo)
    await s.same(pg, before, "⌥↑, then Undo")
    # An item already on a list can't go on another.
    await pg.fill('#tdCheckB input[data-k="at:add"]', "Pick the pricing page copy")
    await pg.press('#tdCheckB input[data-k="at:add"]', "Enter")
    await pg.wait_for_selector("#tdCheckB .plmsg:has-text('already in')")
    await s.same(pg, before, "A pick that's on another list")
    # A note without ## Next 3 and ## Also today: each heading goes in on the first add, after the list above it.
    await pg.evaluate(f"""() => {{ const k = {DAY};
      window.__files[k] = window.__files[k].replace(/## Next 3\\n[\\s\\S]*?(?=## Notes & captures)/, '') }}""")
    await pg.click("#tdRefresh")
    await pg.wait_for_selector('#tdCheckB input[data-k="at:add"]')
    bare = await s.files(pg)
    await pg.fill('#tdCheckB input[data-k="at:add"]', "Buy stamps")
    await pg.press('#tdCheckB input[data-k="at:add"]', "Enter")
    await s.changed(pg, bare, "Also today on a note without the heading")
    await pg.wait_for_selector('#tdCheckB input[data-k="n3:add"]')
    mid = await s.files(pg)
    await pg.fill('#tdCheckB input[data-k="n3:add"]', "Call the bank")
    await pg.press('#tdCheckB input[data-k="n3:add"]', "Enter")
    await s.changed(pg, mid, "Next 3 on a note without the heading")
    t = await day()
    assert t.index("## Top 3 today") < t.index("## Next 3\n\n- [ ] Call the bank") < t.index("## Also today\n\n- [ ] Buy stamps") < t.index("## Notes & captures"), \
        f"the new headings aren't in order after the top 3: {t}"
    await pg.click(undo)
    await s.same(pg, mid, "Next 3 add, then Undo")
    await pg.click(undo)
    await s.same(pg, bare, "Also today add, then Undo")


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
    await pg.click('.lmn[aria-label*="Budget for the 10k"]')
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


HUB_OPEN = "!document.getElementById('browse').hidden"
HUB_TAB = "document.querySelector('#ptabs [aria-selected=true]')?.dataset.v"
# A ⌥digit as a Mac sends it: the key is the character the layout types there (# for ⌥3 on a UK Mac).
MAC_ALT = """k => { const e = new KeyboardEvent("keydown", {key: k[0], code: "Digit" + k[1], altKey: true, bubbles: true, cancelable: true});
  document.activeElement.dispatchEvent(e); return e.defaultPrevented }"""


TODAY = "document.body.classList.contains('today')"
PLAN = "document.body.classList.contains('plan')"


async def hub_keys(s, pg):
    """⌥1 ⌥2 ⌥4–6 open the hub at a tab from any view and switch tabs in it; ⌥3 and ⌥7 open Today at Next actions and the
    weekly review, ⌥8 opens Plan; none takes a key a text box would type."""
    await pg.evaluate("document.activeElement.blur()")
    await pg.keyboard.press("Alt+8")
    await pg.wait_for_function(PLAN)
    await pg.wait_for_function("document.activeElement?.classList.contains('plcard')")
    await pg.keyboard.press("Alt+3")
    await pg.wait_for_function("document.activeElement?.id === 'tdNextH'")
    # As a Mac sends them (the key is the character the layout types): taken, since these views leave no text box focused.
    for mode, key, ch, where in [("graph", "7", "¶", "today:tdWeek"), ("map", "2", "™", "needs"), ("stats", "4", "¢", "run")]:
        await pg.click(f'button[data-m="{mode}"]')
        await pg.wait_for_timeout(600)
        assert await pg.evaluate(MAC_ALT, [ch, key]), f"⌥{key} as a Mac sends it wasn't taken in {mode}"
        if where.startswith("today:"):
            await pg.wait_for_function(TODAY)
            await pg.wait_for_function(f"document.getElementById('{where[6:]}').contains(document.activeElement)")
            assert await pg.is_hidden("#browse")
            continue
        await pg.wait_for_function(HUB_OPEN)
        assert await pg.evaluate(HUB_TAB) == where, f"⌥{key} from {mode} didn't open {where}"
        for _ in range(3):  # Escape steps back out of a tab's own state first
            if await pg.is_hidden("#browse"):
                break
            await pg.keyboard.press("Escape")
            await pg.wait_for_timeout(150)
    # In a text box, a ⌥digit that types a character there is left to type: the capture box, search and the agent.
    await pg.click('button[data-m="capture"]')
    await pg.click("#t")
    assert not await pg.evaluate(MAC_ALT, ["#", "3"]), "⌥3 (# on a UK Mac) was taken from the capture box"
    assert not await pg.evaluate(MAC_ALT, ["•", "8"]), "⌥8 (• on a US Mac) was taken from the capture box"
    assert await pg.is_hidden("#browse") and not await pg.evaluate(TODAY), "a ⌥digit that types left the capture box"
    await pg.click("#searchBtn")
    assert not await pg.evaluate(MAC_ALT, ["[", "5"]), "⌥5 ([ on a German Mac) was taken from search"
    await pg.keyboard.press("Escape")
    await pg.click('button[data-m="agent"]')
    await pg.click("#aIn")
    assert not await pg.evaluate(MAC_ALT, ["€", "2"]), "⌥2 (€ on a UK Mac) was taken from the agent box"
    assert await pg.is_hidden("#browse"), "a ⌥digit that types opened the hub"
    # Where ⌥ with a digit types nothing (Windows, Linux), it's the shortcut in a text box too, and the box is unchanged.
    await pg.click('button[data-m="capture"]')
    await pg.click("#t")
    before = await pg.inner_text("#t")
    await pg.keyboard.press("Alt+5")
    await pg.wait_for_function(HUB_OPEN)
    assert await pg.evaluate(HUB_TAB) == "rw", "⌥5 from the capture box didn't open Read and Watch"
    assert await pg.inner_text("#t") == before, "⌥5 typed into the capture box"
    # In the hub's own filter box the keys switch tabs, as they always did, even as a Mac sends them; ⌥8 leaves for Plan.
    await pg.keyboard.press("Alt+1")
    await pg.wait_for_function(HUB_TAB + " === 'waiting'")
    await pg.focus("#brwQ")
    assert await pg.evaluate(MAC_ALT, ["¡", "1"]) and await pg.evaluate(MAC_ALT, ["™", "2"]), "⌥2 in the hub's filter box didn't switch tabs"
    assert await pg.evaluate(HUB_TAB) == "needs"
    await pg.click('#ptabs button[data-v="waiting"]')
    await pg.focus("#brwQ")
    assert await pg.evaluate(MAC_ALT, ["•", "8"]), "⌥8 in the hub's filter box wasn't taken"
    await pg.wait_for_function(PLAN)
    assert await pg.is_hidden("#browse"), "⌥8 left the hub open over Plan"
    assert not await pg.input_value("#brwQ"), "⌥ typed into the hub's filter box"


async def today(s, pg):
    """Today: ⌘D opens it from a view and closes it again; its three cards draw; the weekly review card opens itself until the
    week's review is written, and on a Sunday or Monday; Stats has Last 7 days; ⌘D from mini mode leaves it and opens Today."""
    await pg.click('button[data-m="graph"]')
    await pg.wait_for_timeout(500)
    await pg.keyboard.press("ControlOrMeta+d")
    await pg.wait_for_function(TODAY)
    await pg.wait_for_selector("#tdCheckB .dysheet")
    assert await pg.evaluate("document.querySelector('#modeSw button[aria-selected=true]').dataset.m") == "today"
    assert [x for x in await pg.evaluate("[...document.querySelectorAll('#modeSw button')].map(b=>b.dataset.m)")] == \
        ["capture", "today", "plan", "map", "agent", "graph", "stats"], "the top bar's order"
    assert await pg.locator("#tdCheckB .dybox .dyseg button").count() == 3, "no check-in"
    assert not await pg.locator("#todayView .plc").count(), "Today still shows a chart"
    # ⌘K's All next actions while Today shows draws every task at once, and the toggle goes back to what's due.
    assert not await pg.locator("#tdNextB .pgroup:not(.nawhen)").count()
    await pg.keyboard.press("ControlOrMeta+k")
    await pg.fill("#sQ", "go to all next actions")
    await pg.wait_for_timeout(400)
    await pg.keyboard.press("Enter")
    await pg.wait_for_selector("#tdNextB .pgroup:not(.nawhen)")
    await pg.wait_for_function("document.getElementById('tdNextH').contains(document.activeElement) || document.activeElement?.id === 'tdNextH'")
    # ⌥3 is what's due again, and so is Today after leaving it with every task showing.
    await pg.keyboard.press("Alt+3")
    await pg.wait_for_function("!document.querySelector('#tdNextB .pgroup:not(.nawhen)')")
    await pg.click("#tdNextB [data-k=td-all]")
    await pg.wait_for_selector("#tdNextB .pgroup:not(.nawhen)")
    await pg.wait_for_function("document.activeElement?.dataset?.k === 'td-all'")
    await pg.keyboard.press("Escape")
    await pg.wait_for_function("!" + TODAY)
    await pg.keyboard.press("ControlOrMeta+d")
    await pg.wait_for_selector("#tdNextB .nawhen")
    assert not await pg.locator("#tdNextB .pgroup:not(.nawhen)").count(), "every task still showed after leaving Today"
    # Not written yet (1 Dec is a Tuesday): the review card is open.
    assert await pg.evaluate("document.querySelector('#tdWeek details.wrbox').open"), "the review card should be open while unwritten"
    week = (await pg.inner_text("#tdWeek .wrbox .phead")).split(":")[0]
    await pg.keyboard.press("ControlOrMeta+d")
    await pg.wait_for_function("!" + TODAY)
    # Written already, on a Tuesday: closed.
    await pg.evaluate(f"""() => {{ const k = Object.keys(window.__files).find(x => x.endsWith('/INBOX.md'));
      window.__files[k.slice(0, -8) + 'daily/{week}.md'] = '# Weekly review {week}\\n' }}""")
    await pg.keyboard.press("ControlOrMeta+d")
    await pg.wait_for_selector("#tdWeek details.wrbox .wrrow", state="attached")
    assert not await pg.evaluate("document.querySelector('#tdWeek details.wrbox').open"), "a written review's card should stay closed on a Tuesday"
    # Stats has the 7-day log.
    await pg.click('button[data-m="stats"]')
    await pg.wait_for_selector("#sWeek .wstats")
    assert "Last 7 days" in await pg.inner_text("#statsView")
    # On a Monday (30 Nov) the card opens itself even with that week's review written.
    pg2 = await s.page(init="window.__pin=[2026,10,30,9,0]")
    try:
        await pg2.evaluate(f"""() => {{ const k = Object.keys(window.__files).find(x => x.endsWith('/INBOX.md'));
          window.__files[k.slice(0, -8) + 'daily/{week}.md'] = '# Weekly review {week}\\n' }}""")
        await pg2.keyboard.press("ControlOrMeta+d")
        await pg2.wait_for_selector("#tdWeek details.wrbox .wrrow", state="attached")
        assert week in await pg2.inner_text("#tdWeek .wrbox .phead"), "Monday should review the same week"
        assert await pg2.evaluate("document.querySelector('#tdWeek details.wrbox').open"), "the review card didn't open itself on a Monday"
    finally:
        await pg2.close()
    # Closing the hub over Today keeps the keyboard on Today, and Escape there goes back to Capture.
    await pg.click('button[data-m="today"]')
    await pg.wait_for_selector("#tdCheckB .dysheet")
    await pg.keyboard.press("ControlOrMeta+e")
    await pg.wait_for_function(HUB_OPEN)
    await pg.keyboard.press("ControlOrMeta+e")
    await pg.wait_for_selector("#browse", state="hidden")
    assert await pg.evaluate("document.getElementById('todayView').contains(document.activeElement)"), "focus left Today with the hub"
    # A held Escape's repeats, and Escape while the File now screen shows, leave Today where it is.
    esc = """r => document.activeElement.dispatchEvent(new KeyboardEvent('keydown', {key: 'Escape', repeat: r, bubbles: true, cancelable: true}))"""
    await pg.evaluate(esc, True)
    await pg.wait_for_timeout(200)
    assert await pg.evaluate(TODAY), "a repeated Escape left Today"
    await pg.evaluate("document.getElementById('filing').hidden = false")
    await pg.evaluate(esc, False)
    await pg.evaluate("document.getElementById('filing').hidden = true")
    await pg.wait_for_timeout(200)
    assert await pg.evaluate(TODAY), "Escape over the File now screen left Today"
    await pg.evaluate("document.activeElement.blur()")  # Escape works even with focus on the page itself, as after a redraw
    await pg.keyboard.press("Escape")
    await pg.wait_for_function("!" + TODAY)
    # Holding Escape on Today goes back to Capture once: its repeats then reach the capture box, which mustn't hide the window.
    await pg.evaluate("async () => { const d = await claude.use('desktop'); window.__hides = 0; d.window.hide = async () => { window.__hides++ } }")
    await pg.keyboard.press("ControlOrMeta+d")
    await pg.wait_for_selector("#tdCheckB .dysheet")
    for _ in range(4):
        await pg.keyboard.down("Escape")
    await pg.keyboard.up("Escape")
    await pg.wait_for_function("!" + TODAY)
    assert await pg.evaluate("window.__hides") == 0, "holding Escape on Today hid the window"
    # With no Harada chart, Today's check sheet points to Plan, and Plan offers the new-goal box: focused when ⌥8 opens
    # it, but not on a redraw.
    await pg.evaluate("""() => { for (const k of Object.keys(window.__files)) if (typeof window.__files[k] === 'string')
      window.__files[k] = window.__files[k].replace(/^harada: true$/m, 'harada: false') }""")
    await pg.wait_for_timeout(1600)  # past the index's 1.5 s reuse window
    await pg.keyboard.press("ControlOrMeta+d")
    await pg.wait_for_function("document.querySelector('#tdCheckB .dysheet .dynote')?.textContent.includes('Plan')")
    await pg.keyboard.press("Alt+8")
    await pg.wait_for_function("document.activeElement?.matches('#plBody .plnew input[aria-label=Goal]')")
    await pg.click("#plRefresh")
    await pg.wait_for_selector('#plBody .plnew input[aria-label="Goal"]')
    await pg.wait_for_timeout(300)
    assert not await pg.evaluate("!!document.activeElement?.closest('.plnew')"), "a redraw moved focus into the new-goal box"
    await pg.click('button[data-m="capture"]')
    # Mini mode: ⌘D leaves it (the real window reloads), and Today opens when the page comes back.
    await pg.evaluate("(() => { const c = JSON.parse(localStorage.getItem('cfg') || '{}'); c.mini = true; localStorage.setItem('cfg', JSON.stringify(c)) })()")
    await pg.reload()
    await pg.wait_for_function("document.body.classList.contains('mini')")
    await pg.wait_for_timeout(1000)
    await pg.keyboard.press("ControlOrMeta+d")
    await pg.wait_for_function("!JSON.parse(localStorage.getItem('cfg')).mini && localStorage.getItem('cairn.openToday') === 'top'")
    await pg.reload()
    await pg.wait_for_function(TODAY)
    await pg.wait_for_selector("#tdCheckB .dysheet")
    assert await pg.evaluate("localStorage.getItem('cairn.openToday')") is None
    # ⌘K's Plan from mini mode leaves it too, and Plan opens after the reload.
    await pg.evaluate("(() => { const c = JSON.parse(localStorage.getItem('cfg') || '{}'); c.mini = true; localStorage.setItem('cfg', JSON.stringify(c)) })()")
    await pg.reload()
    await pg.wait_for_function("document.body.classList.contains('mini')")
    await pg.wait_for_timeout(1000)
    await pg.keyboard.press("ControlOrMeta+k")
    await pg.fill("#sQ", "go to plan")
    await pg.wait_for_timeout(400)
    await pg.keyboard.press("Enter")
    await pg.wait_for_function("localStorage.getItem('cairn.openToday') === '@plan'")
    await pg.reload()
    await pg.wait_for_function(PLAN)
    # The same from mini mode with ⌘K's "All next actions": Today opens on every task, not only what's due.
    await pg.evaluate("(() => { const c = JSON.parse(localStorage.getItem('cfg') || '{}'); c.mini = true; localStorage.setItem('cfg', JSON.stringify(c)) })()")
    await pg.reload()
    await pg.wait_for_function("document.body.classList.contains('mini')")
    await pg.wait_for_timeout(1000)
    await pg.keyboard.press("ControlOrMeta+k")
    await pg.fill("#sQ", "go to all next actions")
    await pg.wait_for_timeout(400)
    await pg.keyboard.press("Enter")
    await pg.wait_for_function("localStorage.getItem('cairn.openToday') === 'all'")
    await pg.reload()
    await pg.wait_for_function(TODAY)
    await pg.wait_for_selector("#tdNextB .pgroup:not(.nawhen)")
    # On a Mac only ⌘D opens Today: Ctrl-D is left to the text box (it deletes the character after the cursor).
    pg3 = await s.page(init="Object.defineProperty(navigator, 'platform', {get: () => 'MacIntel'});"
                             "Object.defineProperty(navigator, 'userAgentData', {get: () => ({platform: 'macOS'})})")
    try:
        await pg3.click("#t")
        await pg3.keyboard.type("ab")
        await pg3.keyboard.press("ArrowLeft")
        await pg3.evaluate("""() => document.activeElement.dispatchEvent(new KeyboardEvent('keydown', {key: 'd', code: 'KeyD', ctrlKey: true, bubbles: true, cancelable: true}))""")
        await pg3.wait_for_timeout(300)
        assert not await pg3.evaluate(TODAY), "Ctrl-D on a Mac opened Today"
        assert (await pg3.inner_text("#t")).strip() == "a", "Ctrl-D on a Mac didn't delete the character after the cursor"
        await pg3.evaluate("""() => document.activeElement.dispatchEvent(new KeyboardEvent('keydown', {key: 'd', code: 'KeyD', metaKey: true, bubbles: true, cancelable: true}))""")
        await pg3.wait_for_function(TODAY)
    finally:
        await pg3.close()


async def go_to(s, pg):
    """⌘K: Go to rows for views and tabs above the notes, ↵ opens one, arrows run on into the notes; filters and Ask unchanged."""
    async def search(q):
        if await pg.is_hidden("#search"):
            await pg.click("#searchBtn")
        await pg.fill("#sQ", q)
        await pg.wait_for_timeout(300)

    first = "document.querySelector('#sList li')"
    # Fold the check-in first, so the Go to row has to open it, and it opens it without changing that saved choice.
    await pg.keyboard.press("ControlOrMeta+d")
    await pg.wait_for_selector(".dybox[open] > summary")
    await pg.click(".dybox > summary")
    await pg.wait_for_function("localStorage.getItem('cairn.planToday') === '0'")
    await pg.click('button[data-m="capture"]')
    for q, check, what in [
        ("today", TODAY + " && document.querySelector('.dybox')?.open && localStorage.getItem('cairn.planToday') === '0'"
         " && !!document.activeElement?.closest('.dyseg')", "Today with the check-in open and the energy buttons focused"),
        ("plan", PLAN + " && document.activeElement?.classList.contains('plcard')", "Plan's overview with a chart in focus"),
        ("kanban", "document.querySelector('#lmViews button[data-v=board]')?.getAttribute('aria-pressed') === 'true'", "the Map's Board"),
        ("weekly review", TODAY + " && document.getElementById('tdWeek').contains(document.activeElement)", "the weekly review"),
        ("go to stats", "document.body.classList.contains('stats')", "Stats"),
        ("settings", "document.getElementById('dlg').open", "Settings"),
    ]:
        await search(q)
        assert await pg.evaluate(first + "?.classList.contains('sgo')"), f"no Go to row for '{q}'"
        await pg.keyboard.press("Enter")
        await pg.wait_for_function(check)
        assert await pg.is_hidden("#search"), f"search stayed open after going to {what}"
        for _ in range(3):
            if await pg.is_hidden("#browse") and not await pg.evaluate("document.getElementById('dlg').open"):
                break
            await pg.keyboard.press("Escape")
            await pg.wait_for_timeout(150)
        await pg.click('button[data-m="capture"]')
    # From over the hub, a Go to row for another view closes the hub.
    await pg.click("#browseBtn")
    await pg.keyboard.press("ControlOrMeta+k")
    await pg.fill("#sQ", "graph")
    await pg.wait_for_timeout(300)
    await pg.keyboard.press("Enter")
    await pg.wait_for_function("document.body.classList.contains('graph')")
    assert await pg.is_hidden("#browse"), "Go to Graph left the hub open over it"
    await pg.click('button[data-m="capture"]')
    # A word that only starts a place's name lists the row but leaves ↵ on the top note, as before Go to rows.
    await search("wee")
    assert await pg.locator("#sList li.sgo").count(), "'wee' should list the This week rows"
    assert await pg.evaluate("!document.querySelector('#sList [aria-selected=true]').classList.contains('sgo')"), \
        "a partial word took ↵ from the top note"
    await pg.click('#sChips button:text-is("Goal")')  # a filter on and off again is still the same note search
    await pg.click('#sChips button:text-is("Goal")')
    await pg.wait_for_timeout(300)
    assert await pg.locator("#sList li.sgo").count(), "the Go to rows didn't come back after the chip"
    assert await pg.evaluate("!document.querySelector('#sList [aria-selected=true]').classList.contains('sgo')"), \
        "toggling a chip moved ↵ to a Go to row"
    # A Map view or lens is an everyday word: its row shows, but only "go to …" takes ↵ from the notes.
    await search("now")
    assert await pg.locator("#sList li.sgo").count() and await pg.evaluate(
        "!document.querySelector('#sList [aria-selected=true]').classList.contains('sgo')"), "'now' took ↵ from the notes"
    await search("go to now")
    assert await pg.evaluate(first + "?.getAttribute('aria-selected') === 'true'"), "'go to now' didn't pick the Now lens"
    # Reopened while the index is read again: ↵ waits for the list instead of failing (opens the top note, as before).
    await search("kafka")
    await pg.wait_for_function("document.querySelector('#sList li strong')?.textContent.startsWith('Kafka')")
    await pg.keyboard.press("Escape")
    await pg.wait_for_timeout(1700)  # past the index's 1.5 s reuse window
    await pg.evaluate("""async () => { const d = await claude.use("desktop"), rd = d.fs.readdir;
      d.fs.readdir = async (...a) => { await new Promise(r => setTimeout(r, 150)); return rd.apply(d.fs, a) } }""")
    await pg.keyboard.press("ControlOrMeta+k")
    await pg.keyboard.press("Enter")
    await pg.wait_for_function("[...document.querySelectorAll('#tabs .tab')].some(x => x.textContent.includes('Kafka'))")
    # "open …" names a place (questions → Needs you), but a note titled that way keeps ↵.
    await pg.evaluate("""() => { const k = Object.keys(window.__files).find(x => x.endsWith('/INBOX.md'));
      window.__files[k.slice(0, -8) + 'wiki/notes/Open questions.md'] = '# Open questions\\n\\nWhat to ask at the meetup.\\n';
      window.__files[k.slice(0, -8) + 'wiki/notes/Mornings.md'] = '# Mornings\\n\\nWhich routines stick.\\n' }""")
    await pg.keyboard.press("Escape")
    await pg.wait_for_timeout(1600)  # past the index's 1.5 s reuse window
    await search("open questions")
    await pg.wait_for_function("[...document.querySelectorAll('#sList li strong')].some(x => x.textContent === 'Open questions')")
    assert await pg.locator("#sList li.sgo").count(), "'open questions' should list Go to Needs you"
    assert await pg.evaluate("document.querySelector('#sList [aria-selected=true] strong')?.textContent === 'Open questions'"), \
        "'open …' took ↵ from a note titled that way"
    await search("routines")  # another word for Today, but an everyday one: it lists the row and leaves ↵ on the note
    await pg.wait_for_function("[...document.querySelectorAll('#sList li strong')].some(x => x.textContent === 'Mornings')")
    assert await pg.locator("#sList li.sgo").count(), "'routines' should list Today"
    assert await pg.evaluate("!document.querySelector('#sList [aria-selected=true]').classList.contains('sgo')"), "'routines' took ↵ from the notes"
    # The arrows run from the Go to rows into the notes, and the box points a screen reader at the row it's on.
    await search("week")
    n = await pg.locator("#sList li.sgo").count()
    assert n and await pg.locator("#sList li:not(.sgo)").count(), "'week' should list Go to rows and notes"
    for _ in range(n + 2):  # up to the first Go to row (the top note is highlighted for a plain word)
        if await pg.get_attribute("#sOpt0", "aria-selected") == "true":
            break
        await pg.keyboard.press("ArrowUp")
    for _ in range(n):
        await pg.keyboard.press("ArrowDown")
    assert await pg.evaluate("!document.querySelector('#sList [aria-selected=true]').classList.contains('sgo')"), "↓ didn't reach the notes"
    assert await pg.evaluate("document.getElementById('sQ').getAttribute('aria-activedescendant') === document.querySelector('#sList [aria-selected=true]').id")
    assert "open note" in await pg.inner_text("#sFoot")
    await pg.keyboard.press("ArrowUp")
    assert "go there" in await pg.inner_text("#sFoot"), "the footer doesn't say ↵ goes there on a Go to row"
    # Filters show no Go to rows, and Ask answers rather than going anywhere.
    for q in ["type:goal", "/img", "in:mocs", "modified:7d"]:
        await search(q)
        assert not await pg.locator("#sList li.sgo").count(), f"Go to rows showed for the filter {q}"
    await pg.click('#smode button[data-v="ask"]')
    await pg.fill("#sQ", "today")
    await pg.keyboard.press("Enter")
    await pg.wait_for_function("document.getElementById('askOut').innerText.length > 0")
    assert await pg.is_hidden("#browse"), "↵ in Ask went to a view"
    assert await pg.get_attribute("#sQ", "aria-expanded") == "false"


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
            for name, fn in [("capture", capture), ("inbox hub tabs", hub), ("next actions", next_actions), ("due dates", due_dates), ("photos in inbox", photos), ("clipboard image", clip_image), ("orphans", orphans),
                             ("weekly review", weekly_review),
                             ("today's check sheet", check_sheet), ("today's lists", today_lists), ("plan", plan), ("life map", life_map), ("map edits and board", map_edits),
                             ("graph", graph), ("agent", agent),
                             ("search and ask", search_and_ask), ("hub keys from anywhere", hub_keys), ("today", today), ("go to from search", go_to),
                             ("stats", stats), ("accessibility", accessibility),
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
