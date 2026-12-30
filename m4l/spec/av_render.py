"""AV Render, AV-1 (docs/design/av-1.md 3.2, 7): the master-track device that owns the render window.

- audio: plugin~ -> Audio Delay (delay~, analysis taps before it) -> + Test Pulse beep -> plugout~
- analysis: the master is written into the shared matrices' last row, like an AV Send
- per frame (jit.world draw bang): jit.catch~ waveform, the av_spec master row and av_feat go to
  scene.js, which returns geometry for the scope mesh, the Tracks bars and the spectrogram row
- spectrogram: a jit.gl.pix feedback (GenExpr embedded) scrolls one row per frame
- look: scope, bars, torus and spectrogram draw into `jit.gl.node ---scene @capture 1`; a post
  jit.gl.pix (trails with zoom/rotate, glow, hue drift, chromatic aberration, vignette) turns that
  texture plus its own previous output into the picture on a fullscreen videoplane. The fps text
  and the Test Pulse flash draw on ---av above it, so the flash stays a clean single frame
- window placement (window.js) and frame timing (fps.js) as in the fps gate
"""

import av_common as av

DEVICE = {"name": "AV Render", "dir": "AVRender", "type": "audio_effect", "width": 616}

GEO_VERTS = 4096  # scene.js GEO_VERTS: segment endpoints for @draw_mode lines
BAR_VERTS = 16 * 6

SPECTROGRAM = """// in1: newest spectrum row (512 x 1, levels 0..1), in2: the previous frame
Param cr(0.2);
Param cg(0.8);
Param cb(1.);
rows = 256.;
fresh = sample(in1, vec(norm.x, 0.5)).x;
prev = sample(in2, vec(norm.x, norm.y + 1. / rows));
top = step(1. - 1. / rows, norm.y);
c = vec(fresh * cr, fresh * cg, fresh * cb, 1.);
out1 = mix(prev, c, top);
"""

POST = """hue_rot(c, a) {
	k = vec(0.57735, 0.57735, 0.57735);
	ca = cos(a);
	sa = sin(a);
	return c * ca + cross(k, c) * sa + k * dot(k, c) * (1. - ca);
}

// in1: this frame's scene, in2: the previous output (trails)
Param decay(0.9);
Param zoom(1.003);
Param rot(0.001);
Param glow(0.5);
Param shift(0.01);
Param aberr(0.002);
Param vignette(0.8);

uv = norm - 0.5;
ca = cos(rot);
sa = sin(rot);
fuv = vec(uv.x * ca - uv.y * sa, uv.x * sa + uv.y * ca) / zoom + 0.5;
trail = hue_rot(sample(in2, fuv).xyz, shift) * decay;
off = uv * aberr;
fresh = vec(sample(in1, norm + off).x, sample(in1, norm).y, sample(in1, norm - off).z);
halo = vec(0., 0., 0.);
for (i = 0; i < 8; i += 1) {
	a = i * 0.7853982;
	d = vec(cos(a), sin(a));
	halo += sample(in1, norm + d * 0.006).xyz + sample(in1, norm + d * 0.016).xyz * 0.6;
}
col = max(fresh, trail) + halo * (glow / 12.8);
v = clamp(1. - dot(uv, uv) * vignette * 2., 0., 1.);
out1 = concat(col * v, 1.);
"""

SCENE_ROUTES = ["geox", "geoy", "geo", "barx", "bary", "bars", "srow", "sgram", "post",
                "mesh", "barmesh", "torus", "plane", "pix", "flash"]


def build(p, params, js):
    # -- audio --------------------------------------------------------------------------------
    plugin = p.obj("plugin~", pos=av.at(0, 0))
    plugout = p.obj("plugout~", pos=av.at(0, 8))
    delay_l = p.obj("delay~ 12000 0", pos=av.at(0, 3))
    delay_r = p.obj("delay~ 12000 0", pos=av.at(1, 3))
    sum_l = p.obj("+~", pos=av.at(0, 6))
    sum_r = p.obj("+~", pos=av.at(1, 6))
    plugin.to(delay_l, 0, 0).to(sum_l).to(plugout, 0, 0)
    plugin.to(delay_r, 1, 0).to(sum_r).to(plugout, 0, 1)
    to_samples = p.obj("mstosamps~", pos=av.at(1, 2))
    p.connect(to_samples, 1, delay_l, 1)
    p.connect(to_samples, 1, delay_r, 1)

    # Test Pulse: every second a 30 ms beep at -12 dB after the delay, and one white frame
    metro = p.obj("metro 1000", pos=av.at(2, 2))
    pulse = metro.to(p.obj("t b b", pos=av.at(2, 3)))
    env = pulse.to(p.msg("0.25, 0 30", pos=av.at(2, 4)), 1, 0).to(p.obj("line~", pos=av.at(2, 5)))
    beep = p.obj("*~", pos=av.at(2, 6))
    env.to(beep, 0, 0)
    p.obj("cycle~ 1000", pos=av.at(3, 5)).to(beep, 0, 1)
    beep.to(sum_l, 0, 1)
    beep.to(sum_r, 0, 1)

    # -- analysis of the master (before the delay) ---------------------------------------------
    mono = p.obj("+~", pos=av.at(3, 0))
    plugin.to(mono, 0, 0)
    plugin.to(mono, 1, 1)
    src = mono.to(p.obj("*~ 0.5", pos=av.at(3, 1)))
    row = p.obj(f"sig~ {av.MASTER_ROW}", pos=av.at(3, 2))
    av.declare_matrices(p, col=4)
    av.analysis(p, src, row, col=5)
    catch = p.obj("jit.catch~ 2 @mode 2 @framesize 1024", pos=av.at(4, 4))
    plugin.to(catch, 0, 0)
    plugin.to(catch, 1, 1)

    # -- render --------------------------------------------------------------------------------
    world = p.obj("jit.world ---av @enable 1 @erase_color 0 0 0 1 @fsmenubar 0 @size 960 540",
                  pos=av.at(8, 0), width=360.0)
    fps = p.codebox(js["fps.js"], pos=av.at(8, 2), size=(260.0, 90.0))
    text = p.obj("jit.gl.text ---av @screenmode 1 @position -1.3 0.7 0 @fontsize 18 @color 0.6 1 0.6 1 "
                 "@layer 3 @depth_enable 0", pos=av.at(8, 6), width=360.0)
    world.to(fps, 1, 0)
    fps.to(text, 0, 0)

    scene = p.codebox(js["scene.js"], pos=av.at(10, 2), size=(300.0, 120.0))
    frame = world.to(p.obj("t b b b b", pos=av.at(10, 0)), 1, 0)
    # right to left: waveform, spectrum, features, then draw
    split = frame.to(catch, 3, 0).to(p.obj("t l l", pos=av.at(4, 5)))
    split.to(p.obj("jit.spill @plane 1 @listlength 1024", pos=av.at(4, 6)), 1, 0).to(
        p.obj("prepend wr", pos=av.at(4, 7))).to(scene)
    split.to(p.obj("jit.spill @plane 0 @listlength 1024", pos=av.at(5, 6)), 0, 0).to(
        p.obj("prepend wl", pos=av.at(5, 7))).to(scene)
    spec_read = p.obj("jit.matrix av_spec", pos=av.at(6, 5))
    frame.to(spec_read, 2, 0).to(p.obj(f"jit.spill @offset 0 {av.MASTER_ROW} @listlength {av.SPEC_BINS}",
                                        pos=av.at(6, 6))).to(p.obj("prepend spec", pos=av.at(6, 7))).to(scene)
    feat_read = p.obj("jit.matrix av_feat", pos=av.at(7, 5))
    frame.to(feat_read, 1, 0).to(p.obj(f"jit.spill @listlength {av.FEAT_COLS * av.ROWS}",
                                        pos=av.at(7, 6))).to(p.obj("prepend feat", pos=av.at(7, 7))).to(scene)
    frame.to(scene, 0, 0)

    route = scene.to(p.obj("route " + " ".join(SCENE_ROUTES), pos=av.at(10, 8), width=560.0))
    out = {name: i for i, name in enumerate(SCENE_ROUTES)}

    def filled(name, size, planes, layer_text, x, y_row):
        """jit.fill per plane -> named matrix -> object; returns the drawing object."""
        matrix = p.obj(f"jit.matrix ---{name} 3 float32 {size}", pos=av.at(x, y_row + 2))
        for plane, key in enumerate(planes):
            route.to(p.obj(f"jit.fill ---{name} @plane {plane}", pos=av.at(x + plane, y_row + 1)), out[key], 0)
        drawer = p.obj(layer_text, pos=av.at(x, y_row + 3), width=420.0)
        matrix.to(drawer)
        return matrix, drawer

    # the look: everything below draws into the capture node, the post pass makes the picture
    node = p.obj("jit.gl.node ---av @name ---scene @capture 1 @erase_color 0 0 0 1", pos=av.at(13, 21),
                 width=360.0)
    post = p.gen_pix("jit.gl.pix ---av", POST, pos=av.at(13, 24))
    trails = p.obj("jit.gl.texture ---av", pos=av.at(15, 24))
    order = node.to(p.obj("t l b", pos=av.at(13, 22)))  # previous output first (right inlet), then run
    order.to(trails, 1, 0).to(post, 0, 1)
    order.to(post, 0, 0)
    screen = p.obj("jit.gl.videoplane ---av @transform_reset 1 @layer 1 @depth_enable 0", pos=av.at(13, 26),
                   width=360.0)
    post.to(screen, 0, 0)
    post.to(trails, 0, 0)
    route.to(post, out["post"], 0)

    geo, mesh = filled("geo", GEO_VERTS, ["geox", "geoy"],
                       "jit.gl.mesh ---scene @draw_mode lines @transform_reset 2 @depth_enable 0 @layer 1 "
                       "@color 0.2 0.8 1 1", 10, 9)
    route.to(geo, out["geo"], 0)
    route.to(mesh, out["mesh"], 0)
    bars, bar_mesh = filled("bars", BAR_VERTS, ["barx", "bary"],
                            "jit.gl.mesh ---scene @draw_mode triangles @transform_reset 2 @depth_enable 0 @layer 2 "
                            "@enable 0", 13, 9)
    route.to(bars, out["bars"], 0)
    route.to(bar_mesh, out["barmesh"], 0)
    torus = p.obj("jit.gl.gridshape ---scene @shape torus @dim 96 96 @poly_mode 1 1 @layer 1 @enable 0",
                  pos=av.at(16, 10), width=420.0)
    route.to(torus, out["torus"], 0)
    flash = p.obj("jit.gl.gridshape ---av @shape plane @transform_reset 1 @color 1 1 1 1 @enable 0 @layer 10 "
                  "@depth_enable 0", pos=av.at(16, 11), width=420.0)
    route.to(flash, out["flash"], 0)

    # spectrogram: newest row -> jit.gl.pix (in1) with the previous frame (in2) -> videoplane
    srow = p.obj(f"jit.matrix ---srow 1 float32 {av.SPEC_BINS} 1", pos=av.at(10, 15))
    route.to(p.obj("jit.fill ---srow", pos=av.at(10, 14)), out["srow"], 0)
    pix = p.gen_pix("jit.gl.pix ---av @adapt 0 @dim 512 256", SPECTROGRAM, pos=av.at(10, 17))
    feedback = p.obj("jit.gl.texture ---av @dim 512 256", pos=av.at(12, 18))
    step = route.to(p.obj("t b b", pos=av.at(11, 15)), out["sgram"], 0)
    step.to(feedback, 1, 0).to(pix, 0, 1)  # previous frame first (right inlet), then the new row runs it
    step.to(srow, 0, 0).to(pix, 0, 0)
    route.to(pix, out["pix"], 0)
    plane = p.obj("jit.gl.videoplane ---scene @transform_reset 1 @layer 0 @depth_enable 0 @enable 0",
                  pos=av.at(10, 19), width=420.0)
    pix.to(plane, 0, 0)
    pix.to(feedback, 0, 0)
    route.to(plane, out["plane"], 0)

    # window placement
    window = p.codebox(js["window.js"], pos=av.at(13, 0), size=(300.0, 120.0))
    displays = p.obj("jit.displays", pos=av.at(15, 4))
    window.to(world, 0, 0)
    window.to(displays, 1, 0)
    displays.to(window, 0, 0)
    window.to(p.obj("pipe 250", pos=av.at(14, 5)), 3, 0).to(p.obj("prepend fullscreen", pos=av.at(14, 6))).to(world)

    # -- device view -----------------------------------------------------------------------------
    p.comment("AV Render", pos=av.at(18, 0), presentation=(8, 4, 200, 18), fontsize=11.0)
    status = p.comment("waiting for init", pos=av.at(18, 1), presentation=(464, 24, 148, 36), width=200.0)
    window.to(status, 2, 0)
    readout = p.comment("fps -", pos=av.at(18, 2), presentation=(464, 64, 148, 18), width=200.0)
    fps.to(readout, 1, 0)
    stores = av.param_rows(p, params, [
        ("Display", "display", [(window, 0)]),
        ("Fullscreen", "fullscreen", [(window, 0)]),
        ("Display Link", "displaylink", [(world, 0)]),
        ("Sync", "sync", [(world, 0)]),
        ("Target FPS", "fps", [(world, 0)]),
        ("Audio Delay", None, [(to_samples, 0)]),
        ("Test Pulse", None, [(metro, 0)]),
        ("Main", "main", [(scene, 0)]),
        ("Background", "background", [(scene, 0)]),
        ("Boxes", "boxes", [(scene, 0)]),
        ("Spectrum Range", "range", [(scene, 0)]),
        ("Scope Zoom", "zoom", [(scene, 0)]),
        ("Hue", "hue", [(scene, 0)]),
        ("Intensity", "intensity", [(scene, 0)]),
        ("Decay", "decay", [(scene, 0)]),
        ("Glow", "glow", [(scene, 0)]),
        ("Spin", "spin", [(scene, 0)]),
        ("Color Drift", "drift", [(scene, 0)]),
    ], col=19)
    route.to(p.obj("print AVRender-unrouted", pos=av.at(18, 8)), len(SCENE_ROUTES), 0)
    pulse.to(p.msg("flash", pos=av.at(3, 4)), 0, 0).to(scene)

    # init: after load, re-send every stored value (right outlet first), then start window placement
    start = p.obj("live.thisdevice", pos=av.at(23, 0)).to(p.obj("delay 1000", pos=av.at(23, 1))).to(
        p.obj("t b b", pos=av.at(23, 2)))
    for store in stores:
        start.to(store, 1, 0)
    start.to(p.msg("init", pos=av.at(23, 3)), 0, 0).to(window)
