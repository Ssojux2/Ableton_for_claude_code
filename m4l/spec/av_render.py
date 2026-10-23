"""AV Render, AV-1 step 3: the fps gate device (docs/design/av-1.md 0.7, 11).

Master-track audio effect that owns the `jit.world ---av` window. This first cut only renders a
rotating torus that pulses with the input peak, places the window on the chosen display
(window.js) and reports frame timing (fps.js) in the window and in the device view, so the user
can measure fps at buffer 128/256/512 before the rest of AV-1 is built on M4L Jitter.
"""

DEVICE = {"name": "AV Render", "dir": "AVRender", "type": "audio_effect", "width": 300}


def build(p, params, js):
    # audio: straight through (Audio Delay comes in step 6); a peak follower drives the test scene
    plugin = p.obj("plugin~", pos=(20, 20))
    plugout = p.obj("plugout~", pos=(20, 300))
    plugin.to(plugout, 0, 0)
    plugin.to(plugout, 1, 1)
    peak = p.obj("peakamp~ 33", pos=(140, 60))
    plugin.to(peak, 0, 0)
    to_level = peak.to(p.obj("prepend level", pos=(140, 90)))

    # render
    world = p.obj("jit.world ---av @enable 1 @erase_color 0 0 0 1 @fsmenubar 0 @size 960 540",
                  pos=(420, 300))
    grid = p.obj("jit.gl.gridshape ---av @shape torus @dim 96 96 @poly_mode 1 1 @color 0.2 0.8 1 1",
                 pos=(420, 420))
    text = p.obj("jit.gl.text ---av @screenmode 1 @position -1.3 0.7 0 @fontsize 18 @color 0.6 1 0.6 1",
                 pos=(420, 390))
    fps = p.codebox(js["fps.js"], pos=(140, 130), size=(260, 120))
    to_level.to(fps)
    world.to(fps, 1, 0)  # draw bang, once per frame
    fps.to(text, 0, 0)
    fps.to(grid, 2, 0)

    # window placement
    window = p.codebox(js["window.js"], pos=(420, 20), size=(300, 120))
    displays = p.obj("jit.displays", pos=(740, 60))
    window.to(world, 0, 0)
    window.to(displays, 1, 0)
    displays.to(window, 0, 0)
    window.to(p.obj("pipe 250", pos=(560, 200)), 3, 0).to(p.obj("prepend fullscreen", pos=(560, 230))).to(world)

    # parameters (presentation = device view)
    by_name = {spec["name"]: spec for spec in params}
    p.comment("AV Render  ·  AV-1 fps test", pos=(20, 520), presentation=(8, 4, 240, 18), fontsize=11.0)
    rows = [("Display", "prepend display", window), ("Fullscreen", "prepend fullscreen", window),
            ("Display Link", "prepend displaylink", world), ("Sync", "prepend sync", world),
            ("Target FPS", "prepend fps", world)]
    # Each value is also kept in an [i]/[f] store that init re-sends: banging a live.toggle flips it,
    # so the parameters themselves are never banged (docs/api-findings.md, AV section).
    stores = []
    for i, (name, route, dst) in enumerate(rows):
        spec, y = by_name[name], 26 + 20 * i
        p.comment(name, pos=(20, 560 + 30 * i), presentation=(8, y, 70, 18), width=80.0)
        box = p.param(spec, pos=(110, 560 + 30 * i), presentation=(80, y + 1, 70 if i == 0 else 44, 15))
        default = spec["items"].index(spec["default"]) if spec["type"] == "enum" else spec["default"]
        store = p.obj(f"{'f' if spec['type'] == 'float' else 'i'} {default}", pos=(180, 560 + 30 * i))
        prepend = p.obj(route, pos=(240, 560 + 30 * i))
        box.to(prepend).to(dst)
        box.to(store, 0, 1)
        store.to(prepend)
        stores.append(store)

    status = p.comment("waiting for init", pos=(560, 120), presentation=(160, 26, 136, 36), width=200.0)
    window.to(status, 2, 0)
    readout = p.comment("fps -", pos=(140, 260), presentation=(160, 66, 136, 18), width=200.0)
    fps.to(readout, 1, 0)

    # init: after load, re-send every stored value (right outlet fires first), then start placement
    this = p.obj("live.thisdevice", pos=(740, 120))
    start = this.to(p.obj("delay 1000", pos=(740, 150))).to(p.obj("t b b", pos=(740, 180)))
    for store in stores:
        start.to(store, 1, 0)
    start.to(p.msg("init", pos=(740, 210)), 0, 0).to(window)
