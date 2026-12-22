#!/usr/bin/env python3
"""Renders PNG / GIF assets from the SVGs using headless Chrome (via Playwright) and ffmpeg."""
import os
import shutil
import subprocess
import sys
import tempfile

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.abspath(os.path.join(HERE, "..", "assets"))
W, H = 1280, 420


def url(name):
    return "file://" + os.path.join(ASSETS, name)


def shot_svg(page, name, out, t=None, scale=1, w=W, h=H):
    page.set_viewport_size({"width": w, "height": h})
    page.goto(url(name))
    if t is not None:
        page.evaluate(f"document.documentElement.pauseAnimations();document.documentElement.setCurrentTime({t})")
        page.wait_for_timeout(60)
    page.screenshot(path=out, clip={"x": 0, "y": 0, "width": w, "height": h})


def main(what):
    with sync_playwright() as p:
        b = p.chromium.launch()
        if "frames" in what:
            ctx = b.new_context(viewport={"width": W, "height": H}, device_scale_factor=1)
            pg = ctx.new_page()
            tmp = tempfile.mkdtemp()
            fps, dur = 12, 12
            pg.goto(url("ravens-animated.svg"))
            pg.evaluate("document.documentElement.pauseAnimations()")
            for i in range(fps * dur):
                pg.evaluate(f"document.documentElement.setCurrentTime({i / fps})")
                pg.screenshot(path=f"{tmp}/f{i:04d}.png", clip={"x": 0, "y": 0, "width": W, "height": H})
            pal = f"{tmp}/pal.png"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i", f"{tmp}/f%04d.png",
                            "-vf", "scale=760:-1:flags=lanczos,palettegen=max_colors=80:stats_mode=full", pal], check=True)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i", f"{tmp}/f%04d.png", "-i", pal,
                            "-lavfi", "scale=760:-1:flags=lanczos[x];[x][1:v]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle",
                            "-loop", "0", os.path.join(ASSETS, "ravens-animated.gif")], check=True)
            shutil.rmtree(tmp)
            print("gif done")
        if "stills" in what:
            ctx = b.new_context(viewport={"width": W, "height": H}, device_scale_factor=1.5)
            pg = ctx.new_page()
            shot_svg(pg, "ravens-static.svg", os.path.join(ASSETS, "profile-banner.png"), None, 1.5)
            pg.close()
            ctx2 = b.new_context(viewport={"width": 640, "height": 210}, device_scale_factor=1)
            tmp = tempfile.mkdtemp()
            ts = [0.5, 3.5, 6.5, 9.5]
            for k, t in enumerate(ts):
                pg = ctx.new_page()
                pg.set_viewport_size({"width": W, "height": H})
                pg.goto(url("ravens-animated.svg"))
                pg.evaluate(f"document.documentElement.pauseAnimations();document.documentElement.setCurrentTime({t})")
                pg.wait_for_timeout(60)
                pg.screenshot(path=f"{tmp}/p{k}.png", clip={"x": 0, "y": 0, "width": W, "height": H})
                pg.close()
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{tmp}/p0.png", "-i", f"{tmp}/p1.png", "-i", f"{tmp}/p2.png",
                            "-i", f"{tmp}/p3.png", "-filter_complex",
                            "[0][1]hstack[a];[2][3]hstack[b];[a][b]vstack,scale=1920:-1:flags=lanczos",
                            os.path.join(ASSETS, "ravens-preview.png")], check=True)
            shutil.rmtree(tmp)
            # emblem PNG + avatar PNG (transparent / square)
            pg = b.new_context(viewport={"width": 512, "height": 512}, device_scale_factor=2).new_page()
            pg.goto(url("cd-dvd-emblem.svg"))
            pg.screenshot(path=os.path.join(ASSETS, "cd-dvd-emblem.png"), omit_background=True)
            pg.goto(url("cd-dvd-avatar.svg"))
            pg.screenshot(path=os.path.join(ASSETS, "cd-dvd-avatar.png"))
            print("stills done")
        if "probe" in what:
            ctx = b.new_context(viewport={"width": W, "height": H}, device_scale_factor=1)
            pg = ctx.new_page()
            out = os.environ.get("PROBE_DIR", "/tmp")
            for t in (0.0, 1.3, 2.6):
                pg.goto(url("ravens-animated.svg"))
                pg.evaluate(f"document.documentElement.pauseAnimations();document.documentElement.setCurrentTime({t})")
                pg.wait_for_timeout(60)
                pg.screenshot(path=f"{out}/probe_{t}.png", clip={"x": 0, "y": 0, "width": W, "height": H})
        b.close()


if __name__ == "__main__":
    main(sys.argv[1:] or ["stills", "frames"])
