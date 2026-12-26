# -*- coding: utf-8 -*-
"""四机器人回归：?bot=N&auto=2&ff=4300 快进一整局，读 window.__probe() 的 stars。

ff=4300 覆盖 4227 秒全程（228→66 Ma），一局 70 分钟被快进压成几十秒真实时间。
"""
import sys
from playwright.sync_api import sync_playwright

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
URL = "http://127.0.0.1:8758/index.html"


def run_bot(pw, bot):
    b = pw.chromium.launch(
        executable_path=CHROME,
        headless=True,
        args=["--no-sandbox", "--disable-gpu", "--mute-audio"],
    )
    page = b.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    page.goto(URL + "?bot=%d&auto=2&ff=4300" % bot, wait_until="load")
    # 等结算完成：ff=4300 会快进到 66 Ma（或中途灭绝），phase 变 over
    page.wait_for_function("window.__S && window.__S.phase === 'over'", timeout=300000)
    probe = page.evaluate("window.__probe()")
    b.close()
    return probe, errors


def main():
    with sync_playwright() as pw:
        for bot in (1, 2, 3, 4):
            try:
                probe, errors = run_bot(pw, bot)
                print("bot=%d  stars=%d  surv=%d  lin=%d  area=%.1f%%  mass=%.2fkg  regions=%d  owned=%d"
                      % (bot, probe["stars"], probe["surv"], probe["lin"],
                         probe["frac"], probe["mass"], len(probe["regions"]), probe["owned"]))
                if errors:
                    print("    [JS错误] %s" % errors[0])
            except Exception as e:
                print("bot=%d  FAIL: %s" % (bot, e))


if __name__ == "__main__":
    main()
