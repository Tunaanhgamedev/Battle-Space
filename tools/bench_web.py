"""Measure the exported Godot game in Chrome. Requires Playwright, Chrome and psutil."""
import argparse
import contextlib
import csv
import functools
import http.server
import json
import re
import statistics
import threading
import time
from pathlib import Path

import psutil
from playwright.sync_api import sync_playwright


def memory(cdp):
    renderer = total = 0
    for entry in cdp.send("SystemInfo.getProcessInfo")["processInfo"]:
        try:
            rss = psutil.Process(entry["id"]).memory_info().rss
        except psutil.Error:
            continue  # A short-lived process may exit between the two calls.
        total += rss
        if entry["type"] == "renderer":
            renderer += rss
    return renderer, total


def run(browser, url, planet, mode):
    flags = ["--", "--frontline", "--defense", "--army=500,500", "--seed=802",
             f"--planet={planet}", "--perf-detail", "--warm-bench"]
    if mode == "script-grid":
        flags.append("--script-grid")
    if mode == "script-motion":
        flags.append("--script-motion")
    if mode == "js":
        url += "?motion=js"
    page = browser.new_page(viewport={"width": 1280, "height": 720})
    cdp = browser.new_browser_cdp_session()
    markers = {}
    frames_by_zoom = []

    def configure(route):
        html = route.fetch().text()
        init = "new Engine(GODOT_CONFIG)"
        if init not in html:
            raise ValueError("Expected Godot 4.8 HTML template")
        html = html.replace(init, f"new Engine(Object.assign(GODOT_CONFIG,{{args:{json.dumps(flags)}}}))")
        # Count the payload actually crossing the bridge. Skip one-off map uploads
        # and JS views reused inside the module. Works on older exports too.
        hook = """<script>
        if (window.BattleGrid?.createMotion) {
            const make = BattleGrid.createMotion;
            BattleGrid.createMotion = function(...args) {
                const m = make.apply(this,args);
                const info = window.batchBytes = {sent:0, received:0, steps:0, clocks:0};
                for (const key of ['step','scan','settle','march','blasts','flights','drain']) {
                    const fn = m?.[key];
                    if (!fn) continue;
                    m[key] = function(...a) {
                        const r = fn.apply(this,a);
                        for (const v of a) if (typeof v==='string') info.sent += v.length;
                        info.received += r?.byteLength || 0;
                        if (key==='step') {
                            info.steps++;
                            info.clocks += a[1]?.length || 0;
                        }
                        return r;
                    };
                }
                return m;
            };
        }
        </script>"""
        html = html.replace("</head>", hook + "</head>")
        route.fulfill(status=200, content_type="text/html", body=html)

    def record(message):
        tag = message.text.partition(" ")[0]
        if tag == "SAMPLE":
            for line in message.text.splitlines():
                if line.startswith("SAMPLE "):
                    frames_by_zoom.append(tuple(map(float, line.split()[1:])))
            return
        if message.type == "error":
            print(message.text, flush=True)
        if tag in ("FRONT", "BENCH_START", "DEFENSE", "STATS", "PROFILE", "BREAKDOWN", "MOTION"):
            markers[tag] = message.text
            print(message.text, flush=True)

    page.route(url, configure)
    page.on("console", record)
    page.on("pageerror", lambda error: print(error, flush=True))
    start = time.monotonic()
    samples = []
    try:
        page.goto(url, wait_until="domcontentloaded", timeout=90000)
        while time.monotonic() - start < 360:
            page.wait_for_timeout(200)
            if "PROFILE" in markers:
                break
            if "BENCH_START" in markers:
                samples.append(memory(cdp))
        backend, counters, traffic = page.evaluate(
            "() => [window.BattleGrid?.backend, window.BattleGrid?.stats || {}, window.batchBytes || {}]")
    finally:
        page.context.close()
        cdp.detach()
    if not samples or "PROFILE" not in markers or "STATS" not in markers:
        raise RuntimeError(f"No complete measurement for planet {planet}")
    if (f"planet={planet} " not in markers["PROFILE"]
            or "teams=500/500" not in markers["BENCH_START"]
            or "teams=500/500" not in markers.get("DEFENSE", "")):
        raise RuntimeError("Unexpected planet or army size")
    stats = dict(re.findall(r"(\w+)=([\d.]+)", markers["STATS"]))
    start_sim = float(re.search(r"sim=([\d.]+)", markers["BENCH_START"])[1])
    elapsed_sim = round(float(stats["sim_s"]) - start_sim, 3)
    frames = int(re.search(r"frames=(\d+)", markers["PROFILE"])[1])
    motion = re.search(r"travel=(\d+)/(\d+) scans=(\d+)", markers.get("MOTION", ""))
    if mode in ("wasm", "js", "baseline"):
        expected = "wasm" if mode == "baseline" else mode
        if backend != expected or not motion or not int(motion[1]) or not int(motion[3]):
            raise RuntimeError(f"Expected {mode} batches on planet {planet}, got {backend}, {motion}")
        if expected == "wasm":
            combat = ("flights", "shots") if "flights" in counters else ("blasts",)
            weapons = ("steps", "platforms", "banks") if "steps" in counters else ()
            if not all(counters.get(k) for k in ("scan", "march", "settle", *combat, *weapons)):
                raise RuntimeError(f"Incomplete Wasm coverage on planet {planet}: {counters}")
    renderer, total = zip(*samples)
    draws = primitives = ""
    if frames_by_zoom:
        draws = round(statistics.mean(f[4] for f in frames_by_zoom))
        primitives = round(statistics.mean(f[5] for f in frames_by_zoom))
        for low, high in ((0,72),(72,600),(600,4000)):
            band = [f for f in frames_by_zoom if low <= f[0] < high]
            if band:
                print("ZOOM", low, high, len(band), "frame/sim/art us, draws, primitives",
                      *(round(statistics.mean(f[j] for f in band)) for j in range(1,6)), flush=True)
    n = traffic.get("steps", 0)
    return [markers["FRONT"].split()[1], stats["fps"], stats["p95_ms"],
            round(statistics.mean(renderer) / 2**20), round(max(renderer) / 2**20),
            round(max(total) / 2**20), len(samples), frames, elapsed_sim, stats["shots"],
            *(motion.groups() if motion else ("", "", "")), mode,
            *(counters.get(k, "") for k in ("scan", "march", "settle", "blasts", "bytes",
                                           "growths", "flights", "shots", "blocked",
                                           "steps", "platforms", "banks")),
            draws, primitives, *(round(traffic[k]/n) if n else "" for k in ("sent", "received", "clocks"))]


@contextlib.contextmanager
def serve(web):
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(web))
    with http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            yield f"http://127.0.0.1:{server.server_port}/index.html"
        finally:
            server.shutdown()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("web", type=Path, help="Directory containing index.html")
    parser.add_argument("--planet", type=int, choices=range(4), help="Measure a single planet")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--script-grid", action="store_true")
    modes.add_argument("--script-motion", action="store_true",
                        help="Keep JS targeting but disable JS movement, radar and blast batches")
    modes.add_argument("--compare", action="store_true",
                        help="Pair each planet with a script-motion control in the same browser")
    modes.add_argument("--compare-wasm", action="store_true",
                       help="Pair Wasm with the previous JavaScript batches in the same browser")
    modes.add_argument("--baseline", type=Path, help="Pair with an earlier Wasm export directory")
    parser.add_argument("--reverse", action="store_true",
                        help="Reverse each pair to counterbalance warm-up effects in a second run")
    parser.add_argument("--csv", type=Path, default=Path("web-benchmark.csv"))
    args = parser.parse_args()
    order = ["script-grid" if args.script_grid else "script-motion" if args.script_motion else "wasm"]
    if args.compare or args.compare_wasm:
        order.insert(0, "js" if args.compare_wasm else "script-motion")
    if args.baseline:
        if not (args.baseline / "index.html").is_file():
            parser.error("Missing baseline index.html")
        order.insert(0, "baseline")
    if args.reverse:
        if len(order) != 2:
            parser.error("--reverse requires --compare, --compare-wasm or --baseline")
        order.reverse()
    if not (args.web / "index.html").is_file():
        parser.error("Missing index.html")
    baseline = serve(args.baseline) if args.baseline else contextlib.nullcontext()
    with serve(args.web) as url, baseline as old_url, sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome", headless=True, args=[
            "--disable-background-timer-throttling", "--disable-renderer-backgrounding",
            "--enable-webgl", "--ignore-gpu-blocklist", "--disable-extensions"])
        try:
            with args.csv.open("w", newline="", encoding="utf-8") as file:
                writer = csv.writer(file)
                writer.writerow(["planet", "fps", "p95_ms", "renderer_mean_MiB",
                                 "renderer_peak_MiB", "chrome_peak_MiB", "samples",
                                 "frames", "sim_seconds", "shots", "moves_applied",
                                 "moves_submitted", "scans_resolved", "mode", "wasm_scan",
                                 "wasm_march", "wasm_settle", "wasm_blasts", "wasm_bytes", "wasm_growths",
                                 "wasm_flights", "wasm_arrivals", "wasm_blocked",
                                 "wasm_steps", "wasm_platforms", "wasm_banks", "mean_draws", "mean_primitives",
                                 "input_bytes_per_step", "output_bytes_per_step", "clock_bytes_per_step"])
                for planet in range(4) if args.planet is None else [args.planet]:
                    # Alternate which mode gets a warm shader cache first.
                    for mode in (order[::-1] if planet % 2 else order):
                        print(f"Starting {planet} {mode}", flush=True)
                        writer.writerow(run(browser, old_url if mode == "baseline" else url, planet, mode))
                        file.flush()
        finally:
            browser.close()


if __name__ == "__main__":
    main()
