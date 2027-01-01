"""Claude MIDI (docs/design/phase-7.md 3.2): MIDI effect that sends CC, Program Change, Bank Select,
Pitch Bend and Channel Pressure from Live parameters, so they can be written at once or automated.

Notes pass straight through. Each parameter goes to midi.js behind its selector; midi.js answers with one
list per MIDI message (outlet 0) for its own midiout, and a bang (outlet 1) that restarts a 20 ms delay, so
bank and program changes written together go out once and in order. Port and channel are the track's output
routing: the device itself writes channel 1.
"""

import av_common as av

DEVICE = {"name": "Claude MIDI", "dir": "ClaudeMIDI", "type": "midi_effect", "width": 930}

SELECTORS = {"Program": "program", "Program On": "program_on", "Bank MSB": "bank_msb", "Bank LSB": "bank_lsb",
             "Bank On": "bank_on", "Pitch Bend": "bend", "Pressure": "pressure"}
for n in range(1, 17):
    SELECTORS.update({f"CC {n} Num": f"cc_num {n}", f"CC {n}": f"cc {n}"})
SELECTORS.update({"Resend": "resend", "Send On Load": "send_on_load"})


def build(p, params, js):
    p.obj("midiin", pos=av.at(0, 0)).to(p.obj("midiout", pos=av.at(0, 2)))  # notes pass through

    midi = p.codebox(js["midi.js"], pos=av.at(1, 0), size=(300.0, 120.0))
    midi.to(p.obj("midiout", pos=av.at(1, 6)))
    midi.to(p.obj("delay 20", pos=av.at(2, 6)), 1, 0).to(p.msg("flush", pos=av.at(2, 7))).to(midi)

    p.comment("Claude MIDI", pos=av.at(1, 8), presentation=(8, 4, 200, 18), fontsize=11.0)
    stores = av.param_rows(p, params, [(name, selector, [(midi, 0)]) for name, selector in SELECTORS.items()], col=4)

    # init after load: re-send the stored values first (right outlet), then let midi.js send
    start = p.obj("live.thisdevice", pos=av.at(1, 10)).to(p.obj("delay 1000", pos=av.at(1, 11))).to(
        p.obj("t b b", pos=av.at(1, 12)))
    for store in stores:
        start.to(store, 1, 0)
    start.to(p.msg("init", pos=av.at(1, 13)), 0, 0).to(midi)
