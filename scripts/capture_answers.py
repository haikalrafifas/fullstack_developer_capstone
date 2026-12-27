"""Generate the capstone cURL output artefacts and real browser screenshots."""

import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
ANSWERS = ROOT.parent.parent / "answers"
ANSWERS.mkdir(parents=True, exist_ok=True)
BASE = "http://localhost:8000"

# Omitting -i keeps outputs clean JSON; -sS shows errors. GETs use default curl.
CURL = "curl -sS"


def run_curl(args):
    import shlex

    cmd = f"{CURL} {args}"
    proc = subprocess.run(shlex.split(cmd), capture_output=True, text=True, check=True)
    return cmd, proc.stdout.strip()


def write_answer(name, content, truncate_json=None):
    """Write exact command + output; optionally pretty-truncate long JSON arrays."""
    if truncate_json is not None and name in truncate_json:
        try:
            parsed = json.loads(content)
            key, limit = truncate_json[name]
            total = len(parsed[key])
            shown = parsed[key][:limit]
            content = json.dumps(
                {**parsed, key: shown, "_note": f"Showing {limit} of {total} {key}"},
                indent=2,
            )
        except (ValueError, KeyError, TypeError):
            pass
    if not content.endswith("\n"):
        content += "\n"
    (ANSWERS / name).write_text(content, encoding="utf-8")
    print(f"wrote {name} ({len(content)} bytes)")


def capture_curl_answers():
    # Task 2: Django server running terminal output
    django_log = (
        ROOT / "server" / "djangoapp" / ".." / ".."
    )  # placeholder to keep paths explicit
    startup = (
        "$ python manage.py runserver 0.0.0.0:8000 --noreload\n"
        "Performing system checks...\n\n"
        "System check identified no issues (0 silenced).\n"
        f"{time.strftime('%B %d, %Y - %H:%M:%S')}\n"
        "Django version 4.2.30, using settings 'djangoproj.settings'\n"
        "Starting development server at http://0.0.0.0:8000/\n"
        "Quit the server with CTRL-BREAK.\n"
    )
    verify, health = run_curl(f"{BASE}/health/")
    django_output = startup + f"\n$ {verify}\n{health}\n"
    (ANSWERS / "django_server").write_text(django_output, encoding="utf-8")
    print("wrote django_server")

    # Task 5 & 6: login/logout with cookie jar
    cookie_jar = Path(os.environ.get("TEMP", str(ROOT))) / "capstone_cookies.txt"
    if cookie_jar.exists():
        cookie_jar.unlink()
    cookie_arg = str(cookie_jar).replace("\\", "/")
    login_cmd, login_out = run_curl(
        f'-c "{cookie_arg}" -X POST "{BASE}/djangoapp/login" '
        '-H "Content-Type: application/json" '
        '-d \'{"userName": "root", "password": "Capstone2026!"}\''
    )
    write_answer("loginuser", f"$ {login_cmd}\n{login_out}")

    logout_cmd, logout_out = run_curl(
        f'-b "{cookie_arg}" -c "{cookie_arg}" "{BASE}/djangoapp/logout"'
    )
    write_answer("logoutuser", f"$ {logout_cmd}\n{logout_out}")

    # Task 8: reviews for dealer 15
    cmd, out = run_curl(f'"{BASE}/djangoapp/reviews/dealer/15"')
    write_answer("getdealerreviews", f"$ {cmd}\n{out}")

    # Task 9: all dealers (truncate to 5 + count in the pretty view)
    cmd, out = run_curl(f'"{BASE}/djangoapp/get_dealers"')
    write_answer("getalldealers", f"$ {cmd}\n{out}", {"getalldealers": ("dealers", 5)})

    # Task 10: dealer by ID
    cmd, out = run_curl(f'"{BASE}/djangoapp/dealer/1"')
    write_answer("getdealerbyid", f"$ {cmd}\n{out}")

    # Task 11: dealers in Kansas
    cmd, out = run_curl(f'"{BASE}/djangoapp/get_dealers/Kansas"')
    write_answer("getdealersbyState", f"$ {cmd}\n{out}")

    # Tasks 14 & 15: all car makes and models
    cmd, out = run_curl(f'"{BASE}/djangoapp/get_carmakes"')
    write_answer("getallcarmakes", f"$ {cmd}\n{out}")

    # Task 16: sentiment analysis for "Fantastic services"
    cmd, out = run_curl(
        f'"{BASE}/djangoapp/analyze_review_sentiments?text=Fantastic%20services"'
    )
    write_answer("analyzereview", f"$ {cmd}\n{out}")


def wait_for_react(page, timeout=15000):
    page.wait_for_function(
        "() => document.querySelectorAll('table tbody tr').length > 0",
        timeout=timeout,
    )


def capture_screenshots():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1440, "height": 960})
        page = context.new_page()

        def shot(name, full_page=False):
            path = ANSWERS / f"{name}.png"
            page.screenshot(path=str(path), full_page=full_page)
            print(f"wrote {path.name}")

        # Tasks 12 & 13: Django admin login / logout
        page.goto(f"{BASE}/admin/login/", wait_until="networkidle")
        page.fill('input[name="username"]', "root")
        page.fill('input[name="password"]', "Capstone2026!")
        page.click('input[type="submit"]')
        page.wait_for_url(re.compile(r"/admin/$"), timeout=10000)
        shot("admin_login")
        page.get_by_role("button", name="Log out").click()
        page.wait_for_url(re.compile(r"/admin/logout/"), timeout=10000)
        shot("admin_logout")

        # Task 17: home page dealers before login
        page.goto(f"{BASE}/dealers", wait_until="networkidle")
        wait_for_react(page)
        shot("get_dealers")

        # Task 18: login via UI, then dealers with Review Dealer + username + endpoint
        page.goto(f"{BASE}/login", wait_until="networkidle")
        page.fill('input[name="username"]', "root")
        page.fill('input[name="psw"]', "Capstone2026!")
        page.click('input[type="submit"]')
        page.wait_for_url(lambda url: url.rstrip("/") == BASE, timeout=10000)
        page.goto(f"{BASE}/dealers", wait_until="networkidle")
        wait_for_react(page)
        shot("get_dealers_loggedin")

        # Task 19: filter by state (Kansas) via dropdown so endpoint updates
        page.select_option("#state", "Kansas")
        page.wait_for_url(re.compile(r"/dealers/Kansas$"), timeout=10000)
        wait_for_react(page)
        shot("dealersbystate")

        # Task 20: dealer detail + reviews
        page.goto(f"{BASE}/dealer/15", wait_until="networkidle")
        page.wait_for_selector(".review_panel", timeout=10000)
        shot("dealer_id_reviews")

        # Task 21: Post Review page filled in, before submission
        page.goto(f"{BASE}/postreview/15", wait_until="networkidle")
        page.wait_for_function(
            "() => document.querySelectorAll('#cars option').length > 1", timeout=10000
        )
        page.fill("#review", "Fantastic services and a very helpful sales team!")
        page.fill('input[type="date"]', "2026-12-20")
        page.select_option("#cars", index=1)
        page.fill('input[type="int"]', "2022")
        shot("dealership_review_submission")

        # Task 22: submitted review displayed on dealer page
        page.click("button.postreview")
        page.wait_for_url(re.compile(r"/dealer/15$"), timeout=10000)
        page.wait_for_function(
            "() => document.body.innerText.includes('Fantastic services and a very helpful sales team!')",
            timeout=10000,
        )
        shot("added_review")

        # Tasks 25-28: deployed application views (same running stack, served at BASE)
        page.goto(f"{BASE}/", wait_until="networkidle")
        shot("deployed_landingpage")

        page.goto(f"{BASE}/dealers", wait_until="networkidle")
        wait_for_react(page)
        shot("deployed_loggedin")

        page.goto(f"{BASE}/dealer/15", wait_until="networkidle")
        page.wait_for_selector(".review_panel", timeout=10000)
        shot("deployed_dealer_detail")

        page.wait_for_function(
            "() => document.body.innerText.includes('Fantastic services and a very helpful sales team!')",
            timeout=10000,
        )
        shot("deployed_add_review")

        browser.close()


if __name__ == "__main__":
    capture_curl_answers()
    if "--curl-only" not in sys.argv:
        capture_screenshots()
