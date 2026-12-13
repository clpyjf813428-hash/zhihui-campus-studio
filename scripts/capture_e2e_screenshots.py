"""Headless Microsoft Edge CDP E2E verifier & screenshot capturer.

Verifies:
1. ZhiHui Campus Studio live server (desktop 1440x900 + mobile 320px/375px zero horizontal overflow)
2. Zero browser console errors and zero uncaught page errors
3. Toast safe-zone non-overlap with bottom transport/timecode metadata bar
4. High-DPI screenshots of updated studio themes & rendered deck slides
"""

from __future__ import annotations

import argparse
import asyncio
import base64
import json
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path
from typing import Any

import websockets

REPO_ROOT = Path(__file__).resolve().parents[1]
SCREENSHOTS_DIR = REPO_ROOT / "docs" / "screenshots"
EDGE_CANDIDATES = [
    Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
    Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
]


def find_edge() -> Path:
    for p in EDGE_CANDIDATES:
        if p.is_file():
            return p
    raise FileNotFoundError("Microsoft Edge not found on this machine.")


def find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


class CdpSession:
    def __init__(self, ws_url: str) -> None:
        self.ws_url = ws_url
        self.ws: Any = None
        self._id = 0
        self.console_errors: list[str] = []
        self.page_errors: list[str] = []

    async def __aenter__(self) -> "CdpSession":
        self.ws = await websockets.connect(self.ws_url, max_size=32 * 1024 * 1024)
        await self.send("Page.enable")
        await self.send("Runtime.enable")
        await self.send("Log.enable")
        return self

    async def __aexit__(self, *args: Any) -> None:
        if self.ws:
            await self.ws.close()

    async def send(self, method: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        self._id += 1
        req_id = self._id
        payload = {"id": req_id, "method": method, "params": params or {}}
        await self.ws.send(json.dumps(payload))
        while True:
            raw = await self.ws.recv()
            msg = json.loads(raw)
            if "method" in msg:
                m = msg["method"]
                p = msg.get("params", {})
                if m == "Runtime.exceptionThrown":
                    desc = p.get("exceptionDetails", {}).get("exception", {}).get("description") or str(p)
                    self.page_errors.append(desc)
                elif m == "Runtime.consoleAPICalled" and p.get("type") == "error":
                    args_txt = " ".join(str(a.get("value", a.get("description", ""))) for a in p.get("args", []))
                    self.console_errors.append(args_txt)
                elif m == "Log.entryAdded" and p.get("entry", {}).get("level") == "error":
                    self.console_errors.append(str(p["entry"].get("text", "")))
                continue
            if msg.get("id") == req_id:
                if "error" in msg:
                    raise RuntimeError(f"CDP error in {method}: {msg['error']}")
                return msg.get("result", {})

    async def set_viewport(self, width: int, height: int, scale: float = 1.0) -> None:
        await self.send(
            "Emulation.setDeviceMetricsOverride",
            {"width": width, "height": height, "deviceScaleFactor": scale, "mobile": width < 768},
        )

    async def navigate(self, url: str, wait_sec: float = 1.4) -> None:
        await self.send("Page.navigate", {"url": url})
        await asyncio.sleep(wait_sec)

    async def eval_js(self, expr: str) -> Any:
        res = await self.send(
            "Runtime.evaluate",
            {"expression": expr, "returnByValue": True, "awaitPromise": True},
        )
        return res.get("result", {}).get("value")

    async def screenshot(self, out_path: Path, full_page: bool = False) -> None:
        params: dict[str, Any] = {"format": "png"}
        if full_page:
            params["captureBeyondViewport"] = True
        res = await self.send("Page.captureScreenshot", params)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_bytes(base64.b64decode(res["data"]))


def launch_edge(cdp_port: int, user_data_dir: Path) -> subprocess.Popen:
    edge = find_edge()
    cmd = [
        str(edge),
        "--headless=new",
        "--disable-gpu",
        "--no-first-run",
        "--no-default-browser-check",
        f"--remote-debugging-port={cdp_port}",
        f"--user-data-dir={user_data_dir}",
        "--window-size=1440,900",
        "about:blank",
    ]
    return subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def wait_for_cdp_ws(cdp_port: int, timeout: float = 15.0) -> str:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{cdp_port}/json", timeout=2) as r:
                targets = json.loads(r.read().decode("utf-8"))
                for t in targets:
                    if t.get("type") == "page" and t.get("webSocketDebuggerUrl"):
                        return str(t["webSocketDebuggerUrl"])
        except Exception:
            time.sleep(0.3)
    raise RuntimeError("Edge CDP endpoint did not become ready in time.")


def wait_for_http(url: str, timeout: float = 15.0) -> None:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=2) as r:
                if r.status == 200:
                    return
        except Exception:
            time.sleep(0.3)
    raise RuntimeError(f"Server at {url} did not start in time.")


async def run_studio_e2e() -> dict[str, Any]:
    app_port = find_free_port()
    cdp_port = find_free_port()
    venv_py = REPO_ROOT / ".venv" / "Scripts" / "python.exe"
    py_exe = str(venv_py if venv_py.is_file() else sys.executable)

    server = subprocess.Popen(
        [py_exe, "-m", "uvicorn", "backend.app.main:app", "--host", "127.0.0.1", "--port", str(app_port)],
        cwd=str(REPO_ROOT),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    tmp_profile = Path(tempfile.mkdtemp(prefix="edge_cdp_studio_"))
    edge_proc = launch_edge(cdp_port, tmp_profile)

    try:
        base_url = f"http://127.0.0.1:{app_port}"
        wait_for_http(f"{base_url}/api/health")
        ws_url = wait_for_cdp_ws(cdp_port)

        async with CdpSession(ws_url) as cdp:
            await cdp.set_viewport(1440, 960, scale=1.0)
            await cdp.navigate(base_url, wait_sec=1.6)

            # 1. Capture Dark Studio — 《声纹迷局》
            await cdp.screenshot(SCREENSHOTS_DIR / "studio_dark_anti_fraud.png")

            # 2. Switch to Light Xuan-paper theme & select 《礼乐新生》 (triggers top-center safe-zone toast + form sync!)
            await cdp.eval_js(
                """(() => {
                    const btns = Array.from(document.querySelectorAll('button'));
                    const themeBtn = btns.find(b => b.textContent && b.textContent.includes('宣纸雅白'));
                    if (themeBtn) themeBtn.click();
                    const qiluBtn = btns.find(b => b.textContent && b.textContent.includes('礼乐新生'));
                    if (qiluBtn) qiluBtn.click();
                })()"""
            )
            await asyncio.sleep(0.7)

            # Verify toast does NOT overlap timecode bar & left GeneratorPanel topic synced to 《礼乐新生》
            overlap_check = await cdp.eval_js(
                """(() => {
                    const toast = document.querySelector('.studio-toast');
                    const tc = document.querySelector('.timecode');
                    const ta = document.querySelector('#topic-input');
                    const synced = !!(ta && ta.value && ta.value.includes('泰山'));
                    if (!toast || !tc) return { hasToast: !!toast, hasTimecode: !!tc, overlaps: false, topicSynced: synced };
                    const a = toast.getBoundingClientRect();
                    const b = tc.getBoundingClientRect();
                    const overlaps = !(a.right < b.left || a.left > b.right || a.bottom < b.top || a.top > b.bottom);
                    return { hasToast: true, hasTimecode: true, overlaps, toastTop: a.top, timecodeTop: b.top, topicSynced: synced };
                })()"""
            )
            await cdp.screenshot(SCREENSHOTS_DIR / "studio_light_qilu_ink.png")

            # 3. Switch back to Dark, select 《九秩长征路》 & scroll to inspect editor + upgraded woodblock (with 1934->1936 date!)
            await cdp.eval_js(
                """(() => {
                    const btns = Array.from(document.querySelectorAll('button'));
                    const darkBtn = btns.find(b => b.textContent && b.textContent.includes('墨韵玄黑'));
                    if (darkBtn) darkBtn.click();
                    const lmBtn = btns.find(b => b.textContent && b.textContent.includes('九秩长征路'));
                    if (lmBtn) lmBtn.click();
                    window.scrollTo(0, 290);
                })()"""
            )
            await asyncio.sleep(0.7)
            await cdp.screenshot(SCREENSHOTS_DIR / "studio_woodblock_long_march.png")

            # 4. Switch to 9:16 vertical mode on 《杏坛星火》 & verify ZERO title/watermark overlap (P0-3!)
            await cdp.eval_js(
                """(() => {
                    window.scrollTo(0, 0);
                    const btns = Array.from(document.querySelectorAll('button'));
                    const qyBtn = btns.find(b => b.textContent && b.textContent.includes('杏坛星火'));
                    if (qyBtn) qyBtn.click();
                    const vBtn = btns.find(b => b.textContent && b.textContent.trim() === '9:16');
                    if (vBtn) vBtn.click();
                })()"""
            )
            await asyncio.sleep(0.7)
            vertical_check = await cdp.eval_js(
                """(() => {
                    const badge = document.querySelector('.cinema-ai-badge');
                    const title = document.querySelector('.cinema-title-overlay');
                    if (!badge || !title) return { ok: false };
                    const a = badge.getBoundingClientRect();
                    const b = title.getBoundingClientRect();
                    const overlaps = !(a.right < b.left || a.left > b.right || a.bottom < b.top || a.top > b.bottom);
                    return { ok: !overlaps, overlaps, badgeBottom: a.bottom, titleTop: b.top };
                })()"""
            )
            await cdp.screenshot(SCREENSHOTS_DIR / "studio_vertical_9_16.png")

            # Switch back to 16:9 before compliance drawer capture
            await cdp.eval_js(
                """(() => {
                    const btns = Array.from(document.querySelectorAll('button'));
                    const hBtn = btns.find(b => b.textContent && b.textContent.trim() === '16:9');
                    if (hBtn) hBtn.click();
                    const compBtn = btns.find(b => b.textContent && b.textContent.includes('AI 合规留痕报告'));
                    if (compBtn) compBtn.click();
                })()"""
            )
            await asyncio.sleep(1.0)
            compliance_iframe_ok = await cdp.eval_js("Boolean(document.querySelector('iframe.compliance-iframe'))")
            await cdp.screenshot(SCREENSHOTS_DIR / "studio_compliance_report.png")

            # Close drawer & check mobile 320px and 375px zero horizontal overflow
            await cdp.eval_js(
                """(() => {
                    const btns = Array.from(document.querySelectorAll('button'));
                    const closeBtn = btns.find(b => b.textContent && b.textContent.trim() === '关闭');
                    if (closeBtn) closeBtn.click();
                })()"""
            )
            await asyncio.sleep(0.3)

            mobile_checks: dict[str, Any] = {}
            for vw in (375, 320):
                await cdp.set_viewport(vw, 812, scale=1.0)
                await asyncio.sleep(0.4)
                dims = await cdp.eval_js(
                    "({ innerWidth: window.innerWidth, scrollWidth: document.documentElement.scrollWidth })"
                )
                mobile_checks[f"{vw}px"] = {
                    **dims,
                    "zero_horizontal_scroll": dims["scrollWidth"] <= dims["innerWidth"] + 1,
                }

            # Verify Yiban Light-App embed mode (?embed=yiban) loads cleanly with 0 errors
            await cdp.set_viewport(1280, 820, scale=1.0)
            await cdp.navigate(f"{base_url}/?embed=yiban", wait_sec=1.2)
            yiban_embed_active = await cdp.eval_js(
                "document.querySelector('.studio-shell')?.getAttribute('data-embed') === 'yiban'"
            )

            result = {
                "console_errors": cdp.console_errors,
                "page_errors": cdp.page_errors,
                "toast_overlap_check": overlap_check,
                "vertical_9_16_check": vertical_check,
                "compliance_html_preview": compliance_iframe_ok,
                "yiban_embed_active": yiban_embed_active,
                "mobile_checks": mobile_checks,
            }
            print(json.dumps(result, ensure_ascii=False, indent=2))
            assert len(cdp.console_errors) == 0, f"Console errors: {cdp.console_errors}"
            assert len(cdp.page_errors) == 0, f"Page errors: {cdp.page_errors}"
            assert not overlap_check.get("overlaps"), f"Toast overlapped timecode: {overlap_check}"
            assert overlap_check.get("topicSynced"), f"GeneratorPanel topic did not sync: {overlap_check}"
            assert vertical_check.get("ok"), f"9:16 badge/title overlap: {vertical_check}"
            assert compliance_iframe_ok, "ComplianceDrawer did not default to HTML publication iframe"
            assert yiban_embed_active, "Yiban ?embed=yiban mode did not activate"
            for k, v in mobile_checks.items():
                assert v["zero_horizontal_scroll"], f"Horizontal scroll at {k}: {v}"
            return result
    finally:
        edge_proc.terminate()
        server.terminate()
        try:
            edge_proc.wait(timeout=5)
            server.wait(timeout=5)
        except Exception:
            edge_proc.kill()
            server.kill()


async def capture_deck_previews(slide_indices: list[int]) -> None:
    """Render selected 16:9 slides from deliverables/deck/presentation.html into docs/screenshots/."""
    html_path = REPO_ROOT / "deliverables" / "deck" / "presentation.html"
    if not html_path.is_file():
        raise FileNotFoundError(f"Deck HTML not found: {html_path}")

    cdp_port = find_free_port()
    tmp_profile = Path(tempfile.mkdtemp(prefix="edge_cdp_deck_"))
    edge_proc = launch_edge(cdp_port, tmp_profile)
    try:
        ws_url = wait_for_cdp_ws(cdp_port)
        async with CdpSession(ws_url) as cdp:
            await cdp.set_viewport(1280, 720, scale=1.5)
            file_url = html_path.resolve().as_uri()
            await cdp.navigate(file_url, wait_sec=1.2)

            for idx in slide_indices:
                overflow = await cdp.eval_js(
                    f"""(() => {{
                        const slides = document.querySelectorAll('.slide');
                        slides.forEach((el, i) => {{
                            el.style.display = (i === {idx - 1}) ? 'flex' : 'none';
                        }});
                        window.scrollTo(0, 0);
                        const cur = slides[{idx - 1}];
                        if (!cur) return {{ found: false }};
                        return {{
                            found: true,
                            clientH: cur.clientHeight,
                            scrollH: cur.scrollHeight,
                            clientW: cur.clientWidth,
                            scrollW: cur.scrollWidth,
                        }};
                    }})()"""
                )
                await asyncio.sleep(0.35)
                out_png = SCREENSHOTS_DIR / f"deck_preview_{idx:02d}.png"
                await cdp.screenshot(out_png)
                print(f"[DECK PREVIEW] Slide {idx:02d} -> {out_png.name} | {overflow}")
                assert overflow.get("found"), f"Slide {idx} missing"
                assert overflow["scrollH"] <= overflow["clientH"] + 2, f"Slide {idx} vertical overflow: {overflow}"
                assert overflow["scrollW"] <= overflow["clientW"] + 2, f"Slide {idx} horizontal overflow: {overflow}"
    finally:
        edge_proc.terminate()
        try:
            edge_proc.wait(timeout=5)
        except Exception:
            edge_proc.kill()


def main() -> None:
    parser = argparse.ArgumentParser(description="Headless Edge E2E and screenshot verification.")
    parser.add_argument("--studio", action="store_true", help="Run studio E2E checks & capture studio PNGs.")
    parser.add_argument(
        "--deck",
        type=str,
        default="",
        help="Comma-separated 1-based slide indices to render from presentation.html (e.g. 1,5,10,14,15,16).",
    )
    args = parser.parse_args()

    if args.studio:
        asyncio.run(run_studio_e2e())
    if args.deck:
        indices = [int(x.strip()) for x in args.deck.split(",") if x.strip()]
        asyncio.run(capture_deck_previews(indices))


if __name__ == "__main__":
    main()
