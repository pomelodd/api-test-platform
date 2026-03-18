"""
Retest for 3 failed cases: C-09, C-03, C-05
"""
import sys
import time

if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

from playwright.sync_api import sync_playwright

BASE_URL = "http://localhost:5173"

def run():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False, slow_mo=400)
        page = browser.new_page(viewport={"width": 1400, "height": 900})

        page.goto(BASE_URL + "/captures", wait_until="networkidle")
        time.sleep(1)

        # ── C-09: Clear All → Cancel ───────────────────────────────────────
        try:
            before = page.locator(".el-table__body tr").count()
            page.locator("button", has_text="Clear All").click()
            time.sleep(0.5)
            # El popconfirm cancel is the first button in popconfirm actions
            cancel = page.locator(".el-popconfirm__action").locator("button").first
            cancel.click()
            time.sleep(0.5)
            after = page.locator(".el-table__body tr").count()
            if before == after:
                print(f"✅ C-09 Clear All 取消，数据不变: rows={after}")
            else:
                print(f"❌ C-09 数据变化了: before={before}, after={after}")
        except Exception as e:
            print(f"❌ C-09: {e}")

        # ── C-03: Import valid JSON ────────────────────────────────────────
        try:
            page.locator("button", has_text="Import Captures").click()
            time.sleep(0.8)
            # Dialog is open; "Paste JSON" is the first/default tab, click it to be sure
            page.locator(".el-tabs__item", has_text="Paste JSON").click()
            time.sleep(0.3)
            # Find textarea inside the active tab pane
            textarea = page.locator(".el-tab-pane.is-active textarea")
            if textarea.count() == 0:
                textarea = page.locator(".el-dialog textarea")
            textarea.fill('[{"method":"GET","url":"https://api.example.com/health","path":"/health","host":"https://api.example.com","headers":{},"query":{},"body":{},"response":{"status":200,"body":{"ok":true}},"page":"home","user_action":"page load","timestamp":"2026-03-18T10:00:00Z"}]')
            page.locator(".el-dialog__footer button", has_text="Import").click()
            time.sleep(1.5)
            msgs = page.locator(".el-message").all()
            if any("Imported" in m.inner_text() for m in msgs):
                print(f"✅ C-03 粘贴 JSON 导入: success message shown")
            else:
                print(f"❌ C-03: no success message. msgs={[m.inner_text() for m in msgs]}")
        except Exception as e:
            print(f"❌ C-03: {e}")

        # Close dialog if still open
        try:
            cancel_btns = page.locator(".el-dialog__footer button", has_text="Cancel")
            if cancel_btns.count() > 0:
                cancel_btns.click()
                time.sleep(0.3)
        except:
            pass

        # ── C-05: Import invalid JSON ──────────────────────────────────────
        try:
            page.locator("button", has_text="Import Captures").click()
            time.sleep(0.8)
            page.locator(".el-tabs__item", has_text="Paste JSON").click()
            time.sleep(0.3)
            textarea = page.locator(".el-tab-pane.is-active textarea")
            if textarea.count() == 0:
                textarea = page.locator(".el-dialog textarea")
            textarea.fill("not-json-invalid")
            page.locator(".el-dialog__footer button", has_text="Import").click()
            time.sleep(1.5)
            err_msgs = page.locator(".el-message--error").all()
            if err_msgs:
                print(f"✅ C-05 导入非法 JSON 显示错误: {err_msgs[0].inner_text()}")
            else:
                print(f"❌ C-05: no error message shown")
        except Exception as e:
            print(f"❌ C-05: {e}")

        browser.close()

if __name__ == "__main__":
    run()
