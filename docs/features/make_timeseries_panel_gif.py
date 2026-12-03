"""Render ``timeseries_panel.gif`` for ``timeseries_panel.rst``.

Drives the WebGL viewer in a headless browser on the data of the gallery
example ``examples/timeseries/encoding_model_timeseries.py``: open the
timeseries panel, click a voxel, tick the actual response and a stimulus
reference trace, drag along the plot so the brain follows, then click a voxel
tuned to the other stimulus.

Run with the pycortex environment, from anywhere::

    python docs/features/make_timeseries_panel_gif.py

Needs Playwright (``pip install playwright && playwright install chromium``).
"""

import io
import os
import runpy
import sys
import time

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, REPO)  # this repo's cortex

import cortex  # noqa: E402
from cortex.export import headless_viewer  # noqa: E402

EXAMPLE = os.path.join(REPO, "examples", "timeseries",
                       "encoding_model_timeseries.py")
OUTFILE = os.path.join(HERE, "timeseries_panel.gif")
VIEWPORT = (1000, 760)
GIF_WIDTH = 760
FRAME_MS = 80
SLOWDOWN = 1.4  # play the whole GIF this many times slower
SCRUB_FRAMES = 32  # GIF frames spent dragging across the whole run

HIDE_CHROME = """
#colorlegend, #twodbutton, #mouseover_value, .dg { display: none !important; }
"""
# A trace's checkbox in the panel, by the trace's name.
CHECKBOX = "span:has(> span:text-is('%s')) input[type=checkbox]"

CLICK_MARK = """([x, y]) => {
    const d = document.createElement('div');
    d.className = 'gif-click-mark';
    Object.assign(d.style, {
        position: 'fixed', left: (x - 13) + 'px', top: (y - 13) + 'px',
        width: '26px', height: '26px', borderRadius: '50%',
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

def example_volumes():
    """The example's data dict, without opening its viewer."""
    webshow = cortex.webshow
    cortex.webshow = lambda *args, **kwargs: None
    try:
        namespace = runpy.run_path(EXAMPLE)
    finally:
        cortex.webshow = webshow
    return namespace["volumes"], namespace["block"]


class Recorder:
    def __init__(self, handle):
        self.pw = handle._pw_thread
        self.frames, self.durations = [], []

    def page(self, fn):
        return self.pw.run_on_page(fn)

    def js(self, code, arg=None):
        return self.page(lambda page: page.evaluate(code, arg))

    def mark(self, x, y):
        self.js(CLICK_MARK, [x, y])

    def click_at(self, x, y):
        self.page(lambda page: page.mouse.click(x, y))
        self.mark(x, y)

    def click(self, selector):
        def run(page):
            el = page.locator(selector).first
            box = el.bounding_box()
            el.click()
            return box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
        self.mark(*self.page(run))

    def screenshot(self):
        time.sleep(0.08)  # let the viewer draw the frame it was just given
        png = self.page(lambda page: page.screenshot())
        return Image.open(io.BytesIO(png)).convert("RGB")

    def grab(self, ms=FRAME_MS):
        self.frames.append(self.screenshot())
        self.durations.append(ms)
        self.js(CLEAR_MARKS)

    def pick(self, x, y, timeout=30):
        """Click the brain, and wait for the panel to plot that voxel."""
        before = self.js("() => viewer.tsplot.label")
        self.click_at(x, y)
        deadline = time.time() + timeout
        while time.time() < deadline:
            if self.js("(old) => viewer.tsplot._xmap !== null &&"
                       " viewer.tsplot.label !== old", before):
                time.sleep(0.3)
                return
            time.sleep(0.2)
        raise TimeoutError("the timeseries panel did not plot the voxel at "
                           "(%d, %d)" % (x, y))


def redness(image, height):
    """How red each pixel of the brain canvas is, smoothed over blobs."""
    im = np.asarray(image, dtype=float)[:height]
    red = im[..., 0] - (im[..., 1] + im[..., 2]) / 2
    return ndimage.uniform_filter(red, 25)


def save_gif(frames, durations, path, width):
    height = round(frames[0].height * width / frames[0].width)
    out = [f.resize((width, height), Image.LANCZOS) for f in frames]
    # One palette for the whole movie, so colours do not flicker between frames.
    sample = Image.new("RGB", (width, height * 6))
    for i, im in enumerate(out[:: max(1, len(out) // 6)][:6]):
        sample.paste(im, (0, i * height))
    palette = sample.quantize(colors=96, method=Image.Quantize.MEDIANCUT)
    gif = [im.quantize(palette=palette, dither=Image.Dither.NONE) for im in out]
    gif[0].save(path, save_all=True, append_images=gif[1:],
                duration=[round(d * SLOWDOWN) for d in durations],
                loop=0, disposal=1)
    print("wrote %s (%d frames, %.1f MB)" % (path, len(gif),
                                             os.path.getsize(path) / 1e6))


def main():
    volumes, block = example_volumes()
    params = dict(labels_visible=[], overlays_visible=["rois"])
    with headless_viewer(volumes, params, timeout=180) as handle:
        wait_for_surface(handle)
        rec = Recorder(handle)
        rec.page(lambda page: page.set_viewport_size(
            {"width": VIEWPORT[0], "height": VIEWPORT[1]}))
        rec.page(lambda page: page.add_style_tag(content=HIDE_CHROME))

        # The predicted responses, on the flatmap, with the panel open.
        rec.js("() => viewer.setData('predicted')")
        time.sleep(3)
        rec.js("() => viewer.applyView(viewopts.saved_views.S1.flat)")
        rec.js("() => viewer.toggleTimeseries()")
        time.sleep(2)
        rec.js("() => viewer.fitFlatView()")
        ui_set(handle, "camera.radius", 1.1 * handle.ui.get("camera.radius")[0])
        brain_h = rec.js("() => document.getElementById('brain').height"
                         " / window.devicePixelRatio")

        # Find a blob tuned to each stimulus: red late in a stimulus 1 block,
        # and not late in a stimulus 2 block, and the other way round.
        def red_at(frames):
            out = 0
            for f in frames:
                rec.js("(f) => viewer.seekFrame(f)", int(f))
                time.sleep(0.6)
                out = out + redness(rec.screenshot(), int(brain_h))
            return out
        late = np.array([0, 3 * block, 6 * block]) + int(0.8 * block)
        red1, red2 = red_at(late), red_at(late + block)
        pick1 = np.unravel_index(np.argmax(red1 - red2), red1.shape)[::-1]
        pick2 = np.unravel_index(np.argmax(red2 - red1), red1.shape)[::-1]

        # A tighter colour range than the example's, so the blobs visibly
        # pulse; set after finding them, which saturation would confuse.
        rec.js("() => viewer.setVminmax(-1, 1)")
        rec.js("(f) => viewer.seekFrame(f)", int(late[0]))
        rec.grab(ms=1100)

        # Click a stimulus 1 voxel; its predicted timecourse appears.
        rec.pick(*map(float, pick1))
        rec.grab(ms=1200)

        # Add the actual response and the stimulus 1 reference trace.
        for name in ("actual", "stimulus 1"):
            rec.click(CHECKBOX % name)
            time.sleep(0.4)
            rec.grab(ms=1000)

        # Drag along the plot; the brain follows.
        geom = rec.js("""() => { const t = viewer.tsplot;
                     const r = t.canvas.getBoundingClientRect();
                     return [r.left + t._xmap.x0, t._xmap.w,
                             r.top + r.height / 2]; }""")
        x0, w, y = geom
        xs = x0 + w * np.linspace(0, 1, SCRUB_FRAMES)
        rec.page(lambda page: page.mouse.move(float(xs[0]), y))
        rec.page(lambda page: page.mouse.down())
        for x in xs:
            rec.page(lambda page, x=x: page.mouse.move(float(x), y))
            rec.mark(float(x), y)
            rec.grab()
        rec.page(lambda page: page.mouse.up())
        rec.durations[-1] = 700

        # Click a stimulus 2 voxel; the panel follows. Swap the reference.
        rec.js("(f) => viewer.seekFrame(f)", int(late[0] + block))
        rec.pick(*map(float, pick2))
        rec.grab(ms=1300)
        for name, ms in (("stimulus 2", 700), ("stimulus 1", 2200)):
            rec.click(CHECKBOX % name)
            time.sleep(0.4)
            rec.grab(ms=ms)

    save_gif(rec.frames, rec.durations, OUTFILE, GIF_WIDTH)


if __name__ == "__main__":
    main()
