"""Pieces shared by the AV track device specs (docs/design/av-1.md 2, 3.1).

- the named matrices every AV device declares (same name and size, so Jitter shares one matrix),
- the MSP analysis chain that writes one row of them from the audio thread with jit.poke~,
- parameter rows: live.* box + device-view label + an [i]/[f] store that init re-sends.
"""

ROWS = 18          # 0..15 track slots, 16 written by unplaced AV Sends and never read, 17 master
MASTER_ROW = 17    # last row: jit.spill reads from its offset to the end of the matrix
OFF_ROW = 16
FEAT_COLS = 16     # 0 rms, 1 peak, 2 low, 3 mid, 4 high, 5 onset, 6 beat phase, 7 heartbeat, 8 wave head
WAVE_LEN = 2048
SPEC_BINS = 512    # fft~ 1024; bins past 511 mirror 511..1 for real input, so their writes are harmless
FFT_SIZE = 1024

MATRICES = {
    "av_feat": f"jit.matrix av_feat 1 float32 {FEAT_COLS} {ROWS}",
    "av_wave": f"jit.matrix av_wave 1 float32 {WAVE_LEN} {ROWS}",
    "av_spec": f"jit.matrix av_spec 1 float32 {SPEC_BINS} {ROWS}",
}


def at(col, row):
    """Patching position on a 170 x 30 grid (the patcher view is for reading, not the device view)."""
    return (20.0 + 170.0 * col, 20.0 + 30.0 * row)


def declare_matrices(p, col):
    return {name: p.obj(text, pos=at(col, i)) for i, (name, text) in enumerate(MATRICES.items())}


def analysis(p, src, row, col, low=200, high=2000):
    """Write the features, waveform and spectrum of `src` (mono signal, outlet 0) into row `row`
    (a box whose outlet 0 is the row index as a signal). Returns the filters whose cutoff the
    caller may drive: {"low": [...], "high": [...]} lists of svf~ boxes (inlet 1 = cutoff Hz)."""
    r = 0

    def place():
        nonlocal r
        r += 1
        return at(col + (r // 24), r % 24)

    def poke(signal_box, outlet, x):
        poker = p.obj("jit.poke~ av_feat 2 0", pos=place())
        p.connect(signal_box, outlet, poker, 0)
        p.connect(p.obj(f"sig~ {x}", pos=place()), 0, poker, 1)
        p.connect(row, 0, poker, 2)

    rms = src.to(p.obj("average~ 512 rms", pos=place()))
    poke(rms, 0, 0)
    peak = src.to(p.obj("abs~", pos=place())).to(p.obj("slide~ 1 4410", pos=place()))
    poke(peak, 0, 1)
    low_lp = src.to(p.obj(f"svf~ {low} 0.1", pos=place()))
    poke(low_lp.to(p.obj("average~ 512 rms", pos=place())), 0, 2)
    mid_hp = src.to(p.obj(f"svf~ {low} 0.1", pos=place()))
    mid_lp = p.obj(f"svf~ {high} 0.1", pos=place())
    p.connect(mid_hp, 1, mid_lp, 0)
    poke(mid_lp.to(p.obj("average~ 512 rms", pos=place())), 0, 3)
    high_hp = src.to(p.obj(f"svf~ {high} 0.1", pos=place()))
    high_rms = p.obj("average~ 512 rms", pos=place())
    p.connect(high_hp, 1, high_rms, 0)
    poke(high_rms, 0, 4)
    # onset: how far the rms rises above its slow average, held briefly
    slow = rms.to(p.obj("slide~ 2205 2205", pos=place()))
    rise = p.obj("-~", pos=place())
    rms.to(rise, 0, 0)
    slow.to(rise, 0, 1)
    onset = rise.to(p.obj("maximum~ 0", pos=place())).to(p.obj("slide~ 1 4410", pos=place()))
    poke(onset, 0, 5)
    poke(p.obj("plugphasor~", pos=place()), 0, 6)
    poke(p.obj("phasor~ 1", pos=place()), 0, 7)  # heartbeat: AV Render treats a still value as gone
    # waveform ring buffer and its write head
    head = p.obj(f"count~ 0 {WAVE_LEN} 1 1", pos=place())
    wave = p.obj("jit.poke~ av_wave 2 0", pos=place())
    p.connect(src, 0, wave, 0)
    p.connect(head, 0, wave, 1)
    p.connect(row, 0, wave, 2)
    poke(head.to(p.obj(f"/~ {WAVE_LEN}", pos=place())), 0, 8)
    # spectrum: fft~ outlet 2 is the bin index of the sample on outlets 0/1
    fft = src.to(p.obj(f"fft~ {FFT_SIZE} {FFT_SIZE} 0", pos=place()))
    mag = p.obj("cartopol~", pos=place())
    p.connect(fft, 0, mag, 0)
    p.connect(fft, 1, mag, 1)
    spec = p.obj("jit.poke~ av_spec 2 0", pos=place())
    p.connect(mag, 0, spec, 0)
    p.connect(fft, 2, spec, 1)
    p.connect(row, 0, spec, 2)
    return {"low": [low_lp, mid_hp], "high": [mid_lp, high_hp]}


def param_rows(p, params, rows, col, view_x=(8, 80), per_column=7, column_width=152):
    """One live.* parameter per row with a device-view label.

    rows: [(name, message or None, [(box, inlet), ...])]. The parameter's value goes to every
    destination, behind `[prepend message]` when a message is given. An [i]/[f] store keeps the
    last value; returns the stores so init can re-send them (a bang would flip a live.toggle)."""
    by_name = {spec["name"]: spec for spec in params}
    stores = []
    for i, (name, message, destinations) in enumerate(rows):
        spec = by_name[name]
        vx = view_x[0] + column_width * (i // per_column)
        vy = 24 + 20 * (i % per_column)
        p.comment(name, pos=at(col, 2 * i), presentation=(vx, vy, view_x[1] - view_x[0], 18), width=90.0)
        width = 70 if spec["type"] == "enum" else (15 if spec["type"] == "toggle" else 50)
        box = p.param(spec, pos=at(col + 1, 2 * i), presentation=(vx + view_x[1] - view_x[0], vy + 1, width, 15))
        default = spec["items"].index(spec["default"]) if spec["type"] == "enum" else spec["default"]
        store = p.obj(f"{'f' if spec['type'] == 'float' else 'i'} {default}", pos=at(col + 2, 2 * i))
        out = p.obj(f"prepend {message}", pos=at(col + 3, 2 * i)) if message else None
        for source in (box, store):
            if out is None:
                for dst, inlet in destinations:
                    p.connect(source, 0, dst, inlet)
            else:
                p.connect(source, 0, out, 0)
        if out is not None:
            for dst, inlet in destinations:
                p.connect(out, 0, dst, inlet)
        p.connect(box, 0, store, 1)
        stores.append(store)
    return stores
