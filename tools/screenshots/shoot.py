import os
HERE=os.path.dirname(os.path.abspath(__file__))
REPO=os.path.dirname(os.path.dirname(HERE))
OUT_DIR=os.path.join(REPO,"docs/images/screens/")
import asyncio, subprocess, sys
from playwright.async_api import async_playwright
OUT=OUT_DIR
def build(intro=False):
    subprocess.run(["python3","-I",os.path.join(HERE,"build_test_page.py"),os.path.join(REPO,"app/index.html"),os.path.join(HERE,"empty.js"),os.path.join(HERE,"test.html")],check=True)
    if not intro:
        t=open(os.path.join(HERE,"test.html")).read().replace("intro:true,","intro:false,");open(os.path.join(HERE,"test.html"),"w").write(t)
ARGS=["--use-angle=swiftshader","--enable-unsafe-swiftshader","--hide-scrollbars"]
CHROME=os.environ.get("CAIRN_CHROME","/usr/bin/google-chrome")
# fake-vault.js pins the clock to 1 Dec 2026 23:30 local; fix the zone and locale too so
# day boundaries and date formats match on every machine.
PAGE=dict(timezone_id="Europe/London",locale="en-US")
async def fresh(b,w=960,h=640,scheme="dark"):
    pg=await b.new_page(viewport={"width":w,"height":h},device_scale_factor=2,color_scheme=scheme,**PAGE)
    pg.on("pageerror",lambda e:print("ERR",e))
    await pg.goto("file://"+os.path.join(HERE,"test.html")); await pg.wait_for_timeout(2500)
    return pg
async def snap(pg,name,wait=600):
    await pg.wait_for_timeout(wait); await pg.screenshot(path=OUT+name+".png"); print("shot",name)
async def main():
    build()
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME,args=ARGS)
        pg=await fresh(b)
        await snap(pg,"01-capture")
        await pg.click("#t"); await pg.keyboard.type("Try usage-based pricing for Lighthouse, tiers by seats\n/",delay=5)
        await snap(pg,"02-slash-menu")
        await pg.keyboard.press("Escape")
        await pg.fill("#t","Flight to Lisbon, 28 Nov, TP1351 #travel ![[lisbon-flight.png]]\nSeat 14C, booking ref on the card\n- [ ] Print the boarding pass")
        await snap(pg,"29-capture-image",2000)
        await pg.fill("#t","")
        await pg.click("#browseBtn")
        for i,v in enumerate(["waiting","needs","run","rw","audit"]):
            if v=="waiting":
                # Photos dropped into inbox/ wait at the top of Waiting for their words (only in this shot). A focus event
                # makes the app count them, as it does when you come back to the window.
                await pg.evaluate("window.__addPhotos();window.dispatchEvent(new Event('focus'))"); await pg.click('#ptabs button[data-v="needs"]'); await pg.wait_for_timeout(300)
            await pg.click(f'#ptabs button[data-v="{v}"]'); await snap(pg,f"03-hub-{i+1}-{v}",900)
            if v=="waiting": await pg.evaluate("for(const k of Object.keys(window.__files))if(/inbox\\/IMG_/.test(k))delete window.__files[k];window.dispatchEvent(new Event('focus'))")
        await pg.keyboard.press("Escape"); await pg.wait_for_timeout(300)
        # Today's Next actions: what's overdue, due today and this week (⌥3 scrolls there).
        await pg.keyboard.press("ControlOrMeta+d"); await pg.wait_for_selector("#tdCheckB .dysheet"); await pg.keyboard.press("Alt+3"); await snap(pg,"26-next-actions",900)
        # Edit on a Next actions row: its words and due date, changed in place.
        await pg.click('#tdNextB button[aria-label^="Edit: "] >> nth=0'); await pg.wait_for_timeout(300)
        await snap(pg,"42-next-actions-edit",400)
        await pg.keyboard.press("Escape"); await pg.wait_for_timeout(300)
        # Notes nothing links to (the Audit tab's last section): link one from a related note, so its row shows Undo.
        await pg.close(); pg=await fresh(b,960,1300)
        await pg.click("#browseBtn"); await pg.click('#ptabs button[data-v="audit"]'); await pg.wait_for_timeout(1200)
        await pg.click('.orrow[data-t="Networking"] .rchip >> nth=0'); await pg.wait_for_timeout(900)
        await pg.evaluate('document.querySelector(".orsec").scrollIntoView()'); await snap(pg,"47-audit-orphans",400)
        # Today, wide (two columns) and narrow (one).
        await pg.close(); pg=await fresh(b,1440,900)
        await pg.keyboard.press("ControlOrMeta+d"); await pg.wait_for_selector("#tdCheckB .dysheet"); await pg.wait_for_selector("#streakChip:not([hidden])"); await pg.mouse.move(2,890); await snap(pg,"51-today",600)
        await pg.close(); pg=await fresh(b,900,900)
        await pg.keyboard.press("ControlOrMeta+d"); await pg.wait_for_selector("#tdCheckB .dysheet"); await pg.wait_for_selector("#streakChip:not([hidden])"); await pg.mouse.move(2,890); await snap(pg,"52-today-narrow",600)
        # The weekly review on Today, written to daily/2026-W48.md (last week, on the pinned Tue 1 Dec).
        await pg.close(); pg=await fresh(b,960,1360)
        await pg.keyboard.press("ControlOrMeta+d"); await pg.wait_for_selector("#tdWeek .wrbox[open] .wrrow button.primary")
        await pg.click("#tdWeek .wrrow button.primary"); await pg.wait_for_selector("#tdWeek .wrrow button:text-is('Undo')")
        await pg.evaluate('document.getElementById("tdWeek").scrollIntoView({block:"start"})'); await snap(pg,"48-weekly-review",900)
        # What got filed in the last 7 days, now on Stats.
        await pg.close(); pg=await fresh(b,960,900)
        await pg.click('button[data-m="stats"]'); await pg.wait_for_selector("#sWeek .wstats")
        await pg.evaluate('document.getElementById("sWeek").closest(".sbox").scrollIntoView({block:"start"})'); await snap(pg,"53-stats-last-7-days",600)
        await pg.close(); pg=await fresh(b,960,900)
        await pg.keyboard.press("ControlOrMeta+d"); await pg.wait_for_selector("#tdCheckB .dysheet"); await pg.wait_for_selector("#streakChip:not([hidden])")
        await snap(pg,"33-today-check-in",600)
        el=await pg.query_selector(".dysheet"); await el.screenshot(path=OUT+"34-today-routines.png"); print("shot 34-today-routines")
        # Plan: the overview of active charts (⌥8), then one chart full size.
        await pg.keyboard.press("Alt+8"); await pg.wait_for_selector("#plBody .plcard"); await snap(pg,"54-plan-overview",500)
        await pg.click('.plcard:has-text("Speak at a data conference")'); await pg.wait_for_selector("#plBody .plc"); await snap(pg,"30-plan-chart",300)
        await pg.click("#plFill"); await pg.wait_for_timeout(900)
        await pg.click('.plc.ghost >> text="Rehearse the demo with the wifi off"'); await snap(pg,"31-plan-fill-blanks",500)
        await pg.keyboard.press("Escape")
        await pg.click(".plform summary"); await pg.evaluate('document.querySelector(".plform").scrollIntoView({block:"start"})'); await snap(pg,"32-plan-goal-form",500)
        # Renaming a routine offers to move its old ticks to the new name.
        await pg.close(); pg=await fresh(b,960,900)
        await pg.keyboard.press("ControlOrMeta+d"); await pg.wait_for_selector("#tdCheckB .dysheet"); await pg.keyboard.press("Alt+8")
        await pg.click('.plcard:has-text("Speak at a data conference")'); await pg.wait_for_selector("#plBody .plc")
        await pg.click('.plc >> text="Practise out loud for ten minutes"'); await pg.fill(".pled textarea","Practise out loud for fifteen minutes")
        await pg.keyboard.press("Enter"); await snap(pg,"36-plan-rename-ticks",1200)
        await pg.close(); pg=await fresh(b)
        # No note for today yet: the footer nudges for the morning check-in.
        await pg.evaluate('delete window.__files["~/Documents/Obsidian Vault/daily/2026-12-01.md"];window.dispatchEvent(new Event("focus"))')
        await snap(pg,"35-today-nudge",900)
        await pg.close(); pg=await fresh(b,960,840)
        # File now's report: the chart's routines handed to Todoist, and their completions ticked in the daily notes.
        await pg.keyboard.press("Control+Shift+F"); await pg.wait_for_timeout(12000); await snap(pg,"37-file-now-routines",300)
        # A completion it can't place is listed once; one seen before is counted, and Show again lists it again.
        el=await pg.query_selector(".aquiet"); await el.screenshot(path=OUT+"45-file-now-unmatched-once.png"); print("shot 45-file-now-unmatched-once")
        await pg.click(".aquiet button"); await pg.wait_for_timeout(500)
        el=await pg.query_selector(".aquiet"); await el.screenshot(path=OUT+"46-file-now-show-again.png"); print("shot 46-file-now-show-again")
        await pg.close(); pg=await fresh(b)
        await pg.click("#searchBtn"); await pg.keyboard.type("kafka",delay=20); await snap(pg,"04-search",900)
        # Filters: a word plus the Goal chip and Last 30 days.
        await pg.click('#sChips button:text-is("Goal")'); await pg.select_option('#sChips select[aria-label="Modified"]',"30"); await snap(pg,"49-search-filters",700)
        # Go to rows: places in the app above the notes that match.
        await pg.click('#sChips button:text-is("Goal")'); await pg.select_option('#sChips select[aria-label="Modified"]',"")
        await pg.fill("#sQ","plan"); await snap(pg,"50-search-go-to",700)
        await pg.fill("#sQ","kafka"); await pg.wait_for_timeout(300)
        await pg.click('#smode button[data-v="ask"]'); await pg.fill("#sQ",""); await pg.keyboard.type("What do my notes say about CDC?",delay=5); await pg.keyboard.press("Enter")
        await snap(pg,"05-ask",2000)
        await pg.close(); pg=await fresh(b)
        await pg.click("#searchBtn"); await pg.click('#smode button[data-v="ask"]'); await pg.keyboard.type("What are my flight details?",delay=5); await pg.keyboard.press("Enter")
        await snap(pg,"27-ask-image",2000)
        await pg.click("#askOut .ithumb >> nth=-1"); await snap(pg,"28-image-lightbox",900)
        await pg.keyboard.press("Escape")
        await pg.close(); pg=await fresh(b)
        await pg.click('button[data-m="agent"]'); await pg.wait_for_timeout(500); await snap(pg,"06-agent-start")
        await pg.fill("#aIn","Add a line about consumer lag to my Kafka note"); await pg.keyboard.press("Enter")
        await snap(pg,"07-agent-approve",2500)
        await pg.close(); pg=await fresh(b,960,840)
        await pg.click('button[data-m="graph"]'); await snap(pg,"08-graph",4000)
        for v in ["clusters","tags","timeline"]:
            await pg.select_option("#gView",v); await snap(pg,f"09-graph-{v}",3000)
        await pg.select_option("#gView","all"); await pg.wait_for_timeout(800)
        await pg.click("#gC",position={"x":5,"y":5}); await pg.keyboard.press("3"); await snap(pg,"10-graph-3d",4000)
        await pg.close(); pg=await fresh(b,960,840)
        await pg.click('button[data-m="stats"]'); await snap(pg,"11-stats",2500)
        await pg.close(); pg=await fresh(b,960,840)
        await pg.click('button[data-m="map"]'); await pg.wait_for_timeout(900)
        await snap(pg,"20-life-map-key",300); await pg.click("#lmKeyBtn")
        for k,name in [("2","16-life-map-now"),("4","18-life-map-neglected"),("5","19-life-map-week")]:
            await pg.focus("#lmBoard"); await pg.keyboard.press(k); await snap(pg,name,700)
        await pg.click('.lmreg[data-area*="Finance"] .lmrh'); await pg.keyboard.press("3")
        await pg.select_option("#lmGoal",label="Build a three-month emergency fund · Finance"); await snap(pg,"17-life-map-path",900)
        await pg.click("#lmCrumb button"); await pg.focus("#lmBoard"); await pg.keyboard.press("1")
        for v,name in [("graph","21-life-map-graph"),("timeline","22-life-map-timeline"),("board","23-life-map-board"),("outline","24-life-map-outline")]:
            await pg.click(f'#lmViews button[data-v="{v}"]'); await snap(pg,name,700)
        await pg.click('#lmViews button[data-v="regions"]'); await pg.click('.lmreg[data-area*="Finance"] .lmchip'); await snap(pg,"25-life-map-edit",600)
        # A task's words and due date, edited in place from its panel (E), every other mark on the line kept.
        await pg.click('.lmreg[data-area*="Finance"] .lmrh'); await pg.wait_for_timeout(500)
        await pg.click('.lmn[aria-label^="Set up the monthly direct debit"]'); await pg.keyboard.press("e")
        await pg.fill("#lmSide form.lmedit input[type=date]","2026-12-05")
        await pg.fill("#lmSide form.lmedit input:not([type=date])","Set up the direct debit for payday")
        await snap(pg,"38-life-map-task-edit",400)
        # Edit here opens the note in a capture tab; the note then changes on disk, and Save asks what to keep.
        await pg.keyboard.press("Escape"); await pg.click('#lmSide button >> text="Edit here"'); await pg.wait_for_timeout(500)
        await pg.evaluate('const k="~/Documents/Obsidian Vault/wiki/notes/Clear the credit card.md";window.__files[k]=window.__files[k].replace("- [ ] Cancel the old card","- [ ] Cancel the old card and shred it")')
        await pg.keyboard.press("ArrowDown"); await pg.keyboard.press("End"); await pg.keyboard.press("Enter"); await pg.keyboard.type("Ring the bank to close the account",delay=5)
        await pg.click("#saveBtn"); await snap(pg,"39-save-conflict",500)
        # The Board as a kanban board: a status menu on each card, + Add task, and a card dragged over Blocked, which refuses it.
        await pg.close(); pg=await fresh(b,960,840)
        await pg.click('button[data-m="map"]'); await pg.wait_for_timeout(900); await pg.click("#lmKeyBtn"); await pg.focus("#lmBoard"); await pg.keyboard.press("1")
        await pg.click('.lmreg[data-area*="Finance"] .lmrh'); await pg.wait_for_timeout(400); await pg.click('#lmViews button[data-v="board"]'); await pg.wait_for_timeout(400)
        await pg.click('.lmbcol[data-to="ready"] .lmbadd'); await pg.fill("form.lmbform input:not([type=date])","Compare three savings rates"); await pg.fill("form.lmbform input[type=date]","2026-12-12")
        await snap(pg,"40-life-map-board-add",400)
        await pg.keyboard.press("Escape"); await pg.wait_for_timeout(200)
        c=await pg.locator('.lmbcard:has-text("Budget for the 10k")').bounding_box(); await pg.mouse.move(c["x"]+20,c["y"]+10); await pg.mouse.down(); await pg.mouse.move(c["x"]+80,c["y"]+40,steps=5)
        z=await pg.locator('.lmbcol[data-to="blocked"]').bounding_box(); await pg.mouse.move(z["x"]+z["width"]/2,z["y"]+60,steps=8); await snap(pg,"41-life-map-board-drag",300); await pg.mouse.up()
        await pg.close(); pg=await fresh(b)
        await pg.click("#settingsBtn"); await snap(pg,"12-settings")
        # Your wording: the personal parts of the prompts live in Settings, not in the app file.
        await pg.click("#wording summary"); await pg.fill("#rulesAgent","Write in British English. Keep replies to three lines.")
        await pg.fill("#rulesFile","Anything about the house goes under Home & Admin.")
        await pg.evaluate('document.getElementById("dlg").scrollTop=1e5'); await snap(pg,"42-settings-wording",400)
        # A command before and after File now (off by default); when the one before fails, nothing is filed.
        await pg.close(); pg=await fresh(b,960,640)
        await pg.click("#settingsBtn"); await pg.click("#hookBox summary"); await pg.check("#hookOn")
        await pg.fill("#hookCmd",'git add -A && git commit -qm "Cairn $CAIRN_PHASE File now" --allow-empty')
        await pg.evaluate('document.getElementById("dlg").scrollTop=1e5'); await snap(pg,"43-settings-file-now-command",400)
        await pg.click('#form button[value="ok"]'); await pg.wait_for_function("JSON.parse(localStorage.getItem('cfg')).hookOn")
        await pg.evaluate("""(async()=>{const d=await claude.use("desktop"),real=d.childProcess.exec;d.childProcess.exec=async(c,o)=>/CAIRN_PHASE=before/.test(c)?{code:128,stdout:"",stderr:"fatal: not a git repository (or any of the parent directories): .git"}:real(c,o)})()""")
        await pg.keyboard.press("Control+Shift+F"); await snap(pg,"44-file-now-command-stopped",2500)
        await pg.close(); pg=await fresh(b)
        await pg.click("#helpBtn"); await snap(pg,"13-help")
        await pg.close(); pg=await fresh(b,960,640,"light")
        await pg.click("#themeBtn"); await pg.wait_for_timeout(300)
        await pg.click("#t"); await pg.keyboard.type("Kafka consumer lag: alert per partition, not per topic /learn",delay=5)
        await snap(pg,"14-light")
        await pg.close(); pg=await fresh(b)
        await pg.keyboard.press("Control+Shift+C"); await snap(pg,"15-full-screen-cairn",6000)
        await b.close()
asyncio.run(main())
