# -*- coding: utf-8 -*-
"""单文件版冒烟：file:// 打开 中生代.html，确认能开局、无 JS 错。"""
from playwright.sync_api import sync_playwright
import os

CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
PATH = os.path.abspath("dist/中生代01.html").replace("\\", "/")
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=CHROME, headless=True,
                           args=["--no-sandbox", "--disable-gpu", "--mute-audio",
                                 "--allow-file-access-from-files"])
    p = b.new_page(viewport={"width": 1280, "height": 800})
    errs = []
    p.on("pageerror", lambda e: errs.append(str(e)))
    p.goto("file:///" + PATH + "?bot=1&auto=2&ff=300", wait_until="load")
    p.wait_for_function("window.__S && window.__S.phase === 'play'", timeout=120000)
    p.wait_for_timeout(2000)
    print("phase:", p.evaluate("window.__S.phase"),
          "| 生态位:", p.evaluate("document.getElementById('ecoline').innerText").replace("\n", " "))
    print("JS 错误:", errs or "无")
    b.close()
