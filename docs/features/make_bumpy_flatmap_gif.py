"""Render ``bumpy_flatmap.gif`` for ``bumpy_flatmap.rst``.

Drives the WebGL viewer in a headless browser: the brain unfolds into a
flatmap with ``bumpy_flatmap`` on, the relief is switched off and on, and the
flatmap is tilted and its relief exaggerated with ``bumpy_flatmap_scale``.

Run with the pycortex environment, from anywhere::

    python docs/features/make_bumpy_flatmap_gif.py

Needs Playwright (``pip install playwright && playwright install chromium``).
"""

import io
import os
import sys
import time

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))  # this repo's cortex

import cortex  # noqa: E402
from cortex.export import headless_viewer  # noqa: E402
from cortex.export.save_views import default_subject_views  # noqa: E402

SUBJECT = "S1"
OUTFILE = os.path.join(HERE, "bumpy_flatmap.gif")
VIEWPORT = (1000, 640)
GIF_WIDTH = 600
FRAME_MS = 60
SLOWDOWN = 1.4  # play the whole GIF this many times slower

HIDE_CHROME = """
#dataopts, #colorlegend, #twodbutton, .dg { display: none !important; }
"""



def wait_for_surface(handle, timeout=120):
    """Wait until the brain's mesh has loaded and can be driven."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        if handle._pw_thread.run_on_page(lambda page: page.evaluate(
                "() => viewer.surfs.length > 0 &&"
                " viewer.surfs[0].surf.names !== undefined")):
            return
        time.sleep(0.5)
    raise TimeoutError("the viewer's surface did not load")


def ui_set(handle, key, value, attempts=3):
    """``handle.ui.set``, retried when it hits a surface that is still loading.

    Now and then the viewer answers with "this.names is undefined" (seen once
    under ``make html``, not reproduced), so wait for the surface and retry.
    """
    for attempt in range(attempts):
        try:
            return handle.ui.set(key, value)
        except Exception as err:
            if "this.names" not in str(err) or attempt == attempts - 1:
                raise
            wait_for_surface(handle)
            time.sleep(1)

def smooth_blobs(subject, seed=3, threshold=0.8):
    """Smooth random activation, transparent where weak so curvature shows."""
    rng = np.random.default_rng(seed)
    data = []
    for pts, polys in cortex.db.get_surf(subject, "fiducial"):
        surf = cortex.polyutils.Surface(pts, polys)
        x = surf.smooth(rng.standard_normal(len(pts)), factor=20, iterations=4)
        data.append(x / x.std())
    data = np.concatenate(data)
    data[np.abs(data) < threshold] = np.nan
    return cortex.Vertex(data, subject, cmap="RdBu_r", vmin=-2.5, vmax=2.5)


def ease(n):
    """n values from 0 to 1, slow at both ends."""
    t = np.linspace(0, 1, n)
    return t * t * (3 - 2 * t)


class Recorder:
    def __init__(self, handle):
        self.h = handle
        self.pw = handle._pw_thread
        self.frames, self.captions, self.durations = [], [], []

    def set(self, **props):
        for key, value in props.items():
            ui_set(self.h, key.replace("__", ".").format(s=SUBJECT), value)

    def grab(self, caption="", ms=FRAME_MS):
        time.sleep(0.05)  # let the viewer draw the frame it was just given
        png = self.pw.run_on_page(lambda page: page.screenshot())
        self.frames.append(Image.open(io.BytesIO(png)).convert("RGB"))
        self.captions.append(caption)
        self.durations.append(ms)


def caption_font(size):
    for name in ("DejaVuSans.ttf", "Arial.ttf", "Helvetica.ttc"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default(size=size)


def content_box(frame, margin):
    """(left, top, right, bottom) of the non-black part of a frame."""
    rows, cols = np.nonzero(np.asarray(frame).max(axis=2) > 12)
    return (max(cols.min() - margin, 0), max(rows.min() - margin, 0),
            min(cols.max() + margin, frame.width),
            min(rows.max() + margin, frame.height))


def save_gif(frames, captions, durations, path, width, box):
    scale = width / (box[2] - box[0])
    band = 34
    font = caption_font(17)
    out = []
    for frame, text in zip(frames, captions):
        im = frame.crop(box).resize((width, round((box[3] - box[1]) * scale)),
                                    Image.LANCZOS)
        canvas = Image.new("RGB", (im.width, im.height + band))
        canvas.paste(im, (0, 0))
        ImageDraw.Draw(canvas).text((width // 2, im.height + band // 2), text,
                                    font=font, fill=(225, 225, 225), anchor="mm")
        out.append(canvas)
    # One palette for the whole movie, so colours do not flicker between frames.
    sample = Image.new("RGB", (width, out[0].height * 6))
    for i, im in enumerate(out[:: max(1, len(out) // 6)][:6]):
        sample.paste(im, (0, i * im.height))
    palette = sample.quantize(colors=128, method=Image.Quantize.MEDIANCUT)
    gif = [im.quantize(palette=palette, dither=Image.Dither.NONE) for im in out]
    gif[0].save(path, save_all=True, append_images=gif[1:],
                duration=[round(d * SLOWDOWN) for d in durations],
                loop=0, disposal=1)
    print("wrote %s (%d frames, %.1f MB)" % (path, len(gif),
                                             os.path.getsize(path) / 1e6))


def main():
    vertex = smooth_blobs(SUBJECT)
    params = dict(labels_visible=[], overlays_visible=[])
    with headless_viewer(vertex, params, timeout=180) as handle:
        wait_for_surface(handle)
        rec = Recorder(handle)
        rec.pw.run_on_page(lambda page: page.set_viewport_size(
            {"width": VIEWPORT[0], "height": VIEWPORT[1]}))
        rec.pw.run_on_page(lambda page: page.add_style_tag(content=HIDE_CHROME))

        # Compute the relief up front (a few seconds per hemisphere).
        rec.set(**{"surface.{s}.bumpy_flatmap": True})
        time.sleep(10)

        # The flatmap's framing, which every frame is cropped to.
        rec.set(**{"surface.{s}.unfold": 1.0})
        flat = rec.h.send(method="run", params=["window.viewer.fitFlatView", []])[0]
        rec.grab()
        crop = content_box(rec.frames.pop(), margin=14)
        rec.captions.pop(); rec.durations.pop()

        # Folded, in the subject's default lateral_left view.
        lateral = default_subject_views(subject=SUBJECT)["lateral_left"]
        rec.h._set_view(**lateral)
        folded_radius = lateral["camera.radius"]
        time.sleep(1)
        rec.grab("bumpy_flatmap on", ms=900)

        # Unfold: the relief rises over the second half. The camera backs off
        # while the surface inflates and spreads out, ending on the flatmap's
        # framing.
        for u in ease(24)[1:]:
            rec.set(**{"surface.{s}.unfold": float(u),
                       "camera.radius": folded_radius
                       + u * (flat["radius"] - folded_radius)
                       + 0.6 * folded_radius * np.sin(np.pi * u ** 2) ** 2})
            rec.grab("unfold %.2f" % u, ms=70)
        rec.h.send(method="run", params=["window.viewer.fitFlatView", []])
        rec.grab("bumpy_flatmap on", ms=1300)

        # Compare with the plain flatmap.
        for _ in range(2):
            rec.set(**{"surface.{s}.bumpy_flatmap": False})
            rec.grab("bumpy_flatmap off", ms=1000)
            rec.set(**{"surface.{s}.bumpy_flatmap": True})
            rec.grab("bumpy_flatmap on", ms=1000)

        # Tilt to show it is relief, not just shading, and exaggerate it.
        rec.set(**{"surface.{s}.allow_tilt": True})

        def tilt(t):
            rec.set(**{"camera.altitude": 0.1 + 52 * t,
                       "camera.azimuth": 180 + 20 * t})
            rec.grab("allow_tilt on", ms=70)

        for t in ease(14)[1:]:
            tilt(t)
        rec.durations[-1] = 600
        scale0, scale1 = 1.55, 5.0
        for s in np.r_[scale0 + (scale1 - scale0) * ease(10)[1:],
                       scale1 - (scale1 - scale0) * ease(10)[1:]]:
            rec.set(**{"surface.{s}.bumpy_flatmap_scale": float(s)})
            rec.grab("bumpy_flatmap_scale %.2f" % s, ms=80)
            if s == scale1:
                rec.durations[-1] = 700
        for t in ease(14)[::-1][1:]:
            tilt(t)
        rec.durations[-1] = 900

    save_gif(rec.frames, rec.captions, rec.durations, OUTFILE, GIF_WIDTH, crop)


if __name__ == "__main__":
    main()
