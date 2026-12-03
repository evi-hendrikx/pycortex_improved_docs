"""Render ``camera_views_animations.gif`` for ``camera_views_animations.rst``.

Drives the WebGL viewer in a headless browser the way a person would: pick a
view under **camera > views**, add it as a keyframe in the animation panel,
repeat, then play the animation (lateral -> inflated -> dorsal -> flat ->
back), so the GIF loops.

Run with the pycortex environment, from anywhere::

    python docs/features/make_camera_views_animations_gif.py

Needs Playwright (``pip install playwright && playwright install chromium``).
"""

import io
import os
import sys
import time

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))  # this repo's cortex

import cortex  # noqa: E402
from cortex.export import headless_viewer  # noqa: E402

SUBJECT = "S1"
OUTFILE = os.path.join(HERE, "camera_views_animations.gif")
VIEWPORT = (1360, 620)
GIF_WIDTH = 960
FRAME_MS = 60
SLOWDOWN = 1.4  # play the whole GIF this many times slower

# (frame, view) keyframes; the last returns to the first so the GIF loops.
# The flat view carries no camera angle, so it is entered and left from the
# dorsal views, which look down on the brain the way the flatmap is seen.
KEYFRAMES = [(0, "lateral_left"), (24, "lateral_right_inflated"),
             (44, "dorsal_inflated"), (64, "flat"), (84, "dorsal_inflated"),
             (100, "dorsal"), (120, "lateral_left")]
PLAY_STEP = 2  # animation frames per GIF frame during playback
FLAT_ZOOM_OUT = 1.45  # camera radius relative to the flat view's framing

HIDE_CHROME = """
#dataopts, #colorlegend, #twodbutton { display: none !important; }
"""

CLICK_MARK = """([x, y]) => {
    const d = document.createElement('div');
    d.className = 'gif-click-mark';
    Object.assign(d.style, {
        position: 'fixed', left: (x - 15) + 'px', top: (y - 15) + 'px',
        width: '30px', height: '30px', borderRadius: '50%',
        border: '3px solid #ffd54a', background: 'rgba(255, 213, 74, 0.35)',
        zIndex: 100000, pointerEvents: 'none'});
    document.body.appendChild(d);
}"""
CLEAR_MARKS = "() => document.querySelectorAll('.gif-click-mark')" \
              ".forEach(e => e.remove())"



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

def smooth_blobs(subject, seed=3, threshold=0.6):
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


class Recorder:
    def __init__(self, handle):
        self.pw = handle._pw_thread
        self.frames, self.durations = [], []

    def page(self, fn):
        return self.pw.run_on_page(fn)

    def js(self, code, arg=None):
        return self.page(lambda page: page.evaluate(code, arg))

    def click(self, locator):
        """Click an element and leave a marker where the click landed."""
        def run(page):
            el = locator(page)
            box = el.bounding_box()
            el.click()
            page.evaluate(CLICK_MARK, [box["x"] + box["width"] / 2,
                                       box["y"] + box["height"] / 2])
        self.page(run)

    def grab(self, ms=FRAME_MS):
        time.sleep(0.08)  # let the viewer draw the frame it was just given
        png = self.page(lambda page: page.screenshot())
        self.frames.append(Image.open(io.BytesIO(png)).convert("RGB"))
        self.durations.append(ms)
        self.js(CLEAR_MARKS)


def save_gif(frames, durations, path, width):
    height = round(frames[0].height * width / frames[0].width)
    out = [f.resize((width, height), Image.LANCZOS) for f in frames]
    # One palette for the whole movie, so colours do not flicker between frames.
    sample = Image.new("RGB", (width, height * 6))
    for i, im in enumerate(out[:: max(1, len(out) // 6)][:6]):
        sample.paste(im, (0, i * height))
    palette = sample.quantize(colors=128, method=Image.Quantize.MEDIANCUT)
    gif = [im.quantize(palette=palette, dither=Image.Dither.NONE) for im in out]
    gif[0].save(path, save_all=True, append_images=gif[1:],
                duration=[round(d * SLOWDOWN) for d in durations],
                loop=0, disposal=1)
    print("wrote %s (%d frames, %.1f MB)" % (path, len(gif),
                                             os.path.getsize(path) / 1e6))


def main():
    vertex = smooth_blobs(SUBJECT)
    params = dict(labels_visible=[], overlays_visible=["rois"])
    with headless_viewer(vertex, params, timeout=180) as handle:
        wait_for_surface(handle)
        rec = Recorder(handle)
        rec.page(lambda page: page.set_viewport_size(
            {"width": VIEWPORT[0], "height": VIEWPORT[1]}))
        rec.page(lambda page: page.add_style_tag(content=HIDE_CHROME))

        # Open Controls > camera > views; fold away "Save image" to make room.
        def title(name):
            return lambda page: page.locator(".dg li.title", has_text=name).first
        rec.page(lambda page: page.get_by_text("Open Controls").click())
        for name in ("camera", "Save image", "views"):
            rec.page(lambda page, name=name: title(name)(page).click())

        def button(name):
            return lambda page: page.get_by_text(name, exact=True)

        def panel_button(cls):
            return lambda page: page.locator("#animpanel ." + cls)

        rec.page(lambda page: button(KEYFRAMES[0][1])(page).click())
        rec.page(lambda page: button("create animation")(page).click())
        rec.js("() => { const p = viewer._animPanel;"
               " p.state.last = %d; p.sync(); }" % KEYFRAMES[-1][0])
        time.sleep(1)
        rec.grab(ms=800)

        # Lay down the keyframes from the views menu.
        for frame, view in KEYFRAMES:
            rec.js("(f) => viewer._animPanel.goToFrame(f)", frame)
            rec.click(button(view))
            rec.grab(ms=550)
            if view == "flat":
                # The flat view fills the window's height; zoom out so the
                # flatmap clears the panels.
                radius = handle.ui.get("camera.radius")[0]
                ui_set(handle, "camera.radius", FLAT_ZOOM_OUT * radius)
                rec.grab(ms=450)
            rec.click(panel_button("anim-add"))
            rec.grab(ms=450)

        # Play it back. The panel's own player runs on the wall clock, which
        # a software renderer cannot keep up with, so step it frame by frame
        # through the same calls.
        rec.js("(f) => viewer._animPanel.goToFrame(f)", 0)
        rec.click(panel_button("anim-play"))
        rec.js("() => { const p = viewer._animPanel; p.stop();"
               " p._el('anim-play').text('stop'); p.status('Playing'); }")
        rec.grab(ms=300)
        for frame in range(PLAY_STEP, KEYFRAMES[-1][0], PLAY_STEP):
            rec.js("""(f) => { const p = viewer._animPanel; p.setFrame(f);
                     p._el('anim-slider').val(f); p._el('anim-frame').val(f); }""",
                   frame)
            rec.grab()
        rec.js("""() => { const p = viewer._animPanel; p.setFrame(p.state.last);
                 p.sync(); p.stop(); p.status('Done'); }""")
        rec.grab(ms=1200)

    save_gif(rec.frames, rec.durations, OUTFILE, GIF_WIDTH)


if __name__ == "__main__":
    main()
