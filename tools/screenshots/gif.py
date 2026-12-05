import os
HERE=os.path.dirname(os.path.abspath(__file__))
REPO=os.path.dirname(os.path.dirname(HERE))
OUT_DIR=os.path.join(REPO,"docs/images/screens/")
import asyncio, subprocess, time, os, shutil
from playwright.async_api import async_playwright
ARGS=["--use-angle=swiftshader","--enable-unsafe-swiftshader","--hide-scrollbars"]
CHROME=os.environ.get("CAIRN_CHROME","/usr/bin/google-chrome")
# fake-vault.js pins the clock to 1 Dec 2026 23:30 local; fix the zone and locale too so
# day boundaries and date formats match on every machine.
PAGE=dict(timezone_id="Europe/London",locale="en-US")
async def record(pg,name,secs):
    d=os.path.join(HERE,"frames",name);shutil.rmtree(d,ignore_errors=True);os.makedirs(d)
    t0=time.time();i=0;stamps=[]
    while time.time()-t0<secs:
        await pg.screenshot(path=f"{d}/{i:04d}.png");stamps.append(time.time()-t0);i+=1
    fps=i/secs;print(name,i,"frames",round(fps,1),"fps")
    return d,fps
def mkgif(d,fps,out,w=720):
    subprocess.run(f'ffmpeg -y -loglevel error -framerate {fps:.2f} -i {d}/%04d.png -vf "fps=12,scale={w}:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=96[p];[b][p]paletteuse=dither=bayer:bayer_scale=4" {out}',shell=True,check=True)
    print(out,os.path.getsize(out)//1024,"KB")
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME,args=ARGS)
        # intro
        subprocess.run(["python3","-I",os.path.join(HERE,"build_test_page.py"),os.path.join(REPO,"app/index.html"),os.path.join(HERE,"empty.js"),os.path.join(HERE,"test.html")],check=True)
        pg=await b.new_page(viewport={"width":960,"height":640},color_scheme="dark",**PAGE)
        await pg.goto("file://"+os.path.join(HERE,"test.html"))
        d,fps=await record(pg,"intro",3.6); mkgif(d,fps,OUT_DIR+"intro.gif")
        await pg.close()
        # file now
        t=open(os.path.join(HERE,"test.html")).read().replace("intro:true,","intro:false,");open(os.path.join(HERE,"test.html"),"w").write(t)
        pg=await b.new_page(viewport={"width":960,"height":640},color_scheme="dark",**PAGE)
        await pg.goto("file://"+os.path.join(HERE,"test.html")); await pg.wait_for_timeout(2500)
        await pg.click("#browseBtn"); await pg.wait_for_timeout(500); await pg.click("#fileNow")
        d,fps=await record(pg,"filenow",9); mkgif(d,fps,OUT_DIR+"file-now.gif")
        await pg.close()
        pg=await b.new_page(viewport={"width":480,"height":360},color_scheme="dark",**PAGE)
        await pg.goto("file://"+os.path.join(HERE,"test.html")); await pg.wait_for_timeout(2500)
        await pg.keyboard.press("Control+Shift+C")
        d,fps=await record(pg,"fullscreen",8); mkgif(d,fps,OUT_DIR+"full-screen-cairn.gif",w=480)
        await b.close()
asyncio.run(main())
