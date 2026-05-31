from typing import Optional

HAS_PLAYWRIGHT = False
try:
    from playwright.async_api import TimeoutError as PlaywrightTimeout
    from playwright.async_api import async_playwright
    HAS_PLAYWRIGHT = True
except ImportError:
    PlaywrightTimeout = Exception


async def linkedin_easy_apply(
    email: str,
    password: str,
    job_url: str,
    resume_path: Optional[str] = None,
    profile_info: Optional[dict] = None,
    timeout: int = 90_000,
) -> dict:
    import asyncio
    import base64
    import os
    import tempfile

    if not HAS_PLAYWRIGHT:
        return {
            "success": False,
            "message": (
                "Playwright not available in backend. "
                "Run this from the host: python scripts/auto_apply_agent.py --job-id <id>"
            ),
            "screenshot": None,
            "mode": "host_agent",
        }

    result = {"success": False, "message": "", "screenshot": None}

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(
            viewport={"width": 1280, "height": 900},
            user_agent=(
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            ),
            locale="en-US",
        )
        page = await context.new_page()
        page.set_default_timeout(timeout)

        try:
            # Step 1: Login
            await page.goto("https://www.linkedin.com/login", wait_until="domcontentloaded")
            await page.wait_for_timeout(1500)

            try:
                cookie_btn = page.locator('button:has-text("Accept")')
                if await cookie_btn.is_visible(timeout=3000):
                    await cookie_btn.click()
                    await page.wait_for_timeout(500)
            except (PlaywrightTimeout, Exception):
                pass

            await page.fill("#username", email)
            await page.fill("#password", password)
            await page.click('[type="submit"]')

            await page.wait_for_load_state("networkidle", timeout=20000)

            page_url = page.url.lower()
            if "checkpoint" in page_url:
                result["message"] = "LinkedIn verification checkpoint. Try logging in manually first, then run auto-apply."
                return result
            if "login-submit" in page_url or "login" in page_url:
                result["message"] = "Invalid LinkedIn credentials. Update in Settings."
                return result

            # Step 2: Navigate to job
            await page.goto(job_url, wait_until="domcontentloaded")
            await page.wait_for_timeout(3000)
            try:
                await page.wait_for_load_state("networkidle", timeout=15000)
            except PlaywrightTimeout:
                pass

            # Step 3: Try to find and click Easy Apply with better selectors
            easy_apply_selectors = [
                'button:has-text("Easy Apply")',
                '[data-control-name="easy_apply"]',
                '.jobs-easy-apply-button',
                'button.jobs-apply-button',
                'button:has-text("Apply")',
                '[data-easy-apply]',
                'button[aria-label*="Easy Apply"]',
            ]

            easy_btn = None
            for sel in easy_apply_selectors:
                try:
                    btn = page.locator(sel).first
                    if await btn.is_visible(timeout=2000):
                        easy_btn = btn
                        break
                except PlaywrightTimeout:
                    continue

            if easy_btn is None:
                # Try to scroll to find the button
                await page.evaluate("window.scrollTo(0, 300)")
                await page.wait_for_timeout(1000)
                for sel in easy_apply_selectors:
                    try:
                        btn = page.locator(sel).first
                        if await btn.is_visible(timeout=2000):
                            easy_btn = btn
                            break
                    except PlaywrightTimeout:
                        continue

            if easy_btn is None:
                # Check if already applied
                applied_indicators = [
                    'span:has-text("Applied")',
                    'button:has-text("Applied")',
                    '.jobs-apply-button.applied',
                    '[data-applied="true"]',
                ]
                for sel in applied_indicators:
                    try:
                        if await page.locator(sel).first.is_visible(timeout=2000):
                            result["success"] = True
                            result["message"] = "Already applied to this job!"
                            return result
                    except (PlaywrightTimeout, Exception):
                        continue

                result["message"] = "No Easy Apply button found. Job may require external application."
                return result

            await easy_btn.click()
            await page.wait_for_timeout(2000)

            # Step 4: Multi-step form handling
            for step in range(8):
                try:
                    error_texts = await page.locator(".artdeco-inline-feedback--error").all_text_contents()
                    if error_texts:
                        result["message"] = f"Form error: {'; '.join(error_texts)}"
                        return result
                except Exception:
                    pass

                # Fill visible form fields with profile data
                if profile_info:
                    try:
                        inputs = await page.locator(
                            'input:not([type="hidden"]):not([type="file"])'
                        ).all()
                        for inp in inputs:
                            try:
                                if await inp.is_disabled():
                                    continue
                                nm = (await inp.get_attribute("id") or "").lower()
                                pl = (await inp.get_attribute("placeholder") or "").lower()
                                aria_label = (await inp.get_attribute("aria-label") or "").lower()
                                name_attr = (await inp.get_attribute("name") or "").lower()
                                current_val = await inp.input_value()
                                if current_val:
                                    continue

                                combined = f"{nm} {pl} {aria_label} {name_attr}"

                                if any(k in combined for k in ["phone", "tel", "mobile"]):
                                    phone = profile_info.get("phone", "")
                                    if phone:
                                        await inp.fill(phone)
                                        await page.wait_for_timeout(200)
                                elif any(k in combined for k in ["email"]):
                                    e = profile_info.get("email", "")
                                    if e:
                                        await inp.fill(e)
                                        await page.wait_for_timeout(200)
                                elif any(k in combined for k in ["first", "fname", "given"]):
                                    parts = profile_info.get("full_name", "").split()
                                    if parts:
                                        await inp.fill(parts[0])
                                        await page.wait_for_timeout(200)
                                elif any(k in combined for k in ["last", "lname", "family"]):
                                    parts = profile_info.get("full_name", "").split()
                                    if len(parts) > 1:
                                        await inp.fill(" ".join(parts[1:]))
                                        await page.wait_for_timeout(200)
                            except Exception:
                                pass
                    except Exception:
                        pass

                # Upload resume if available
                if resume_path and os.path.exists(resume_path):
                    try:
                        file_input = page.locator('input[type="file"]').first
                        if await file_input.is_visible(timeout=2000):
                            await file_input.set_input_files(resume_path)
                            await page.wait_for_timeout(1500)
                    except (PlaywrightTimeout, Exception):
                        pass

                # Try to submit
                done = False
                submit_selectors = [
                    'button[aria-label*="Submit"]',
                    'button:has-text("Submit application")',
                    'button:has-text("Submit")',
                ]
                for sel in submit_selectors:
                    try:
                        sb = page.locator(sel).first
                        if await sb.is_visible(timeout=1000):
                            await sb.click()
                            await page.wait_for_timeout(2000)
                            result["success"] = True
                            result["message"] = "Application submitted successfully!"
                            done = True
                            break
                    except (PlaywrightTimeout, Exception):
                        continue
                if done:
                    break

                # Try next
                next_selectors = [
                    'button[aria-label*="Next"]',
                    'button:has-text("Next")',
                    'button:has-text("Continue")',
                ]
                for sel in next_selectors:
                    try:
                        nb = page.locator(sel).first
                        if await nb.is_visible(timeout=1000):
                            await nb.click()
                            await page.wait_for_timeout(1500)
                            done = True
                            break
                    except (PlaywrightTimeout, Exception):
                        continue
                if done:
                    continue

                # Try review
                review_selectors = [
                    'button[aria-label*="Review"]',
                    'button:has-text("Review")',
                ]
                for sel in review_selectors:
                    try:
                        rb = page.locator(sel).first
                        if await rb.is_visible(timeout=1000):
                            await rb.click()
                            await page.wait_for_timeout(1500)
                            done = True
                            break
                    except (PlaywrightTimeout, Exception):
                        continue
                if done:
                    continue

                # If no buttons found, assume success
                result["success"] = True
                result["message"] = "Application process completed!"
                break
            else:
                result["message"] = "Could not complete all application steps."

            # Screenshot
            try:
                with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
                    await page.screenshot(path=tmp.name)
                    with open(tmp.name, "rb") as f:
                        result["screenshot"] = base64.b64encode(f.read()).decode()
                    os.unlink(tmp.name)
            except Exception:
                pass

        except Exception as e:
            result["message"] = f"Auto-apply error: {str(e)}"
        finally:
            try:
                await browser.close()
            except Exception:
                pass

    return result
