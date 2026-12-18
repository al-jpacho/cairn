"""Build a headless-test copy of Cairn with a fake vault and fake Claude APIs.
usage: python3 build_test_page.py APP_INDEX_HTML TEST_JS OUT_HTML
TEST_JS runs ~1.2s after load inside an async function (await allowed).
To reach module internals from tests, sed-insert hooks into OUT_HTML, e.g.
  replace 'function gLoop(){' with 'window.__G=G;window.__tick=gTick;window.__draw=gDraw;window.__fit=gFit;function gLoop(){'
Chrome: google-chrome --headless=new --no-sandbox --use-angle=swiftshader --enable-unsafe-swiftshader
        --hide-scrollbars --window-size=900,600 --virtual-time-budget=6000 --screenshot=out.png file:///.../OUT_HTML
Notes: headless viewport is ~200px shorter than --window-size while scripts run; rAF is sparse in virtual time.
To skip the opening animation, replace 'intro:true,' with 'intro:false,' in OUT_HTML.
"""
import sys,os
here=os.path.dirname(os.path.abspath(__file__))
src=open(sys.argv[1]).read()
# Demo images (tools/screenshots/assets/*.png) go in as base64; fake-vault.js puts them in wiki/assets.
import base64,glob
assets={os.path.basename(f):base64.b64encode(open(f,'rb').read()).decode() for f in sorted(glob.glob(os.path.join(here,'assets','*.png')))}
import json
src=src.replace('<script type="module">','<script>window.__assets='+json.dumps(assets)+'</script>'+open(os.path.join(here,'fake-vault.js')).read()+'<script type="module">',1)
js=open(sys.argv[2]).read()
open(sys.argv[3],'w').write(src.replace('</body>','<script>setTimeout(async()=>{const t=document.getElementById("t");t.focus();'+js+'},1200)</script></body>'))
