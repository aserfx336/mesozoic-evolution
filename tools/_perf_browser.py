# -*- coding: utf-8 -*-
"""真浏览器里的后期帧率：390x844、DPR 3、90 Ma、全节点、6 区。
用法：py -3.12 tools/_perf_browser.py 旧.html 新.html
"""
import json, os, sys
from playwright.sync_api import sync_playwright

CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
FILES = sys.argv[1:] or [os.path.abspath("dist/中生代01.html")]
NODES = json.load(open("data/nodes_v103.json", encoding="utf-8"))["nodes"]
IDS = [n["id"] for n in NODES]

SETUP = """(args) => {
  const ids = args[0], NREG = args[1];
  window.__jump(90);
  const S = window.__S;
  for (const id of ids) S.owned.add(id);
  if (window.__bump) window.__bump();
  const rids = window.__rids();
  S.regions.length = 0;
  for (let i = 0; i < Math.min(NREG, rids.length); i++)
    S.regions.push({ id: rids[i], N: 1e5, B: 1e5, share: 0.5, _domT: 0 });
  if (window.__diet) window.__diet();
  S.speed = 4;
  return { owned: S.owned.size, regions: S.regions.length, ma: S.ma };
}"""

MEASURE = """() => new Promise(res => {
  let n = 0; const t0 = performance.now();
  const t = window.__S.t;
  function step() {
    n++;
    const el = performance.now() - t0;
    if (el < 4000) requestAnimationFrame(step);
    else res({ fps: +(n / (el / 1000)).toFixed(1), simGain: +(window.__S.t - t).toFixed(2) });
  }
  requestAnimationFrame(step);
})"""

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=CHROME, headless=True,
                           args=["--no-sandbox", "--disable-gpu", "--mute-audio",
                                 "--allow-file-access-from-files"])
    for f in FILES:
        path = os.path.abspath(f).replace("\\", "/")
        ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=3)
        p = ctx.new_page()
        p.goto("file:///" + path + "?auto=2", wait_until="load")
        p.wait_for_function("window.__S && window.__S.phase === 'play'", timeout=180000)
        p.wait_for_timeout(800)
        info = p.evaluate(SETUP, [IDS, 12])
        p.wait_for_timeout(600)
        r = p.evaluate(MEASURE)
        print("%-34s owned=%-4d 区=%d  ma=%.0f   帧率 %.1f fps   4 秒推进 %.2f 仿真秒" %
              (os.path.basename(f), info["owned"], info["regions"], info["ma"], r["fps"], r["simGain"]))
        ctx.close()
    b.close()
