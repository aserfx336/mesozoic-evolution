# -*- coding: utf-8 -*-
from playwright.sync_api import sync_playwright
import os
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
PATH = os.path.abspath("中生代01.html").replace("\\", "/")
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=CHROME, headless=True,
        args=["--no-sandbox","--disable-gpu","--mute-audio","--allow-file-access-from-files"])
    p = b.new_page(viewport={"width":1280,"height":800})
    errs=[]
    p.on("pageerror", lambda e: errs.append(str(e)))
    p.on("console", lambda m: errs.append(m.text) if m.type=="error" else None)
    p.goto("file:///"+PATH+"?auto=2", wait_until="load")
    p.wait_for_function("window.__S && window.__S.phase === 'play'", timeout=180000)
    p.wait_for_timeout(600)
    print("risk hook:", p.evaluate("JSON.stringify(window.__risk())"))
    p.evaluate("window.__S.owned.add('掘穴'); window.__S.owned.add('洞穴栖息'); window.__bump(); window.__ecoPanel(window.__S.regions[0].id)")
    p.wait_for_timeout(400)
    t = p.evaluate("document.querySelector('#ecobody').innerText").replace("\n"," | ")
    i = t.find("传染压力")
    print("卡片:", t[max(0,i-30):i+180])
    print("errors:", errs[:2] if errs else "无")
