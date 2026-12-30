"""AV Send (docs/design/av-1.md 3.1, 3.2): per-track analysis for AV Render.

Audio passes straight through. A mono tap (after Gain and Send) is analysed on the audio thread
and written with jit.poke~ into row `slot - 1` of the shared av_feat / av_wave / av_spec matrices;
send.js picks the row (Slot 0 = Auto from the track index).
"""

import av_common as av

DEVICE = {"name": "AV Send", "dir": "AVSend", "type": "audio_effect", "width": 300}


def build(p, params, js):
    plugin = p.obj("plugin~", pos=av.at(0, 0))
    plugout = p.obj("plugout~", pos=av.at(0, 3))
    plugin.to(plugout, 0, 0)
    plugin.to(plugout, 1, 1)

    mono = p.obj("+~", pos=av.at(1, 0))
    plugin.to(mono, 0, 0)
    plugin.to(mono, 1, 1)
    gain = mono.to(p.obj("*~ 0.5", pos=av.at(1, 1))).to(p.obj("*~ 1.", pos=av.at(1, 2)))
    enable = gain.to(p.obj("*~ 1.", pos=av.at(1, 3)))

    row = p.obj(f"sig~ {av.OFF_ROW}", pos=av.at(2, 0))  # until send.js has resolved the slot
    av.declare_matrices(p, col=2)
    filters = av.analysis(p, enable, row, col=3)

    slot = p.codebox(js["send.js"], pos=av.at(6, 0), size=(300.0, 120.0))
    slot.to(row, 0, 0)
    status = p.comment("waiting for init", pos=av.at(6, 5), presentation=(150, 24, 146, 36), width=200.0)
    slot.to(status, 1, 0)

    p.comment("AV Send", pos=av.at(6, 7), presentation=(8, 4, 200, 18), fontsize=11.0)
    db = p.obj("dbtoa", pos=av.at(8, 2))
    db.to(gain, 0, 1)
    stores = av.param_rows(p, params, [
        ("Slot", "slot", [(slot, 0)]),
        ("Gain", None, [(db, 0)]),
        ("Low Split", None, [(f, 1) for f in filters["low"]]),
        ("High Split", None, [(f, 1) for f in filters["high"]]),
        ("Send", None, [(enable, 1)]),
    ], col=8, view_x=(8, 72))

    # init after load: re-send stored values (right outlet first), start the 2 s Auto refresh, resolve the slot
    start = p.obj("live.thisdevice", pos=av.at(12, 0)).to(p.obj("delay 1000", pos=av.at(12, 1))).to(
        p.obj("t b b b", pos=av.at(12, 2)))
    for store in stores:
        start.to(store, 2, 0)
    start.to(p.msg("1", pos=av.at(12, 3)), 1, 0).to(p.obj("metro 2000", pos=av.at(12, 4))).to(
        p.msg("refresh", pos=av.at(12, 5))).to(slot)
    start.to(p.msg("init", pos=av.at(13, 3)), 0, 0).to(slot)
