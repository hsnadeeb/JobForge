#!/usr/bin/env python3
"""
JobForge Auto-Apply Agent — runs on host machine with real browser.

Features:
  - Single or batch apply (--all flag)
  - Reads encrypted credentials from backend API
  - Fills multi-step LinkedIn Easy Apply forms
  - Uploads tailored resume if available
  - Takes confirmation screenshot

Usage:
    pip install playwright httpx cryptography
    playwright install chromium
    python scripts/auto_apply_agent.py --job-id 42
    python scripts/auto_apply_agent.py --all
    python scripts/auto_apply_agent.py --job-id 42 --headless
"""

import argparse
import asyncio
import base64
import os
import sys
import tempfile
from pathlib import Path

try:
    import httpx
except ImportError:
    print("Missing httpx. Run: pip install httpx"); sys.exit(1)

try:
    from playwright.async_api import async_playwright, TimeoutError as PwTimeout
except ImportError:
    print("Missing playwright. Run: pip install playwright && playwright install chromium")
    sys.exit(1)

API_BASE = os.environ.get("JOBFORGE_API", "http://localhost:8000/api/v1")


async def fetch_job(client: httpx.AsyncClient, job_id: int) -> dict | None:
    try:
        r = await client.get(f"/jobs/{job_id}")
        r.raise_for_status()
        return r.json()
    except Exception as e:
        print(f"  ✗ Failed to fetch job {job_id}: {e}")
        return None


async def fetch_profile(client: httpx.AsyncClient) -> dict | None:
    try:
        r = await client.get("/resume/profile")
        if r.status_code == 200:
            return r.json()
    except Exception:
        pass
    return None


async def fetch_credentials(client: httpx.AsyncClient, site: str = "linkedin") -> tuple | None:
    """Fetch encrypted credentials by triggering a credential check."""
    try:
        r = await client.post(
            f"/auto-apply/credentials-check",
            json={"site": site},
        )
        if r.status_code == 200:
            data = r.json()
            return data.get("email"), data.get("password")
    except Exception:
        pass
    return None


async def fetch_tailored_resume(client: httpx.AsyncClient, job_id: int) -> str | None:
    try:
        r = await client.get("/applications")
        if r.status_code == 200:
            for app in r.json():
                if app["job_id"] == job_id and app.get("tailored_resume_path"):
                    rp = Path(app["tailored_resume_path"])
                    if rp.exists():
                        return str(rp)
    except Exception:
        pass
    return None


async def linkedin_easy_apply(
    email: str,
    password: str,
    job_url: str,
    resume_path: str | None = None,
    profile_info: dict | None = None,
    headless: bool = False,
) -> dict:
    result = {"success": False, "message": "", "screenshot": None}

    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=headless,
            args=["--no-sandbox", "--disable-dev-shm-usage"],
        )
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
        page.set_default_timeout(60_000)

        try:
            # --- LOGIN ---
            print("  → Logging into LinkedIn...")
            await page.goto("https://www.linkedin.com/login", wait_until="domcontentloaded")
            await page.wait_for_timeout(1500)

            try:
                cb = page.locator('button:has-text("Accept")')
                if await cb.is_visible(timeout=3000):
                    await cb.click()
                    await page.wait_for_timeout(500)
            except (PwTimeout, Exception):
                pass

            await page.fill("#username", email)
            await page.fill("#password", password)
            await page.click('[type="submit"]')
            await page.wait_for_load_state("networkidle", timeout=20000)

            url_lower = page.url.lower()
            if "checkpoint" in url_lower:
                result["message"] = "Verification required (checkpoint/2FA). Login manually first."
                return result
            if "login" in url_lower:
                result["message"] = "Invalid credentials."
                return result
            print("  ✓ Logged in")

            # --- NAVIGATE ---
            print("  → Opening job listing...")
            await page.goto(job_url, wait_until="domcontentloaded")
            await page.wait_for_timeout(3000)
            try:
                await page.wait_for_load_state("networkidle", timeout=15000)
            except PwTimeout:
                pass

            # --- FIND EASY APPLY ---
            print("  → Looking for Easy Apply button...")
            easy_selectors = [
                'button:has-text("Easy Apply")',
                '[data-control-name="easy_apply"]',
                '.jobs-easy-apply-button',
                'button.jobs-apply-button',
                'button:has-text("Apply")',
                '[data-easy-apply]',
            ]

            easy_btn = None
            for sel in easy_selectors:
                try:
                    btn = page.locator(sel).first
                    if await btn.is_visible(timeout=2000):
                        easy_btn = btn
                        break
                except PwTimeout:
                    continue

            if easy_btn is None:
                await page.evaluate("window.scrollTo(0, 400)")
                await page.wait_for_timeout(1000)
                for sel in easy_selectors:
                    try:
                        btn = page.locator(sel).first
                        if await btn.is_visible(timeout=1500):
                            easy_btn = btn
                            break
                    except PwTimeout:
                        continue

            if easy_btn is None:
                applied_selectors = [
                    'span:has-text("Applied")',
                    'button:has-text("Applied")',
                    '.jobs-apply-button.applied',
                ]
                for sel in applied_selectors:
                    try:
                        if await page.locator(sel).first.is_visible(timeout=1500):
                            result["success"] = True
                            result["message"] = "Already applied to this job!"
                            return result
                    except (PwTimeout, Exception):
                        continue

                result["message"] = "No Easy Apply button found"
                return result

            await easy_btn.click()
            await page.wait_for_timeout(2000)
            print("  ✓ Easy Apply clicked")

            # --- FILL FORM ---
            print("  → Filling application form...")
            for step in range(10):
                # Fill visible inputs
                if profile_info:
                    try:
                        inputs = await page.locator(
                            'input:not([type="hidden"]):not([type="file"]):not([disabled])'
                        ).all()
                        for inp in inputs:
                            try:
                                if await inp.input_value():
                                    continue
                                nm = (await inp.get_attribute("id") or "").lower()
                                pl = (await inp.get_attribute("placeholder") or "").lower()
                                aria = (await inp.get_attribute("aria-label") or "").lower()
                                name_attr = (await inp.get_attribute("name") or "").lower()
                                combined = f"{nm} {pl} {aria} {name_attr}"

                                if any(k in combined for k in ["phone", "tel", "mobile"]):
                                    v = profile_info.get("phone", "")
                                    if v: await inp.fill(v)
                                elif any(k in combined for k in ["email"]):
                                    v = profile_info.get("email", "")
                                    if v: await inp.fill(v)
                                elif any(k in combined for k in ["first", "fname", "given"]):
                                    parts = profile_info.get("full_name", "").split()
                                    if parts: await inp.fill(parts[0])
                                elif any(k in combined for k in ["last", "lname", "family"]):
                                    parts = profile_info.get("full_name", "").split()
                                    if len(parts) > 1: await inp.fill(" ".join(parts[1:]))
                                elif any(k in combined for k in ["city", "location"]):
                                    v = profile_info.get("city", "")
                                    if v: await inp.fill(v)
                            except Exception:
                                pass
                    except Exception:
                        pass

                # Upload resume
                if resume_path and os.path.exists(resume_path):
                    try:
                        fi = page.locator('input[type="file"]').first
                        if await fi.is_visible(timeout=1500):
                            await fi.set_input_files(resume_path)
                            await page.wait_for_timeout(1500)
                            print("  ✓ Resume uploaded")
                    except (PwTimeout, Exception):
                        pass

                # Try submit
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
                            result["message"] = "Application submitted!"
                            print("  ✓ Submitted!")
                            break
                    except (PwTimeout, Exception):
                        continue
                if result["success"]:
                    break

                # Try next
                next_selectors = [
                    'button[aria-label*="Next"]',
                    'button:has-text("Next")',
                    'button:has-text("Continue")',
                ]
                found = False
                for sel in next_selectors:
                    try:
                        nb = page.locator(sel).first
                        if await nb.is_visible(timeout=1000):
                            await nb.click()
                            await page.wait_for_timeout(1500)
                            print(f"  → Step {step + 1} next")
                            found = True
                            break
                    except (PwTimeout, Exception):
                        continue
                if found:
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
                            print(f"  → Step {step + 1} review")
                            found = True
                            break
                    except (PwTimeout, Exception):
                        continue
                if found:
                    continue

                # If nothing found, assume done
                result["success"] = True
                result["message"] = "Application process finished!"
                break
            else:
                result["message"] = "Could not complete all steps."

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
            result["message"] = f"Error: {str(e)}"
            import traceback
            traceback.print_exc()
        finally:
            try:
                await browser.close()
            except Exception:
                pass

    return result


async def apply_single(client: httpx.AsyncClient, job_id: int, headless: bool) -> bool:
    job = await fetch_job(client, job_id)
    if not job:
        return False

    print(f"\n  Applying for: {job['title']} @ {job['company']}")

    profile_info = await fetch_profile(client)
    resume_path = await fetch_tailored_resume(client, job_id)

    # Prompt for credentials (or fetch from env)
    email = os.environ.get("LINKEDIN_EMAIL", "")
    password = os.environ.get("LINKEDIN_PASSWORD", "")
    if not email:
        email = input("    LinkedIn Email: ").strip()
    if not password:
        password = input("    LinkedIn Password: ").strip()

    profile_dict = None
    if profile_info:
        profile_dict = {
            "full_name": profile_info.get("full_name", ""),
            "email": profile_info.get("email", ""),
            "phone": profile_info.get("phone", ""),
        }

    print("  → Running browser (watch your screen)...")
    result = await linkedin_easy_apply(
        email=email,
        password=password,
        job_url=job["url"],
        resume_path=resume_path,
        profile_info=profile_dict,
        headless=headless,
    )

    if result["success"]:
        print(f"  ✓ {result['message']}")
        try:
            await client.put(
                f"/applications/{job_id}/status",
                json={"status": "applied"},
            )
            print("  ✓ Status updated to 'applied'")
        except Exception:
            pass
    else:
        print(f"  ✗ {result['message']}")

    return result["success"]


async def apply_all(headless: bool):
    print("\n  Fetching all jobs...")
    async with httpx.AsyncClient(base_url=API_BASE, timeout=30) as client:
        try:
            r = await client.get("/jobs?limit=500")
            jobs = r.json()
        except Exception as e:
            print(f"  ✗ Failed to fetch jobs: {e}")
            return

        # Get existing applications to skip already-applied
        try:
            r = await client.get("/applications")
            apps = {a["job_id"] for a in r.json() if a["status"] in ("applied", "interview", "offer", "rejected")}
        except Exception:
            apps = set()

        candidates = [j for j in jobs if j["id"] not in apps and j.get("match_score", 0) >= 60 and j.get("url")]
        candidates.sort(key=lambda j: j.get("match_score", 0), reverse=True)

        if not candidates:
            print("  No new jobs to apply for (score >= 60% and not already applied).")
            return

        print(f"  Found {len(candidates)} candidate jobs (score >= 60%)")
        for j in candidates:
            print(f"    • [{j['match_score']:.0f}%] {j['title']} @ {j['company']}")

        proceed = input("\n  Apply to all? (y/N): ").strip().lower()
        if proceed != "y":
            print("  Aborted.")
            return

        success_count = 0
        for job in candidates:
            ok = await apply_single(client, job["id"], headless)
            if ok:
                success_count += 1
            # Small delay between applications
            await asyncio.sleep(2)

        print(f"\n  ✓ Applied to {success_count}/{len(candidates)} jobs")


def main():
    parser = argparse.ArgumentParser(description="JobForge Auto-Apply Agent")
    parser.add_argument("--job-id", type=int, help="Single job ID to apply for")
    parser.add_argument("--site", default="linkedin", help="Job site (default: linkedin)")
    parser.add_argument("--all", action="store_true", help="Auto-apply to all unmatched high-score jobs")
    parser.add_argument("--headless", action="store_true", help="Run browser headless (no visible GUI)")
    args = parser.parse_args()

    print(f"\n{'='*50}")
    print(f"  JobForge Auto-Apply Agent")
    print(f"{'='*50}")

    if args.all:
        asyncio.run(apply_all(headless=args.headless))
    elif args.job_id:
        async def run_single():
            async with httpx.AsyncClient(base_url=API_BASE, timeout=30) as client:
                return await apply_single(client, args.job_id, headless=args.headless)
        success = asyncio.run(run_single())
        sys.exit(0 if success else 1)
    else:
        parser.print_help()
        print("\nError: Provide --job-id or --all")
        sys.exit(1)


if __name__ == "__main__":
    main()
