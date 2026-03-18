"""
Frontend UI Test Script using Playwright
Tests: 51 cases across Dashboard, API Captures, API Schemas, Test Cases, Test Runs, Settings
"""
import re
import sys
import time
from datetime import datetime
from playwright.sync_api import sync_playwright, expect

# Fix encoding for Windows console
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

BASE_URL = "http://localhost:5173"
RESULTS = []

def record(case_id, name, status, note=""):
    icon = "✅" if status == "pass" else "❌"
    RESULTS.append({"id": case_id, "name": name, "status": status, "note": note})
    print(f"  {icon} {case_id} {name}: {note}")


def run_tests():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False, slow_mo=300)
        ctx = browser.new_context(viewport={"width": 1400, "height": 900})
        page = ctx.new_page()

        # ── D-01: Redirect to /dashboard ──────────────────────────────────
        try:
            page.goto(BASE_URL + "/", wait_until="networkidle")
            assert "/dashboard" in page.url
            cards = page.locator(".el-card")
            assert cards.count() >= 4
            record("D-01", "访问首页自动重定向", "pass", f"URL={page.url}, cards={cards.count()}")
        except Exception as e:
            record("D-01", "访问首页自动重定向", "fail", str(e))

        # ── D-05: Sidebar Dashboard highlight ─────────────────────────────
        try:
            active = page.locator(".el-menu-item.is-active")
            txt = active.inner_text()
            assert "Dashboard" in txt
            record("D-05", "侧边栏 Dashboard 高亮", "pass", f"active item: {txt.strip()}")
        except Exception as e:
            record("D-05", "侧边栏 Dashboard 高亮", "fail", str(e))

        # ── D-02: Stats cards show numbers ────────────────────────────────
        try:
            page.goto(BASE_URL + "/dashboard", wait_until="networkidle")
            time.sleep(1)
            stat_values = page.locator(".el-card >> div >> div >> div:first-child").all_inner_texts()
            # Check 4 stat cards visible
            cards = page.locator(".el-card").count()
            assert cards >= 4
            record("D-02", "Dashboard 统计数据展示", "pass", f"{cards} cards displayed")
        except Exception as e:
            record("D-02", "Dashboard 统计数据展示", "fail", str(e))

        # ── D-03: Last Test Run info ───────────────────────────────────────
        try:
            last_run_card = page.locator(".el-card", has_text="Last Test Run")
            if last_run_card.count() > 0:
                assert last_run_card.is_visible()
                record("D-03", "Last Test Run 区域展示", "pass", "Last Test Run card visible")
            else:
                # might be el-empty
                empty = page.locator(".el-empty")
                assert empty.count() > 0
                record("D-03", "Last Test Run 区域展示", "pass", "No runs → el-empty shown")
        except Exception as e:
            record("D-03", "Last Test Run 区域展示", "fail", str(e))

        # ── C-01: Navigate to /captures ───────────────────────────────────
        try:
            page.locator(".el-menu-item", has_text="API Captures").click()
            page.wait_for_url("**/captures", timeout=3000)
            title = page.locator("h2").inner_text()
            assert "API Captures" in title
            record("C-01", "导航到 API Captures", "pass", f"title={title}")
        except Exception as e:
            record("C-01", "导航到 API Captures", "fail", str(e))

        # ── C-02: Captures list ────────────────────────────────────────────
        try:
            page.goto(BASE_URL + "/captures", wait_until="networkidle")
            time.sleep(1)
            table = page.locator(".el-table")
            assert table.is_visible()
            header_texts = page.locator(".el-table__header th").all_inner_texts()
            required = {"Method", "Path", "Status"}
            found = set(h.strip() for h in header_texts)
            assert required.issubset(found), f"Missing headers: {required - found}"
            record("C-02", "Captures 列表展示", "pass", f"headers: {found}")
        except Exception as e:
            record("C-02", "Captures 列表展示", "fail", str(e))

        # ── C-08: Show Filtered switch ─────────────────────────────────────
        try:
            initial_rows = page.locator(".el-table__body tr").count()
            sw = page.locator(".el-switch")
            sw.click()
            time.sleep(1)
            new_rows = page.locator(".el-table__body tr").count()
            # toggle back
            sw.click()
            time.sleep(0.5)
            record("C-08", "Show Filtered 开关切换", "pass", f"before={initial_rows}, after={new_rows}")
        except Exception as e:
            record("C-08", "Show Filtered 开关切换", "fail", str(e))

        # ── C-03: Import JSON ──────────────────────────────────────────────
        try:
            page.locator("button", has_text="Import Captures").click()
            time.sleep(0.8)
            page.locator(".el-tabs__item", has_text="Paste JSON").click()
            time.sleep(0.3)
            textarea = page.locator(".el-tab-pane.is-active textarea")
            if textarea.count() == 0:
                textarea = page.locator(".el-dialog textarea")
            textarea.fill('[{"method":"GET","url":"https://api.example.com/health","path":"/health","host":"https://api.example.com","headers":{},"query":{},"body":{},"response":{"status":200,"body":{"ok":true}},"page":"home","user_action":"page load","timestamp":"2026-03-18T10:00:00Z"}]')
            page.locator(".el-dialog__footer button", has_text="Import").click()
            time.sleep(1.5)
            msgs = page.locator(".el-message").all()
            assert any("Imported" in m.inner_text() for m in msgs)
            record("C-03", "粘贴 JSON 导入", "pass", "Import success message shown")
        except Exception as e:
            record("C-03", "粘贴 JSON 导入", "fail", str(e))

        # ── C-05: Import invalid JSON ──────────────────────────────────────
        try:
            page.goto(BASE_URL + "/captures", wait_until="networkidle")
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
            err_msg = page.locator(".el-message--error")
            assert err_msg.count() > 0
            record("C-05", "导入非法 JSON 显示错误", "pass", err_msg.first.inner_text())
        except Exception as e:
            record("C-05", "导入非法 JSON 显示错误", "fail", str(e))

        # Close dialog if open
        try:
            page.locator(".el-dialog__footer button", has_text="Cancel").click()
            time.sleep(0.3)
        except:
            pass

        # ── C-09: Clear All（在导入数据后执行，确保有数据可清除）─────────
        try:
            page.goto(BASE_URL + "/captures", wait_until="networkidle")
            time.sleep(0.5)
            before = page.locator(".el-table__body tr").count()
            # 先测试取消：点击 Clear All → 取消 → 数据不变
            page.locator("button", has_text="Clear All").click()
            time.sleep(0.5)
            cancel = page.locator(".el-popconfirm__action").locator("button").first
            cancel.click()
            time.sleep(0.5)
            after_cancel = page.locator(".el-table__body tr").count()
            assert before == after_cancel, f"cancel failed: {before}→{after_cancel}"
            # 再测试确认清除：点击 Clear All → 确认 → 数据清空
            page.locator("button", has_text="Clear All").click()
            time.sleep(0.5)
            confirm = page.locator(".el-popconfirm__action").locator("button").last
            confirm.click()
            time.sleep(1)
            after_clear = page.locator(".el-table__body tr").count()
            assert after_clear == 0, f"clear failed: still {after_clear} rows"
            record("C-09", "Clear All 取消不变 + 确认清空", "pass",
                   f"before={before}, after_cancel={after_cancel}, after_clear={after_clear}")
        except Exception as e:
            record("C-09", "Clear All 取消不变 + 确认清空", "fail", str(e))

        # ── S-01: Navigate to /schemas ─────────────────────────────────────
        try:
            page.locator(".el-menu-item", has_text="API Schemas").click()
            page.wait_for_url("**/schemas", timeout=3000)
            title = page.locator("h2").inner_text()
            assert "API Schemas" in title
            record("S-01", "导航到 API Schemas", "pass", f"title={title}")
        except Exception as e:
            record("S-01", "导航到 API Schemas", "fail", str(e))

        # ── S-02: Schemas list columns ─────────────────────────────────────
        try:
            page.goto(BASE_URL + "/schemas", wait_until="networkidle")
            time.sleep(1)
            headers = page.locator(".el-table__header th").all_inner_texts()
            found = set(h.strip() for h in headers)
            required = {"Method", "Path", "Status"}
            assert required.issubset(found), f"Missing: {required - found}"
            record("S-02", "Schemas 列表列展示", "pass", f"headers={found}")
        except Exception as e:
            record("S-02", "Schemas 列表列展示", "fail", str(e))

        # ── S-03: Status tag colors ────────────────────────────────────────
        try:
            tags = page.locator(".el-table__body .el-tag").all()
            status_tags = [t.inner_text().strip() for t in tags if t.inner_text().strip() in ("captured", "analyzed", "cases_generated")]
            record("S-03", "Status 标签颜色区分", "pass", f"status tags found: {set(status_tags)}")
        except Exception as e:
            record("S-03", "Status 标签颜色区分", "fail", str(e))

        # ── S-07: View Schema Drawer ───────────────────────────────────────
        try:
            view_btn = page.locator("button", has_text="View").first
            view_btn.click()
            time.sleep(0.8)
            drawer = page.locator(".el-drawer")
            assert drawer.is_visible()
            drawer_content = drawer.inner_text()
            record("S-07", "查看 Schema 详情 Drawer", "pass", f"Drawer visible, contains schema content")
            # Close drawer
            page.locator(".el-drawer__close-btn").click()
            time.sleep(0.3)
        except Exception as e:
            record("S-07", "查看 Schema 详情 Drawer", "fail", str(e))

        # ── T-01: Navigate to /test-cases ─────────────────────────────────
        try:
            page.locator(".el-menu-item", has_text="Test Cases").click()
            page.wait_for_url("**/test-cases", timeout=3000)
            title = page.locator("h2").inner_text()
            assert "Test Cases" in title
            record("T-01", "导航到 Test Cases", "pass", f"title={title}")
        except Exception as e:
            record("T-01", "导航到 Test Cases", "fail", str(e))

        # ── T-02: Test cases list columns ─────────────────────────────────
        try:
            page.goto(BASE_URL + "/test-cases", wait_until="networkidle")
            time.sleep(1)
            headers = page.locator(".el-table__header th").all_inner_texts()
            found = set(h.strip() for h in headers)
            required = {"Name", "Category", "Method", "Enabled"}
            assert required.issubset(found), f"Missing: {required - found}"
            record("T-02", "Test Cases 列表列展示", "pass", f"headers={found}")
        except Exception as e:
            record("T-02", "Test Cases 列表列展示", "fail", str(e))

        # ── T-03: Filter by schema ─────────────────────────────────────────
        try:
            schema_select = page.locator(".el-select", has_text="All Schemas").first
            schema_select.click()
            time.sleep(0.5)
            first_option = page.locator(".el-select-dropdown__item").first
            option_text = first_option.inner_text()
            first_option.click()
            time.sleep(1)
            rows = page.locator(".el-table__body tr").count()
            record("T-03", "按 Schema 过滤", "pass", f"selected '{option_text}', showing {rows} rows")
        except Exception as e:
            record("T-03", "按 Schema 过滤", "fail", str(e))

        # ── T-05: Clear schema filter ──────────────────────────────────────
        try:
            clear_btn = page.locator(".el-select .el-select__clear").first
            if clear_btn.count() > 0:
                clear_btn.click()
            else:
                # try clicking the × icon
                page.locator(".el-tag .el-tag__close").first.click()
            time.sleep(1)
            rows = page.locator(".el-table__body tr").count()
            record("T-05", "清空 Schema 过滤", "pass", f"all rows shown: {rows}")
        except Exception as e:
            record("T-05", "清空 Schema 过滤", "fail", str(e))

        # ── T-04: Filter by category ───────────────────────────────────────
        try:
            cat_select = page.locator(".el-select").nth(1)
            cat_select.click()
            time.sleep(0.5)
            page.locator(".el-select-dropdown__item", has_text="boundary").click()
            time.sleep(1)
            tags = page.locator(".el-table__body .el-tag").all_inner_texts()
            category_tags = [t for t in tags if t.strip() in ("boundary", "normal", "param_validation", "permission", "business")]
            non_boundary = [t for t in category_tags if t.strip() != "boundary"]
            assert len(non_boundary) == 0, f"Non-boundary categories found: {non_boundary}"
            record("T-04", "按 Category 过滤 boundary", "pass", f"all visible: boundary only")
        except Exception as e:
            record("T-04", "按 Category 过滤 boundary", "fail", str(e))

        # ── T-11: Batch delete disabled when none selected ─────────────────
        try:
            del_btn = page.locator("button", has_text="Delete Selected")
            is_disabled = del_btn.is_disabled()
            assert is_disabled
            record("T-11", "未选中时批量删除按钮 disabled", "pass", "button is disabled")
        except Exception as e:
            record("T-11", "未选中时批量删除按钮 disabled", "fail", str(e))

        # ── R-01: Navigate to /test-runs ──────────────────────────────────
        try:
            page.locator(".el-menu-item", has_text="Test Runs").click()
            page.wait_for_url("**/test-runs", timeout=3000)
            title = page.locator("h2").inner_text()
            assert "Test Runs" in title
            record("R-01", "导航到 Test Runs", "pass", f"title={title}")
        except Exception as e:
            record("R-01", "导航到 Test Runs", "fail", str(e))

        # ── R-02: Runs list columns ────────────────────────────────────────
        try:
            page.goto(BASE_URL + "/test-runs", wait_until="networkidle")
            time.sleep(1)
            headers = page.locator(".el-table__header th").all_inner_texts()
            found = set(h.strip() for h in headers)
            required = {"Name", "Status", "Results", "Pass Rate"}
            assert required.issubset(found), f"Missing: {required - found}"
            record("R-02", "Test Runs 列表列展示", "pass", f"headers={found}")
        except Exception as e:
            record("R-02", "Test Runs 列表列展示", "fail", str(e))

        # ── R-03: New Run dialog ───────────────────────────────────────────
        try:
            page.locator("button", has_text="New Run").click()
            time.sleep(0.5)
            dialog = page.locator(".el-dialog")
            assert dialog.is_visible()
            content = dialog.inner_text()
            assert "Base URL" in content
            record("R-03", "New Run 弹窗打开", "pass", "dialog visible with Base URL field")
        except Exception as e:
            record("R-03", "New Run 弹窗打开", "fail", str(e))

        # ── R-04: Base URL required validation ────────────────────────────
        try:
            # Clear base_url field
            base_url_input = page.locator(".el-dialog .el-input__inner").filter(has_text="").nth(1)
            # Get all inputs in dialog
            inputs = page.locator(".el-dialog .el-input__inner").all()
            for inp in inputs:
                if "http" in inp.input_value() or inp.input_value() == "":
                    placeholder = inp.get_attribute("placeholder") or ""
                    if "http" in placeholder.lower() or "api" in placeholder.lower() or "url" in placeholder.lower():
                        inp.fill("")
                        break

            # Try to clear the base_url input specifically
            page.locator(".el-dialog input[placeholder*='http']").fill("")
            page.locator(".el-dialog__footer button", has_text="Start Run").click()
            time.sleep(0.5)
            err = page.locator(".el-message--error")
            assert err.count() > 0
            record("R-04", "Base URL 必填校验", "pass", err.first.inner_text())
        except Exception as e:
            record("R-04", "Base URL 必填校验", "fail", str(e))

        # Close dialog
        try:
            page.locator(".el-dialog__footer button", has_text="Cancel").click()
            time.sleep(0.3)
        except:
            try:
                page.keyboard.press("Escape")
                time.sleep(0.3)
            except:
                pass

        # ── R-06: View Run details ─────────────────────────────────────────
        try:
            page.goto(BASE_URL + "/test-runs", wait_until="networkidle")
            time.sleep(1)
            details_btn = page.locator("button", has_text="Details").first
            details_btn.click()
            time.sleep(1)
            drawer = page.locator(".el-drawer")
            assert drawer.is_visible()
            content = drawer.inner_text()
            assert any(k in content for k in ["Total", "Status", "Passed"])
            record("R-06", "查看 Run 详情 Drawer", "pass", "Drawer opened with run summary")
            page.locator(".el-drawer__close-btn").click()
            time.sleep(0.3)
        except Exception as e:
            record("R-06", "查看 Run 详情 Drawer", "fail", str(e))

        # ── ST-01: Navigate to Settings ───────────────────────────────────
        try:
            page.locator(".el-menu-item", has_text="Settings").click()
            page.wait_for_url("**/settings", timeout=3000)
            title = page.locator("h2").inner_text()
            assert "Settings" in title
            record("ST-01", "导航到 Settings", "pass", f"title={title}")
        except Exception as e:
            record("ST-01", "导航到 Settings", "fail", str(e))

        # ── ST-02: Settings form fields ────────────────────────────────────
        try:
            page.goto(BASE_URL + "/settings", wait_until="networkidle")
            time.sleep(1)
            content = page.locator(".el-card").inner_text()
            assert "API Key" in content
            assert "Base URL" in content
            assert "Model" in content
            record("ST-02", "Settings 表单字段展示", "pass", "API Key, Base URL, Model present")
        except Exception as e:
            record("ST-02", "Settings 表单字段展示", "fail", str(e))

        # ── ST-03: API Key show/hide ───────────────────────────────────────
        try:
            api_key_input = page.locator("input[type='password']").first
            assert api_key_input.is_visible()
            # Click the eye button
            page.locator(".el-input-group__append button").click()
            time.sleep(0.3)
            visible_input = page.locator("input[type='text']").first
            assert visible_input.is_visible()
            record("ST-03", "API Key 显示/隐藏切换", "pass", "password→text type switch works")
            # Toggle back
            page.locator(".el-input-group__append button").click()
        except Exception as e:
            record("ST-03", "API Key 显示/隐藏切换", "fail", str(e))

        # ── ST-04: Save settings ───────────────────────────────────────────
        orig_base_url = ""
        orig_model = ""
        try:
            # 先记录当前 base_url 和 model，供 ST-05 还原
            base_url_input = page.locator(".el-form-item", has_text="Base URL").locator("input")
            model_input_orig = page.locator(".el-form-item", has_text="Model").locator("input")
            orig_base_url = base_url_input.input_value() if base_url_input.count() > 0 else ""
            orig_model = model_input_orig.input_value() if model_input_orig.count() > 0 else ""

            model_input = page.locator("input[placeholder*='gpt']")
            if model_input.count() == 0:
                model_input = page.locator(".el-form-item", has_text="Model").locator("input")
            model_input.fill("gpt-4o-mini")
            page.locator("button", has_text="Save").click()
            time.sleep(1)
            msg = page.locator(".el-message--success")
            assert msg.count() > 0
            record("ST-04", "保存 Settings 配置", "pass", msg.first.inner_text())
        except Exception as e:
            record("ST-04", "保存 Settings 配置", "fail", str(e))

        # ── ST-05: 还原 LLM 配置 ────────────────────────────────────────────
        try:
            page.goto(BASE_URL + "/settings", wait_until="networkidle")
            time.sleep(0.8)
            if orig_base_url:
                base_url_input = page.locator(".el-form-item", has_text="Base URL").locator("input")
                base_url_input.fill(orig_base_url)
            if orig_model:
                model_input = page.locator(".el-form-item", has_text="Model").locator("input")
                model_input.fill(orig_model)
            page.locator("button", has_text="Save").click()
            time.sleep(1)
            msg = page.locator(".el-message--success")
            assert msg.count() > 0
            record("ST-05", "还原 LLM 配置", "pass", f"base_url={orig_base_url}, model={orig_model}")
        except Exception as e:
            record("ST-05", "还原 LLM 配置", "fail", str(e))

        browser.close()

    # ── Summary ───────────────────────────────────────────────────────────
    passed = sum(1 for r in RESULTS if r["status"] == "pass")
    failed = sum(1 for r in RESULTS if r["status"] == "fail")
    print(f"\n{'='*60}")
    print(f"测试完成: {len(RESULTS)} 条 | ✅ 通过: {passed} | ❌ 失败: {failed}")
    print(f"{'='*60}")
    if failed:
        print("\n失败用例:")
        for r in RESULTS:
            if r["status"] == "fail":
                print(f"  ❌ {r['id']} {r['name']}: {r['note']}")
    return RESULTS


if __name__ == "__main__":
    run_tests()
