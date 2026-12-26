"""TestCraft: automated QA for web games and assets. Browser work is Playwright + Chromium
(core/web/testcraft.mjs); image comparison, asset integrity and reports are Python. Every run writes
a JSON report and a self-contained HTML report next to its screenshots."""
import html, json, os, re, socket, subprocess, sys, base64, urllib.parse
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
from core import media, runners, validate as V, webpages
from core.contract import StudioError, Blocked
import importlib.util as _ilu
_spec = _ilu.spec_from_file_location("gitcraft_testcraft_findings", os.path.join(HERE, "findings.py")); TF = _ilu.module_from_spec(_spec); _spec.loader.exec_module(TF)

VIEWPORTS = {"desktop": {"name": "desktop", "width": 1280, "height": 720}, "laptop": {"name": "laptop", "width": 1440, "height": 900},
             "phone": {"name": "phone", "device": "iPhone 13"}, "phone_landscape": {"name": "phone_landscape", "device": "iPhone 13 landscape"},
             "android": {"name": "android", "device": "Pixel 7"}, "tablet": {"name": "tablet", "device": "iPad (gen 7)"}}


def _is_url(t): return isinstance(t, str) and bool(re.match(r"^https?://", t))


def _running(t):
    """A running app (a server-rendered app has no folder to serve): a local address that answers, or a reasoned refusal."""
    u = urllib.parse.urlparse(t); port = u.port or (443 if u.scheme == "https" else 80)
    if u.hostname not in ("localhost", "127.0.0.1", "::1"):
        raise StudioError(f"{u.hostname} is not a local address", hint="TestCraft tests a folder or a locally running app; a deployment is checked by verify-live")
    s = socket.socket(socket.AF_INET6 if u.hostname == "::1" else socket.AF_INET); s.settimeout(3)
    try: s.connect((u.hostname, port))
    except PermissionError:
        raise Blocked(f"the GITCRAFT sandbox blocks TCP to port {port} (no network by default)",
                      install=f"export GITCRAFT_ALLOW_LOCAL_PORTS={port} before starting Claude Code (then /mcp)", alternatives=["run studio/cli.py outside the sandbox"])
    except OSError as e: raise StudioError(f"nothing answers at {u.hostname}:{port} ({e.strerror or e})", hint="start the app and retry")
    finally: s.close()
    return t.rstrip("/")


def _target(ctx, p):
    t = ctx.need(p["target"], "target")
    if os.path.isdir(t): return t, p.get("entry") or "index.html"
    return os.path.dirname(t), os.path.basename(t)


def _img_stats(path):
    from PIL import Image
    a = np.asarray(Image.open(path).convert("RGB"), float) / 255
    return {"std": round(float(a.std()), 4), "distinct_colours": int(len(np.unique((a * 31).astype(int).reshape(-1, 3), axis=0)))}


def _browser(ctx, p, steps=None, perf_ms=0, record=False):
    if _is_url(p["target"]): where = {"url": _running(p["target"]), "entry": (p.get("entry") or "/")}
    else:
        root, entry = _target(ctx, p); where = {"root": root, "entry": entry}
    ctx.used("playwright", "chromium")
    vps = [VIEWPORTS[v] if isinstance(v, str) else v for v in p["viewports"]]
    return runners.node("testcraft.mjs", {**where, "out_dir": ctx.out_dir, "viewports": vps, "wait_ms": p["wait_ms"],
                                          "steps": steps or [], "perf_ms": perf_ms, "cpu_throttle": p.get("cpu_throttle") or 1, "record_video": record},
                        timeout=120 + len(vps) * (60 + perf_ms / 1000) * max(1, p.get("cpu_throttle") or 1))["results"]


def _report(ctx, title, sections, checks, footer="Playwright + Chromium"):
    """Self-contained HTML report (screenshots inlined as data URIs, scaled). A section shows `table` ({"head": [...],
    "rows": [[...]]}) when it has one, else its `data` as JSON."""
    from PIL import Image
    import io
    def thumb(p):
        im = Image.open(p).convert("RGB"); im.thumbnail((480, 480)); b = io.BytesIO(); im.save(b, "JPEG", quality=80)
        return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()
    ok = all(c["ok"] for c in checks)
    lab = lambda c: c["category"].upper() if c.get("category") in ("unverified", "advisory") else "PASS" if c["ok"] else "FAIL"
    rows = "".join(f"<tr class='{'ok' if c['ok'] else 'bad'}'><td>{lab(c)}</td><td>{html.escape(c['name'])}</td><td><code>{html.escape(json.dumps(c.get('detail'), default=str)[:300])}</code></td></tr>" for c in checks)
    body = ""
    for s in sections:
        imgs = "".join(f"<figure><img src='{thumb(i)}'><figcaption>{html.escape(os.path.basename(i))}</figcaption></figure>" for i in s.get("images", []) if os.path.exists(i))
        if s.get("table"):
            tb = s["table"]; cell = lambda v: html.escape(v if isinstance(v, str) else json.dumps(v, default=str))
            inner = ("<table class='t'><tr>" + "".join(f"<th>{cell(h)}</th>" for h in tb["head"]) + "</tr>"
                     + "".join("<tr>" + "".join(f"<td>{cell(v)}</td>" for v in row) + "</tr>" for row in tb["rows"]) + "</table>") if tb["rows"] else "<p class='none'>none</p>"
        else:
            inner = f"<pre>{html.escape(json.dumps(s.get('data', {}), indent=1, default=str)[:4000])}</pre>"
        body += f"<section><h2>{html.escape(s['title'])}</h2>{inner}<div class='g'>{imgs}</div></section>"
    page = f"""<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(title)}</title>
<style>body{{font:14px system-ui,sans-serif;margin:16px;background:#f6f7f9;color:#1d2330}}h1{{font-size:20px}}.badge{{padding:2px 8px;border-radius:4px;color:#fff;background:{'#1f8a4c' if ok else '#c0392b'}}}
table{{border-collapse:collapse;width:100%;background:#fff}}td{{border-bottom:1px solid #e3e6ea;padding:6px;vertical-align:top}}tr.bad td:first-child{{color:#c0392b;font-weight:700}}tr.ok td:first-child{{color:#1f8a4c}}
code{{font-size:12px;word-break:break-all}}section{{background:#fff;margin:16px 0;padding:12px;border-radius:6px}}pre{{font-size:12px;overflow:auto;max-height:240px;background:#f0f2f5;padding:8px}}
.t th{{text-align:left;font-size:12px;color:#556;border-bottom:2px solid #e3e6ea;padding:6px}}.t td{{font-variant-numeric:tabular-nums}}section{{overflow-x:auto}}.none{{color:#889}}
.g{{display:flex;flex-wrap:wrap;gap:8px}}figure{{margin:0;max-width:100%}}img{{max-width:100%;border:1px solid #ddd}}figcaption{{font-size:12px;color:#667}}</style></head>
<body><h1>{html.escape(title)} <span class="badge">{'PASS' if ok else 'INCOMPLETE' if all(c.get('category') == 'unverified' for c in checks if not c['ok']) else 'FAIL'} {sum(c['ok'] for c in checks)}/{len(checks)}</span></h1><table>{rows}</table>{body}
<p style="color:#889">GITCRAFT TestCraft · {html.escape(footer)}</p></body></html>"""
    path = ctx.path(f"{ctx.params.get('name') or ctx.action}_report.html"); open(path, "w").write(page); return path


def _console_checks(vp, r, p):
    """The smoke test's console-error policy (core/netclass.py). Never a global ignore:
      * errors the browser raised for requests the harness blocked (no network in tests) are explained, and each
        blocked host becomes an UNVERIFIED check: its integration was not tested here, which is not a defect;
      * errors matched by a documented exception ({pattern, reason, host?}) are listed with their reason;
      * anything else fails the check, or with the deprecated allow_console_errors is an ADVISORY (still listed).
    Page exceptions and missing files are separate checks and are never excepted."""
    from core import netclass
    # a request that failed for a network reason (proxy refusal, DNS, the harness's block) is the sandbox's, not the project's
    net_failed = [q["url"] for q in r.get("failed_requests") or [] if q.get("status") is None and netclass.SANDBOX.search(str(q.get("failure") or ""))]
    cons = netclass.classify_console(r["console_errors"], r.get("console_error_sources"), list(r.get("blocked") or []) + net_failed, p.get("console_error_exceptions"))
    reqs = TF.console_requests({"results": [r]}, vp)
    out = []
    if cons["unexplained"] and p.get("allow_console_errors"):
        out.append({"name": f"{vp}: no console errors", "ok": True, "category": "advisory",
                    "detail": {"unexplained (allow_console_errors: reported, not ignored)": cons["unexplained"][:3]}})
    else:
        out.append({"name": f"{vp}: no console errors", "ok": not cons["unexplained"],
                    "detail": cons["unexplained"][:3] or ({"explained": [e["text"][:120] for e in cons["sandbox"] + cons["excepted"]][:4]} if cons["sandbox"] or cons["excepted"] else []),
                    # the URL, method and failure of every request that failed (a console error alone names no URL)
                    "requests": [{k: q.get(k) for k in ("url", "method", "type", "status", "failure", "environment") if q.get(k) is not None} for q in reqs][:10]})
    if cons["excepted"]:
        out.append({"name": f"{vp}: console errors covered by documented exceptions", "ok": True, "category": "advisory",
                    "detail": [f"{e['text'][:100]} — {e['reason']}" for e in cons["excepted"]][:5]})
    if cons["refused_exceptions"]:
        out.append({"name": f"{vp}: console-error exceptions are narrow and documented", "ok": False,
                    "detail": [f"{x['why']}: {x['exception']}" for x in cons["refused_exceptions"]][:3]})
    types = {}
    for i, u in enumerate(r.get("blocked") or []):
        h = netclass.host(u)
        if h: types.setdefault(h, set()).add((r.get("blocked_types") or [])[i] if i < len(r.get("blocked_types") or []) else "other")
    for h, ts in sorted(types.items()):
        if ts & DEPENDENCY_TYPES or "other" in ts:   # data, scripts, sockets: the app depends on it → its integration is unverified
            out.append({"name": f"{vp}: external service {h} verified", "ok": False, "category": "unverified", "cause": "sandbox_network", "host": h,
                        "detail": f"blocked by the test harness (no network here; {', '.join(sorted(ts))}): the integration is not verified here, "
                                  "which is not a defect; verify it in production (verify-live)"})
        else:   # fonts, styles, images, media from a CDN: presentation, not an integration
            out.append({"name": f"{vp}: external resources from {h} loaded", "ok": True, "category": "advisory",
                        "detail": f"blocked by the test harness ({', '.join(sorted(ts))}): not loaded here; the page was checked without them"})
    return out


DEPENDENCY_TYPES = {"fetch", "xhr", "script", "websocket", "eventsource", "document"}


def smoke(ctx, p):
    res = _browser(ctx, p); checks = []; outs = []; sections = []
    for r in res:
        vp = r["viewport"]; st = _img_stats(r["screenshots"][0])
        checks += [{"name": f"{vp}: no page errors", "ok": not r["page_errors"], "detail": r["page_errors"][:3]}] + _console_checks(vp, r, p) + [
                   {"name": f"{vp}: no missing files", "ok": not r["missing"], "detail": r["missing"][:5]},
                   {"name": f"{vp}: renders something (not a blank screen)", "ok": st["std"] > 0.01 and st["distinct_colours"] > 3, "detail": st},
                   {"name": f"{vp}: no horizontal overflow", "ok": r["layout"]["scroll_width"] <= r["layout"]["inner_width"] + 1, "detail": [r["layout"]["scroll_width"], r["layout"]["inner_width"]]}]
        if p["expect_canvas"]: checks.append({"name": f"{vp}: has a sized canvas", "ok": any(w > 0 and h > 0 for w, h in r["layout"]["canvases"]), "detail": r["layout"]["canvases"]})
        if r["blocked"]: ctx.note(f"{vp}: blocked external requests (no network in tests): {r['blocked'][:3]}")
        outs += [{"path": s, "role": f"screenshot:{vp}", "format": "png"} for s in r["screenshots"]]
        sections.append({"title": f"viewport {vp} {r['size']}", "data": {k: r[k] for k in ("load_ms", "layout", "requests", "blocked", "console_errors", "page_errors")}, "images": r["screenshots"]})
    jp = ctx.path(f"{p.get('name') or 'smoke'}_report.json"); json.dump({"results": res, "checks": checks}, open(jp, "w"), indent=1, default=str)
    outs += [{"path": jp, "role": "report", "format": "json"}, {"path": _report(ctx, f"Smoke test: {os.path.basename(p['target'].rstrip('/'))}", sections, checks), "role": "report", "format": "html"}]
    return {"outputs": outs, "checks": checks, "results": res}


def play(ctx, p):
    res = _browser(ctx, p, steps=p["steps"], record=p["record_video"]); checks, outs, sections = [], [], []
    for r in res:
        vp = r["viewport"]
        checks.append({"name": f"{vp}: no page errors during play", "ok": not r["page_errors"], "detail": r["page_errors"][:3]})
        checks += [{"name": f"{vp}: {a['name']}", "ok": a["ok"], "detail": a.get("value", a.get("error"))} for a in r["asserts"]]
        if len(r["screenshots"]) >= 2 and p["min_change"] > 0:   # 0 = an app's feature check: its own expect/assert steps are the evidence
            from PIL import Image
            a = np.asarray(Image.open(r["screenshots"][0]).convert("L"), float); b = np.asarray(Image.open(r["screenshots"][-1]).convert("L"), float)
            changed = float((np.abs(a - b) > 8).mean()) if a.shape == b.shape else 1.0
            checks.append({"name": f"{vp}: the screen changed while playing (game responds)", "ok": changed > p["min_change"], "detail": round(changed, 4)})
        outs += [{"path": s, "role": f"screenshot:{vp}", "format": "png"} for s in r["screenshots"]]
        if r.get("video"):
            mp4 = os.path.splitext(r["video"])[0] + ".mp4"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", r["video"], "-c:v", "libx264", "-pix_fmt", "yuv420p", "-vf", "pad=ceil(iw/2)*2:ceil(ih/2)*2", mp4], timeout=300)
            outs += [{"path": r["video"], "role": "capture", "format": "webm"}] + ([{"path": mp4, "role": "capture", "format": "mp4"}] if os.path.exists(mp4) else [])
            ctx.used("ffmpeg")
        sections.append({"title": f"play on {vp}", "data": {"steps": r["steps"], "values": r["values"]}, "images": r["screenshots"]})
    jp = ctx.path(f"{p.get('name') or 'play'}_report.json"); json.dump({"results": res, "checks": checks}, open(jp, "w"), indent=1, default=str)
    outs += [{"path": jp, "role": "report", "format": "json"}, {"path": _report(ctx, "Gameplay test", sections, checks), "role": "report", "format": "html"}]
    return {"outputs": outs, "checks": checks, "values": {r["viewport"]: r["values"] for r in res}}


def perf(ctx, p):
    res = _browser(ctx, p, steps=p.get("steps"), perf_ms=int(p["seconds"] * 1000)); checks, outs, sections = [], [], []
    for r in res:
        pf = r.get("perf") or {}; vp = r["viewport"]
        gpu = pf.get("gpu") or {}; soft = TF.software_renderer(gpu) is not False   # unknown counts as software: never a failure without a GPU
        # under a software rasteriser the frame rate measures the sandbox: environment-limited, UNVERIFIED, never a failure
        env = {"category": "unverified", "cause": "environment_limited", "renderer": gpu.get("renderer")} if soft else {"renderer": gpu.get("renderer")}
        fps_ok, p95_ok = (pf.get("fps") or 0) >= p["min_fps"], (pf.get("frame_ms_p95") or 1e9) <= p["max_p95_ms"]
        checks += [dict({"name": f"{vp}: average FPS ≥ {p['min_fps']}", "ok": fps_ok, "detail": pf.get("fps")}, **(env if not fps_ok else {"renderer": gpu.get("renderer")})),
                   dict({"name": f"{vp}: p95 frame time ≤ {p['max_p95_ms']} ms", "ok": p95_ok, "detail": pf.get("frame_ms_p95")}, **(env if not p95_ok else {"renderer": gpu.get("renderer")})),
                   {"name": f"{vp}: no page errors", "ok": not r["page_errors"], "detail": r["page_errors"][:2]}]
        if p.get("max_heap_mb") and pf.get("heap"): checks.append({"name": f"{vp}: JS heap ≤ {p['max_heap_mb']} MB", "ok": pf["heap"]["used_mb"] <= p["max_heap_mb"], "detail": pf["heap"]})
        if p.get("max_canvas_mb") and pf.get("canvas"): checks.append({"name": f"{vp}: live canvas memory ≤ {p['max_canvas_mb']} MB", "ok": pf["canvas"]["live_mb"] <= p["max_canvas_mb"], "detail": pf["canvas"]})
        outs += [{"path": s, "role": f"screenshot:{vp}", "format": "png"} for s in r["screenshots"]]
        sections.append({"title": f"performance on {vp} ({p['seconds']} s)", "data": pf, "images": r["screenshots"][-1:]})
    if (p.get("cpu_throttle") or 1) > 1:
        ctx.note(f"CPU throttled {p['cpu_throttle']}× (Chromium emulation): an estimate of a slower device, never a measurement on one.")
    for r in res:
        g = (r.get("perf") or {}).get("gpu") or {}
        ctx.note(f"{r['viewport']}: WebGL renderer {g.get('renderer') or 'unknown'} — " + ("software rasterised: frame rate and frame time are environment-limited "
                 "(UNVERIFIED), not failures; only a hardware-rendered run can fail a performance gate (GITCRAFT_WEBGL=hardware)." if TF.software_renderer(g) is not False
                 else "hardware GPU: the frame rate is a real measurement."))
    jp = ctx.path(f"{p.get('name') or 'perf'}_report.json"); json.dump({"results": res, "checks": checks}, open(jp, "w"), indent=1, default=str)
    outs += [{"path": jp, "role": "report", "format": "json"}, {"path": _report(ctx, "Performance profile", sections, checks), "role": "report", "format": "html"}]
    return {"outputs": outs, "checks": checks, "perf": {r["viewport"]: r.get("perf") for r in res}}


def diff_images(a_path, b_path, out_path, threshold=0.1):
    """Per-pixel YIQ colour distance (pixelmatch's perceptual metric, normalised so 1 = the largest
    possible difference); writes a diff image with differing pixels in red."""
    from PIL import Image
    A = np.asarray(Image.open(a_path).convert("RGB"), float) / 255; B = np.asarray(Image.open(b_path).convert("RGB"), float) / 255
    if A.shape != B.shape: return {"same_size": False, "a": list(A.shape), "b": list(B.shape), "mismatch": 1.0}
    yiq = lambda X: np.stack([X @ [0.299, 0.587, 0.114], X @ [0.596, -0.274, -0.322], X @ [0.211, -0.523, 0.312]], -1)
    d = yiq(A) - yiq(B); dist = np.sqrt(0.5053 * d[..., 0] ** 2 + 0.299 * d[..., 1] ** 2 + 0.1957 * d[..., 2] ** 2) / 0.35
    bad = dist > threshold
    out = (np.stack([A.mean(-1)] * 3, -1) * 0.3 + 0.7)
    out[bad] = [1.0, 0.1, 0.3]
    regions = changed_regions(bad)
    for x, y, w, h in regions:   # outline each changed region on the diff image
        out[y:y + h, [x, min(x + w, out.shape[1]) - 1]] = [0.95, 0.75, 0.0]; out[[y, min(y + h, out.shape[0]) - 1], x:x + w] = [0.95, 0.75, 0.0]
    media.to_image(out).save(out_path)
    return {"same_size": True, "mismatch": round(float(bad.mean()), 6), "pixels": int(bad.sum()), "regions": regions, "diff": out_path}


def changed_regions(bad, cell=16, n=8):
    """Bounding boxes [x, y, w, h] (pixels) of the changed areas: the mask on a cell grid, 8-connected cells merged,
    the n largest by changed pixels."""
    H, W = bad.shape; gh, gw = -(-H // cell), -(-W // cell)
    pad = np.zeros((gh * cell, gw * cell), bool); pad[:H, :W] = bad
    cnt = pad.reshape(gh, cell, gw, cell).sum((1, 3)); hot = cnt > 0
    seen = np.zeros_like(hot); boxes = []
    for i0, j0 in zip(*np.nonzero(hot)):
        if seen[i0, j0]: continue
        stack = [(i0, j0)]; seen[i0, j0] = True; cells = []
        while stack:
            i, j = stack.pop(); cells.append((i, j))
            for di in (-1, 0, 1):
                for dj in (-1, 0, 1):
                    a, b = i + di, j + dj
                    if 0 <= a < gh and 0 <= b < gw and hot[a, b] and not seen[a, b]: seen[a, b] = True; stack.append((a, b))
        ii, jj = [c[0] for c in cells], [c[1] for c in cells]
        x, y = min(jj) * cell, min(ii) * cell
        boxes.append((int(sum(cnt[c] for c in cells)), [int(x), int(y), int(min((max(jj) + 1) * cell, W) - x), int(min((max(ii) + 1) * cell, H) - y)]))
    return [b for _, b in sorted(boxes, key=lambda t: -t[0])[:n]]


def visual_diff(ctx, p):
    ctx.used("studio_testcraft"); outs, checks, comps = [], [], []
    if p.get("baseline") and p.get("current"):
        pairs = [(ctx.need(p["baseline"]), ctx.need(p["current"]))]
    else:   # snapshot mode: screenshot the target now and compare against (or create) the baseline folder
        if not p.get("target"): raise StudioError("give baseline + current images, or target + baseline_dir")
        res = _browser(ctx, p); base = os.path.abspath(p.get("baseline_dir") or os.path.join(ctx.out_dir, "baseline")); os.makedirs(base, exist_ok=True)
        pairs = []
        for r in res:
            cur = r["screenshots"][0]; b = os.path.join(base, os.path.basename(cur))
            if not os.path.exists(b) or p["update_baseline"]:
                import shutil; shutil.copy(cur, b); ctx.note(f"baseline {'updated' if p['update_baseline'] else 'created'}: {b}")
            pairs.append((b, cur))
    for b, c in pairs:
        dp = ctx.path(f"diff_{os.path.basename(c)}"); r = diff_images(b, c, dp, p["threshold"]); comps.append(dict(r, baseline=b, current=c, diff=dp))
        outs.append({"path": dp, "role": "diff", "format": "png"})
        checks.append({"name": f"{os.path.basename(c)} matches baseline (≤ {p['max_mismatch'] * 100:.2f}% pixels differ)", "ok": r["same_size"] and r["mismatch"] <= p["max_mismatch"],
                       "detail": dict(r, baseline=b, current=c)})   # the diff image, the changed regions and both images: a finding a person can open
    sections = [{"title": os.path.basename(x["current"]), "data": x, "images": [x["baseline"], x["current"], x["diff"]]} for x in comps]
    outs.append({"path": _report(ctx, "Visual regression", sections, checks), "role": "report", "format": "html"})
    return {"outputs": outs, "checks": checks, "comparisons": comps}


def assets(ctx, p):
    """Open every asset in a folder the way its consumer would; GLBs also go through the Khronos validator."""
    root = ctx.need(p["folder"]); ctx.used("studio_testcraft"); rows = []
    for d, dirs, files in os.walk(root):
        dirs[:] = [x for x in dirs if x not in ("node_modules", ".git")]
        for f in sorted(files):
            pth = os.path.join(d, f); fmt = V.sniff(pth)
            if fmt in ("binary", "text") or f.endswith(".studio.json"): continue
            r = V.check(pth); row = {"path": os.path.relpath(pth, root), "format": fmt, "ok": r["ok"], "error": r.get("error"), "bytes": os.path.getsize(pth)}
            if fmt == "glb" and r["ok"] and p["khronos"]:
                k = webpages.khronos(pth); row["khronos_errors"] = k.get("errors"); row["ok"] = k.get("errors") == 0; ctx.used("gltf_validator")
                if not row["ok"]: row["error"] = (k.get("messages") or [k.get("error")])[:2]
            if fmt in ("png", "jpeg", "webp") and r["ok"] and p["max_texture"]:
                big = max(r["width"], r["height"]) > p["max_texture"]; pot = all((v & (v - 1)) == 0 for v in (r["width"], r["height"]))
                row.update(width=r["width"], height=r["height"], power_of_two=pot)
                if big: row["ok"] = False; row["error"] = f"larger than {p['max_texture']} px"
            rows.append(row)
    bad = [r for r in rows if not r["ok"]]
    jp = ctx.path(f"{p.get('name') or 'assets'}_report.json"); json.dump({"assets": rows}, open(jp, "w"), indent=1)
    checks = [{"name": f"{len(rows)} assets open and validate", "ok": not bad and len(rows) > 0, "detail": bad[:10]}]
    by = {}
    for r in rows: by[r["format"]] = by.get(r["format"], 0) + 1
    outs = [{"path": jp, "role": "report", "format": "json"}, {"path": _report(ctx, f"Asset integrity: {os.path.basename(root)}", [{"title": "by format", "data": by}, {"title": "failures", "data": bad}], checks), "role": "report", "format": "html"}]
    return {"outputs": outs, "checks": checks, "by_format": by, "failures": bad}


def animation(ctx, p):
    """Every clip in a GLB really moves in three.js (frame at t=0 vs mid-clip), or a sprite atlas's frames differ."""
    src = ctx.need(p["input"]); checks, outs = [], []
    if src.lower().endswith(".glb"):
        ctx.used("three")
        info = V.check(src); clips = info.get("animations") or []
        if not clips: raise StudioError("the GLB has no animation clips")
        from PIL import Image
        for i, clip in enumerate(clips):
            a = ctx.path(f"clip{i}_t0.png"); b = ctx.path(f"clip{i}_mid.png")
            js_only = f"if (mixer) {{ mixer.stopAllAction(); const act = mixer.clipAction(gltf.animations[{i}]); act.reset().play(); mixer.update(0.0001); }}"
            r0 = webpages.glb_view(src, a, size=(480, 480), play=0.0001, extra_js=js_only)
            dur = next((c[1] for c in (r0.get("report") or {}).get("clips", []) if c[0] == clip), 1.0)
            js_mid = f"if (mixer) {{ mixer.stopAllAction(); const act = mixer.clipAction(gltf.animations[{i}]); act.reset().play(); mixer.update({dur / 2}); }}"
            webpages.glb_view(src, b, size=(480, 480), play=0.0001, extra_js=js_mid)
            A = np.asarray(Image.open(a).convert("L"), float); B = np.asarray(Image.open(b).convert("L"), float)
            moved = float((np.abs(A - B) > 6).mean())
            checks.append({"name": f"clip '{clip}' plays (pixels change mid-clip)", "ok": moved > 0.001, "detail": {"changed": round(moved, 4), "seconds": dur}})
            outs += [{"path": a, "role": "frame", "format": "png"}, {"path": b, "role": "frame", "format": "png"}]
    else:   # sprite atlas JSON (TexturePacker hash) + image
        meta = json.load(open(src)); img = os.path.join(os.path.dirname(src), meta["meta"]["image"])
        from PIL import Image
        im = np.asarray(Image.open(img).convert("RGBA"), float); frames = []
        for k, f in meta["frames"].items():
            r = f["frame"]; frames.append(im[r["y"]:r["y"] + r["h"], r["x"]:r["x"] + r["w"]])
        diffs = [float(np.abs(frames[i] - frames[i + 1]).mean()) for i in range(len(frames) - 1)]
        empty = [i for i, f in enumerate(frames) if f[..., 3].max() == 0]
        checks += [{"name": "no empty frames", "ok": not empty, "detail": empty[:5]}, {"name": "consecutive frames differ (it animates)", "ok": bool(diffs) and min(diffs) > 0.05, "detail": round(min(diffs), 3) if diffs else None}]
        sheet = ctx.path("frames.png"); media.contact_sheet([media.to_image(f / 255) for f in frames[:16]], sheet, cols=8, cell=96); outs.append({"path": sheet, "role": "preview", "format": "png"})
    jp = ctx.path("animation_report.json"); json.dump({"checks": checks}, open(jp, "w"), indent=1); outs.append({"path": jp, "role": "report", "format": "json"})
    return {"outputs": outs, "checks": checks}


def unit(ctx, p):
    """Run the project's own Vitest (or Jest) suite with JSON output, if the project has one installed."""
    proj = ctx.need(p["project"]); ctx.used("vitest")
    vt = os.path.join(proj, "node_modules", ".bin", "vitest"); jest = os.path.join(proj, "node_modules", ".bin", "jest")
    if os.path.exists(vt): cmd = [vt, "run", "--reporter=json", f"--outputFile={ctx.path('vitest.json')}"]; out = ctx.path("vitest.json")
    elif os.path.exists(jest): cmd = [jest, "--json", f"--outputFile={ctx.path('jest.json')}"]; out = ctx.path("jest.json")
    else: raise StudioError("the project has no Vitest or Jest installed (node_modules/.bin)", hint="npm i -D vitest in the project, then rerun; TestCraft never installs into a project")
    r = subprocess.run(cmd, cwd=proj, capture_output=True, text=True, timeout=p["timeout"])
    d = json.load(open(out)) if os.path.exists(out) else {}
    passed, failed = d.get("numPassedTests", 0), d.get("numFailedTests", 0)
    return {"outputs": [{"path": out, "role": "report", "format": "json"}] if os.path.exists(out) else [],
            "checks": [{"name": "unit tests pass", "ok": r.returncode == 0 and failed == 0, "detail": {"passed": passed, "failed": failed, "exit": r.returncode, "tail": r.stdout[-300:] + r.stderr[-300:]}}]}


def report(ctx, p):
    """Collect every department record (.studio.json) under a folder into one HTML QA report."""
    root = ctx.need(p["folder"]); recs = []
    for d, dirs, files in os.walk(root):
        for f in files:
            if f.endswith(".studio.json"):
                try: recs.append(json.load(open(os.path.join(d, f))))
                except Exception: pass
    checks = [{"name": f"{r['department']}.{r['action']} — {c['name']}", "ok": c["ok"], "detail": c.get("detail")} for r in recs for c in r.get("checks", [])]
    checks += [{"name": f"{r['department']}.{r['action']} status", "ok": r.get("status") == "ok", "detail": r.get("error")} for r in recs]
    sections = [{"title": f"{r['department']} · {r['action']} · {os.path.relpath(r['out_dir'], root)}", "data": {"seconds": r.get("seconds"), "outputs": [o["path"] for o in r.get("outputs", [])][:20]},
                 "images": [os.path.join(r["out_dir"], o["path"]) for o in r.get("outputs", []) if o.get("format") == "png" and ("preview" in (o.get("role") or "") or "screenshot" in (o.get("role") or "") or "render" in (o.get("role") or ""))][:4]} for r in recs]
    return {"outputs": [{"path": _report(ctx, f"GITCRAFT Studio QA: {os.path.basename(root)}", sections, checks), "role": "report", "format": "html"}],
            "checks": [{"name": f"{len(recs)} runs collected", "ok": len(recs) > 0}], "summary": {"runs": len(recs), "checks": len(checks), "failed": sum(not c["ok"] for c in checks)}}


ACTIONS = {"smoke": smoke, "play": play, "perf": perf, "visual_diff": visual_diff, "assets": assets, "animation": animation, "unit": unit, "report": report}

def shots(ctx, p):
    """Capture the product's shot list (docs/visual-direction.md): each named shot reached by its scripted steps and captured
    only once its wait_for holds (real content, not a loading state). A shot that is never reached is reported NOT SEEN with
    the reason and is never offered as evidence; this capture judges nothing, so an unreached shot is information, not a failure."""
    spec = json.load(open(ctx.need(p["shots"], "shot list")))
    shots = [s for s in spec.get("shots") or [] if isinstance(s, dict) and s.get("id")]
    if not shots: raise StudioError("the shot list has no shots", hint="write shots.json as {\"shots\": [{id, name, kind, steps, wait_for}]}")
    if _is_url(p["target"]): where = {"url": _running(p["target"]), "entry": (p.get("entry") or "/")}
    else:
        root, entry = _target(ctx, p); where = {"root": root, "entry": entry}
    ctx.used("playwright", "chromium")
    names = p.get("viewports") or spec.get("viewports") or ["phone", "desktop"]
    vps = [VIEWPORTS[v] if isinstance(v, str) else v for v in names]
    res = runners.node("shots.mjs", {**where, "out_dir": ctx.out_dir, "viewports": vps, "shots": shots}, timeout=90 + len(shots) * len(vps) * 40)["shots"]
    reached = [(s["id"], c["viewport"]) for s in res for c in s["captures"] if c.get("reached")]
    unseen = [f"{s['id']}@{c['viewport']}: {c.get('reason')}" for s in res for c in s["captures"] if not c.get("reached")]
    report = {"schema": "gitcraft-shots/1", "shot_list": os.path.abspath(p["shots"]), "target": p["target"], "viewports": [v["name"] for v in vps], "shots": res,
              "reached": len(reached), "not_seen": unseen}
    jp = ctx.path(f"{p.get('name') or 'shots'}_report.json"); json.dump(report, open(jp, "w"), indent=1)
    outs = [{"path": jp, "role": "shots_report", "format": "json"}]
    outs += [{"path": c["image"], "role": f"shot:{s['id']}@{c['viewport']}", "format": "png"} for s in res for c in s["captures"] if c.get("reached")]
    sections = [{"title": f"{s['id']} ({s.get('kind')})", "data": [{k: c.get(k) for k in ("viewport", "reached", "reason", "ms")} for c in s["captures"]],
                 "images": [c["image"] for c in s["captures"] if c.get("reached")]} for s in res]
    checks = [{"name": "the shot list ran", "ok": True, "detail": f"{len(reached)} reached, {len(unseen)} not seen"}]
    outs.append({"path": _report(ctx, "Shot list", sections, checks), "role": "report", "format": "html"})
    if unseen: ctx.note("not seen (never judged): " + "; ".join(unseen[:8]))
    return {"outputs": outs, "checks": checks, "reached": len(reached), "not_seen": unseen}
ACTIONS["shots"] = shots


# ───────────────────────── silhouettes ─────────────────────────
SIL_EXT = (".png", ".webp")


def silhouette_mask(path, size=64, alpha_threshold=0.25):
    """A sprite's silhouette, normalised so two sprites can be compared whatever their pose on the canvas:
    the opaque pixels (or, for an image without alpha, everything unlike its corner colour), turned so the
    longest axis lies horizontal, cropped to the shape and fitted into a size×size square (aspect kept)."""
    from PIL import Image
    im = Image.open(path).convert("RGBA")
    a = np.asarray(im, float) / 255
    if a[..., 3].min() < 0.99:
        m = a[..., 3] > alpha_threshold
    else:   # no transparency: the background is whatever colour the corners are
        bg = np.median(np.concatenate([a[0, 0:1, :3], a[0, -1:, :3], a[-1, 0:1, :3], a[-1, -1:, :3]]), 0)
        m = np.abs(a[..., :3] - bg).sum(-1) > 0.12
    ys, xs = np.nonzero(m)
    if len(xs) < 8: return None
    # principal axis → horizontal
    cx, cy = xs.mean(), ys.mean()
    cov = np.cov(np.stack([xs - cx, ys - cy]))
    ang = float(np.degrees(np.arctan2(*np.linalg.eigh(cov)[1][:, -1][::-1])))
    mi = Image.fromarray((m * 255).astype(np.uint8)).rotate(ang, resample=Image.BILINEAR, expand=True)
    mm = np.asarray(mi) > 127
    ys, xs = np.nonzero(mm)
    mm = mm[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    h, w = mm.shape; k = size / max(h, w)
    small = Image.fromarray((mm * 255).astype(np.uint8)).resize((max(1, round(w * k)), max(1, round(h * k))), Image.BILINEAR)
    out = np.zeros((size, size), bool); sa = np.asarray(small) > 127
    oy, ox = (size - sa.shape[0]) // 2, (size - sa.shape[1]) // 2
    out[oy:oy + sa.shape[0], ox:ox + sa.shape[1]] = sa
    return out


def silhouette_similarity(a, b):
    """Intersection over union of two normalised silhouettes, at the best of the four ways one can be laid on the other
    (as drawn, mirrored, flipped, turned around), so a creature facing left still matches itself facing right."""
    best = 0.0
    for v in (b, b[:, ::-1], b[::-1, :], b[::-1, ::-1]):
        inter = np.logical_and(a, v).sum(); uni = np.logical_or(a, v).sum()
        best = max(best, float(inter) / max(1, uni))
    return best


def _sil_set(ctx, folder, size, thr):
    names, masks = [], []
    for f in sorted(os.listdir(folder)):
        if not f.lower().endswith(SIL_EXT): continue
        m = silhouette_mask(os.path.join(folder, f), size, thr)
        if m is None: ctx.note(f"{f}: nothing opaque enough to outline; skipped"); continue
        names.append(os.path.splitext(f)[0]); masks.append(m)
    n = len(names)
    S = np.eye(n)
    for i in range(n):
        for j in range(i + 1, n): S[i, j] = S[j, i] = silhouette_similarity(masks[i], masks[j])
    pairs = sorted(([names[i], names[j], round(S[i, j], 4)] for i in range(n) for j in range(i + 1, n)), key=lambda t: -t[2])
    nearest = {names[i]: (names[int(np.argmax(np.where(np.arange(n) == i, -1, S[i])))] if n > 1 else None, round(float(np.max(np.where(np.arange(n) == i, -1, S[i]))), 4) if n > 1 else 0.0) for i in range(n)}
    distinct = {k: round(1 - v[1], 4) for k, v in nearest.items()}
    return {"names": names, "masks": masks, "pairs": pairs, "nearest": nearest, "distinctness": distinct,
            "mean_distinctness": round(float(np.mean(list(distinct.values()))), 4) if distinct else 0.0}


def _sil_sheet(path, names, masks, cols=8, cell=96):
    from PIL import Image, ImageDraw
    rows = max(1, -(-len(names) // cols))
    im = Image.new("RGB", (cols * cell, rows * (cell + 14)), (246, 247, 249)); d = ImageDraw.Draw(im)
    for k, (nm, m) in enumerate(zip(names, masks)):
        x, y = (k % cols) * cell, (k // cols) * (cell + 14)
        tile = Image.fromarray(np.where(m, 30, 246).astype(np.uint8)).resize((cell - 8, cell - 8), Image.NEAREST).convert("RGB")
        im.paste(tile, (x + 4, y + 4)); d.text((x + 4, y + cell - 2), nm[:15], fill=(60, 66, 80))
    im.save(path); return path


def silhouettes(ctx, p):
    """How alike are these creatures, or sprites, in outline alone? Each sprite's silhouette is normalised for
    position, rotation, scale and facing, every pair is compared, and the run reports the most alike pairs, each
    sprite's distinctness (1 − its similarity to its nearest neighbour) and a contact sheet of the silhouettes.
    With `baseline`, the same measurement on an earlier set shows whether a redesign made the cast more distinct."""
    ctx.used("studio_testcraft")
    folder = ctx.need(p["folder"], "folder")
    size, thr, limit = p["size"], p["alpha_threshold"], p["max_similarity"]
    cur = _sil_set(ctx, folder, size, thr)
    if len(cur["names"]) < 2: raise StudioError("need at least two sprites with an outline to compare", hint=f"folder: {folder}")
    outs, checks = [], []
    sheet = _sil_sheet(ctx.path("silhouettes.png"), cur["names"], cur["masks"]); outs.append({"path": sheet, "role": "contact_sheet", "format": "png"})
    top = cur["pairs"][:p["top"]]
    too_alike = [t for t in cur["pairs"] if t[2] > limit]
    checks.append({"name": f"no two silhouettes more than {limit:.0%} alike", "ok": not too_alike, "detail": {"too_alike": too_alike[:20], "most_alike": top[:5]}})
    result = {"count": len(cur["names"]), "mean_distinctness": cur["mean_distinctness"], "most_alike": top, "nearest": cur["nearest"], "distinctness": cur["distinctness"]}
    sections = [{"title": "Silhouettes (normalised)", "data": {"mean_distinctness": cur["mean_distinctness"], "most_alike": top}, "images": [sheet]}]
    if p.get("baseline"):
        base = _sil_set(ctx, ctx.need(p["baseline"], "baseline"), size, thr)
        common = sorted(set(base["names"]) & set(cur["names"]))
        delta = {k: round(cur["distinctness"][k] - base["distinctness"][k], 4) for k in common}
        bsheet = _sil_sheet(ctx.path("silhouettes_baseline.png"), base["names"], base["masks"]); outs.append({"path": bsheet, "role": "contact_sheet", "format": "png"})
        result["baseline"] = {"count": len(base["names"]), "mean_distinctness": base["mean_distinctness"], "most_alike": base["pairs"][:p["top"]], "change_per_sprite": delta}
        checks.append({"name": "the cast is at least as distinct as the baseline", "ok": cur["mean_distinctness"] >= base["mean_distinctness"],
                       "detail": {"baseline": base["mean_distinctness"], "current": cur["mean_distinctness"]}})
        sections.append({"title": "Baseline silhouettes", "data": result["baseline"], "images": [bsheet]})
    jp = ctx.path("silhouettes.json"); json.dump(result, open(jp, "w"), indent=1); outs.append({"path": jp, "role": "report", "format": "json"})
    outs.append({"path": _report(ctx, "Silhouette distinctness", sections, checks), "role": "report", "format": "html"})
    return {"outputs": outs, "checks": checks, **result}


ACTIONS["silhouettes"] = silhouettes


# ───────────────────────── playthroughs ─────────────────────────
_pspec = _ilu.spec_from_file_location("gitcraft_testcraft_playthroughs", os.path.join(HERE, "playthroughs.py")); PT = _ilu.module_from_spec(_pspec); _pspec.loader.exec_module(PT)


def _pt_run(proj, command, strategy, seed, seconds, out, timeout):
    """One life through the project's own driver (its autopilot and rules), which writes a trace v1 to PT_OUT."""
    env = dict(os.environ, PT_STRATEGY=str(strategy), PT_SEED=str(seed), PT_SECONDS=str(seconds), PT_OUT=out)
    try:
        r = subprocess.run(command, cwd=proj, env=env, capture_output=True, text=True, timeout=timeout)
        return {"exit": r.returncode, "tail": (r.stdout[-300:] + r.stderr[-300:]).strip()}
    except subprocess.TimeoutExpired:
        return {"exit": None, "tail": f"timed out after {timeout} s"}


def _pt_sections(sm):
    """The report's tables: what a person reads first (bottlenecks, stuck lives, stalls), then each strategy."""
    mm = lambda s: "–" if s is None else f"{s / 60:.1f}"
    strats = list(sm["strategies"])
    secs = [{"title": "Lives: how long each kind of player lasts, and what they score", "table": {
        "head": ["player", "lives", "shortest (s)", "median (s)", "longest (s)", "median score", "best score", "how lives ended"],
        "rows": [[st, d["runs"], *[d["life_s"][k] for k in ("shortest", "median", "longest")], (d["score"] or {}).get("median", "–"), (d["score"] or {}).get("best", "–"),
                  ", ".join(f"{k} {v}" for k, v in d["outcomes"].items() if v)] for st, d in sm["strategies"].items()]}},
            {"title": "Bottlenecks: each stage across strategies (minutes for lives that finished it)", "table": {
        "head": ["stage", "finished / reached", *[f"{st} (median min)" for st in strats], "slowest ÷ fastest", "deaths"],
        "rows": [[b["stage"], f"{b['completed']} / {b['reached']}", *[mm(b["median_s_by_strategy"].get(st)) for st in strats],
                  "–" if b["spread"] is None else f"{b['spread']}×", b["deaths"]] for b in sm["bottlenecks"]]}},
            {"title": "Lives stuck in a stage (unfinished, far longer than the stage usually takes)", "table": {
        "head": ["strategy", "seed", "stage", "minutes there", "usual minutes", "how the life ended"],
        "rows": [[x["strategy"], x["seed"], x["stage"], mm(x["seconds"]), mm(x["typical_s"]), x["outcome"]] for x in sm["stuck"]]}},
            {"title": "Stalls: stretches with no progress while alive (simulated minutes)", "table": {
        "head": ["strategy", "seed", "stage", "windows"],
        "rows": [[x["strategy"], x["seed"], x["stage"], ", ".join(f"{mm(a)}–{mm(b)}" for a, b in x["windows"])] for x in sm["stalls"][:60]]}}]
    for st, d in sm["strategies"].items():
        rows = []
        for name, r in d["stages"].items():
            econ = "; ".join(f"{res} {e['per_min']}/min" + (f" ({', '.join(f'{k} {v:.0%}' for k, v in list(e['sources'].items())[:3])})" if e["sources"] else "")
                             for res, e in r["economy"].items())
            rows.append([name, f"{r['reached']} / {r['of']}", r["completed"], mm(r["reached_at_s"]["median"]),
                         "–" if not r["duration_s"] else f"{mm(r['duration_s']['median'])} / {mm(r['duration_s']['p90'])}",
                         econ or "–", ", ".join(f"{k} {v:.0%}" for k, v in r["low_resource_share"].items()) or "–", mm(r["stall_s"]), r["deaths"]])
        outcomes = ", ".join(f"{k} {v}" for k, v in d["outcomes"].items() if v)
        deaths = "; ".join(f"{stg}: " + ", ".join(f"{c} ×{n}" for c, n in cs.items()) for stg, cs in d["deaths"].items())
        secs.append({"title": f"Strategy {st}: {d['runs']} lives ({outcomes})" + (f"; deaths {deaths}" if deaths else ""), "table": {
            "head": ["stage", "reached", "finished", "reached at (median min)", "time in stage (median / p90 min)", "economy (by source)", "time low on", "stalled (min)", "deaths"],
            "rows": rows}})
    return secs


def playthroughs(ctx, p):
    """Automated lives of a game, stage by stage: completion and time per stage for each strategy, bottlenecks, the
    resource economy by source, causes of death, and lives that stalled. Traces come from a folder, or from the
    project's own driver run for every strategy × seed. A diagnostic instrument: it describes what the autopilot did
    and flags only against thresholds the game supplies; it is not playtesting."""
    from concurrent.futures import ThreadPoolExecutor
    ctx.used("studio_testcraft")
    ctx.note("Simulated (autopilot) evidence: a diagnostic instrument, not a substitute for human playtesting.")
    checks, outs, runs_meta = [], [], []
    if bool(p.get("command")) == bool(p.get("traces")):
        raise StudioError("give either `traces` (a folder of trace files) or `project` + `command` (the game's own driver)")
    if p.get("command"):
        if not p.get("project"): raise StudioError("`command` needs `project`: the game's folder it runs in")
        proj = ctx.need(p["project"], "project")
        command = p["command"] if isinstance(p["command"], list) else str(p["command"]).split()
        jobs = [(st, sd) for st in p["strategies"] for sd in p["seeds"]]
        folder = os.path.join(ctx.out_dir, "traces"); os.makedirs(folder, exist_ok=True)
        path_of = lambda st, sd, tag="": os.path.join(folder, f"{re.sub(r'[^A-Za-z0-9_.-]', '_', str(st))}-{sd}{tag}.jsonl")
        with ThreadPoolExecutor(max_workers=max(1, p["parallel"])) as ex:
            futs = {ex.submit(_pt_run, proj, command, st, sd, p["seconds"], path_of(st, sd), p["timeout"]): (st, sd) for st, sd in jobs}
            for f, (st, sd) in futs.items(): runs_meta.append(dict(f.result(), strategy=st, seed=sd))
        failed = [m for m in runs_meta if m["exit"] != 0]
        checks.append({"name": "the driver ran every strategy × seed", "ok": not failed, "detail": failed[:5] or {"lives": len(jobs)}})
        if p["determinism"] and jobs:
            st, sd = jobs[0]; again = path_of(st, sd, ".repeat")
            _pt_run(proj, command, st, sd, p["seconds"], again, p["timeout"])
            same = os.path.exists(again) and open(again, "rb").read() == open(path_of(st, sd), "rb").read()
            checks.append({"name": f"deterministic: {st} seed {sd} run twice gives the same trace", "ok": same, "detail": {"first": path_of(st, sd), "repeat": again}})
            if os.path.exists(again): os.remove(again)
    else:
        folder = ctx.need(p["traces"], "traces")
    files = sorted(os.path.join(folder, f) for f in os.listdir(folder) if f.endswith(".jsonl")) if os.path.isdir(folder) else [folder]
    runs, bad = [], []
    for f in files:
        recs, problems = PT.read_trace(f)
        if problems: bad.append({"trace": os.path.basename(f), "problems": problems[:3]}); continue
        runs.append(PT.analyse_run(recs, p["stall_seconds"], p.get("low")))
    checks.append({"name": "every trace is valid (run … end, time never goes back)", "ok": not bad and bool(runs), "detail": bad[:10] or {"traces": len(runs)}})
    if not runs: raise StudioError("no valid playthrough traces", hint="the driver must write JSONL trace v1 to $PT_OUT (docs/studio.md, TestCraft playthroughs)")
    summary = PT.summarise(runs, p["outlier_k"])
    th = p.get("thresholds")
    if isinstance(th, str):   # the game's own file, e.g. tests/playthrough.thresholds.json
        tp = th if os.path.isabs(th) or not p.get("project") else os.path.join(p["project"], th)
        try: th = json.load(open(ctx.need(tp, "thresholds")))
        except ValueError as e: raise StudioError(f"thresholds file is not JSON: {e}")
    checks += PT.threshold_checks(summary, th)
    result = {"evidence": "simulated (autopilot)", "lives": len(runs), "games": sorted({str(r["game"]) for r in runs}), **summary}
    jp = ctx.path(f"{p.get('name') or 'playthroughs'}.json"); json.dump({**result, "runs": runs}, open(jp, "w"), indent=1, default=str)
    outs.append({"path": jp, "role": "report", "format": "json"})
    outs.append({"path": _report(ctx, "Playthroughs (simulated, autopilot)", _pt_sections(summary), checks,
                                 footer="simulated autopilot lives: a diagnostic instrument, not a substitute for human playtesting"), "role": "report", "format": "html"})
    return {"outputs": outs, "checks": checks, **{k: result[k] for k in ("evidence", "lives", "games", "bottlenecks", "stuck")},
            "stage_order": summary["stages"], "strategies": summary["strategies"]}


ACTIONS["playthroughs"] = playthroughs
