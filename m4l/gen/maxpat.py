"""Small builder for Max patchers and Max for Live devices (.maxpat JSON, .amxd).

A spec module builds a Patcher, adds boxes and patchlines, and the builder writes:
- `<Device>.maxpat`: the patcher JSON (diffable, opens in Max),
- `<Device>.amxd`: the same JSON behind the 32-byte M4L header that Live's own template
  devices use (`ampf`, device type, empty `meta`, `ptch` + length; JSON ends with "\n\0").

Inlet/outlet counts come from objects.json (extracted from the bundled Max help files) or,
for objects whose layout depends on their arguments, from the rules in `_layout`.
`connect` rejects outlet/inlet indices that do not exist, so a spec cannot silently produce
a patchline Max would drop on load.
"""

import json
import re
import struct
from pathlib import Path

OBJECTS = json.loads((Path(__file__).resolve().parent / "objects.json").read_text())["objects"]

DEVICE_TYPES = {"audio_effect": b"aaaa", "midi_effect": b"mmmm", "instrument": b"iiii"}

UNITSTYLE = {"int": 0, "float": 1, "ms": 2, "hz": 3, "db": 4, "percent": 5, "pan": 6, "semitones": 7,
             "midi": 8, "custom": 9, "native": 10}

FONT = {"fontname": "Ableton Sans Medium", "fontsize": 10.0}

# Live theme colours a box can follow: name -> RGB of Live's default dark theme, stored as the static fallback
# (values from live-dark.maxtheme in the Max bundled with Live 12).
THEME = {
    "live_alert": (0.906, 0.412, 0.259),
    "live_control_bg": (0.118, 0.118, 0.118),
    "live_control_fg": (0.710, 0.710, 0.710),
    "live_control_fg_zombie": (0.388, 0.388, 0.388),
    "live_control_selection": (1.0, 0.678, 0.337),
    "live_control_text_selection": (0.027, 0.027, 0.027),
    "live_lcd_bg": (0.094, 0.094, 0.094),
    "live_lcd_control_fg_zombie": (0.525, 0.525, 0.525),
    "live_lcd_title": (0.710, 0.710, 0.710),
}


class SpecError(ValueError):
    pass


def themed(**colors):
    """Box attributes that follow Live's theme: themed(textcolor="live_control_fg", ...)."""
    attrs, expressions = {}, {}
    for attr, name in colors.items():
        if name not in THEME:
            raise SpecError(f"unknown theme colour '{name}' (add it to THEME)")
        attrs[attr] = [*THEME[name], 1.0]
        expressions[attr] = {"expression": f"themecolor.{name}"}
    return {**attrs, "saved_attribute_attributes": expressions}


def _atoms(text):
    return text.split()


def _layout(text):
    """(inlets, outlets, outlettype) for a newobj text."""
    atoms = _atoms(text)
    name, args = atoms[0], []
    for a in atoms[1:]:  # attributes (@name value...) are not object arguments
        if a.startswith("@"):
            break
        args.append(a)
    n = len(args)
    if name in ("t", "trigger"):
        kinds = args or ["i", "i"]
        if "a" in kinds:  # Pd's "anything"; Max sends the letter a as a constant (use l for any message)
            raise SpecError(f"'{text}': Max trigger has no 'a' type, use 'l'")
        types = {"b": "bang", "i": "int", "f": "float", "l": "", "s": ""}
        return 1, len(kinds), [types.get(k, k) for k in kinds]
    if name == "unpack":
        k = args or ["0", "0"]
        return 1, len(k), ["float" if "." in a else ("int" if a.lstrip("-").isdigit() else "") for a in k]
    if name == "pack":
        return max(n, 2), 1, [""]
    if name == "route":
        return 2, max(n, 1) + 1, [""] * (max(n, 1) + 1)
    if name in ("sel", "select"):
        return (2 if n <= 1 else n + 1), max(n, 1) + 1, ["bang"] * max(n, 1) + [""]
    if name == "gate":
        outs = int(args[0]) if args else 1
        return 2, outs, [""] * outs
    if name == "sprintf":
        slots = len(re.findall(r"%[-+ #0]*\d*(?:\.\d+)?[dixXofegcs]", text))
        return max(slots, 1), 1, [""]
    if name in ("plugin~", "plugout~"):
        ch = max(n, 2)
        return ch, ch, ["signal"] * ch
    if name == "jit.catch~":
        ch = int(args[0]) if args else 1
        return ch, 2, ["jit_matrix", ""]
    if name == "jit.poke~":
        dims = int(args[1]) if n > 1 else 1
        return dims + 1, 1, [""]
    if name in ("s", "send"):
        return 1, 0, []
    if name in ("r", "receive"):
        return (0 if n else 1), 1, [""]
    if name in ("delay~",):
        return 2, 1, ["signal"]
    if name == "node.script":  # Node for Max package help, not in the C74 help scanned for objects.json
        return 1, 2, ["", ""]
    if name not in OBJECTS:
        raise SpecError(f"unknown object '{name}' (add it to extract_objects.NAMES and rebuild objects.json)")
    o = OBJECTS[name]
    return o["inlets"], o["outlets"], list(o["outlettype"])


def _codebox_io(code):
    def decl(key):
        m = re.search(rf"^\s*(?:var\s+)?{key}\s*=\s*(\d+)\s*;", code, re.M)
        return int(m.group(1)) if m else 1
    return decl("inlets"), decl("outlets")


class Box:
    def __init__(self, patcher, box_id, data):
        self.patcher, self.id, self.data = patcher, box_id, data

    @property
    def inlets(self):
        return self.data["numinlets"]

    @property
    def outlets(self):
        return self.data["numoutlets"]

    def to(self, dst, outlet=0, inlet=0):
        self.patcher.connect(self, outlet, dst, inlet)
        return dst


class Patcher:
    def __init__(self, width=600.0, device_width=None):
        self.boxes, self.lines, self.params = [], [], {}
        self.width = width
        self.device_width = device_width
        self._next = 1
        self._col_y = {}

    # -- boxes -------------------------------------------------------------------------------
    def _new_id(self):
        box_id = f"obj-{self._next}"
        self._next += 1
        return box_id

    def _place(self, data, pos, size):
        if pos is None:
            col = 0
            y = self._col_y.get(col, 20.0)
            pos = (20.0 + col * 220, y)
            self._col_y[col] = y + 30.0
        data["patching_rect"] = [float(pos[0]), float(pos[1]), float(size[0]), float(size[1])]

    def _add(self, data, pos, size, presentation=None):
        box_id = self._new_id()
        data = {"id": box_id, **data}
        self._place(data, pos, size)
        if presentation is not None:
            data["presentation"] = 1
            data["presentation_rect"] = [float(v) for v in presentation]
        box = Box(self, box_id, data)
        self.boxes.append(box)
        return box

    def obj(self, text, pos=None, width=None, **attrs):
        ins, outs, types = _layout(text)
        data = {"maxclass": "newobj", "text": text, "numinlets": ins, "numoutlets": outs, "outlettype": types,
                **FONT, **attrs}
        return self._add(data, pos, (width or max(40.0, 7.0 * len(text) + 10), 20.0))

    def msg(self, text, pos=None, **attrs):
        data = {"maxclass": "message", "text": text, "numinlets": 2, "numoutlets": 1, "outlettype": [""],
                **FONT, **attrs}
        return self._add(data, pos, (max(40.0, 7.0 * len(text) + 10), 20.0))

    def comment(self, text, pos=None, presentation=None, width=200.0, **attrs):
        data = {"maxclass": "comment", "text": text, "numinlets": 1, "numoutlets": 0, **FONT, **attrs}
        return self._add(data, pos, (width, 20.0), presentation)

    def ui(self, maxclass, pos=None, size=(80.0, 20.0), presentation=None, **attrs):
        """A UI box that is not a newobj (textbutton, jweb, ...); inlet/outlet counts from objects.json."""
        if maxclass not in OBJECTS:
            raise SpecError(f"unknown UI object '{maxclass}' (add it to extract_objects.NAMES)")
        o = OBJECTS[maxclass]
        data = {"maxclass": maxclass, "numinlets": o["inlets"], "numoutlets": o["outlets"],
                "outlettype": list(o["outlettype"]), **FONT, **attrs}
        return self._add(data, pos, size, presentation)

    def panel(self, color, pos=None, presentation=None, **attrs):
        """A flat, borderless `panel` that ignores clicks. `color` is a THEME name or a static (r, g, b).

        Stored the way Max's own patchers store a flat fill: the static colour in `bgcolor` with `mode 0`, the
        theme expression on `bgfillcolor`. At run time the message is `bgfillcolor r g b a`."""
        if isinstance(color, str):
            fill = themed(bgfillcolor=color)
            fill["bgcolor"] = fill.pop("bgfillcolor")
        else:
            fill = {"bgcolor": [*color, 1.0]}
        o = OBJECTS["panel"]
        data = {"maxclass": "panel", "numinlets": o["inlets"], "numoutlets": o["outlets"], "mode": 0, "border": 0,
                "ignoreclick": 1, **fill, **attrs}
        return self._add(data, pos, (presentation or (0, 0, 80, 20))[2:], presentation)

    def subpatcher(self, name, child, pos=None):
        """`[p name]` holding `child` (a Patcher); its inlet/outlet boxes become the box's inlets/outlets."""
        inner = child.to_dict()["patcher"]
        for key in ("project", "devicewidth"):
            inner.pop(key, None)
        ins = sum(1 for b in child.boxes if b.data["maxclass"] == "inlet")
        outs = sum(1 for b in child.boxes if b.data["maxclass"] == "outlet")
        data = {"maxclass": "newobj", "text": f"p {name}", "numinlets": ins, "numoutlets": outs,
                "outlettype": [""] * outs, "patcher": inner, **FONT}
        return self._add(data, pos, (max(40.0, 7.0 * len(name) + 24), 20.0))

    def gen_pix(self, text, code, pos=None):
        """`[jit.gl.pix ...]` with its GenExpr embedded (a jit.gen codebox), so no .genjit/.jxs file is needed.

        Inputs/outputs come from the in1..inN / out1..outN names the code uses."""
        ins = max([int(n) for n in re.findall(r"\bin(\d+)\b", code)] or [1])
        outs = max([int(n) for n in re.findall(r"\bout(\d+)\b", code)] or [1])
        child = Patcher()
        gen_font = {"fontname": "Arial", "fontsize": 12.0}
        code_box = child._add({"maxclass": "codebox", "code": code, "numinlets": ins, "numoutlets": outs,
                               "outlettype": [""] * outs, "fontname": "<Monospaced>", "fontsize": 12.0},
                              (20.0, 60.0), (400.0, 200.0))
        for i in range(ins):
            box = child._add({"maxclass": "newobj", "text": f"in {i + 1}", "numinlets": 0, "numoutlets": 1,
                              "outlettype": [""], **gen_font}, (20.0 + 60 * i, 20.0), (40.0, 22.0))
            child.lines.append({"patchline": {"source": [box.id, 0], "destination": [code_box.id, i]}})
        for i in range(outs):
            box = child._add({"maxclass": "newobj", "text": f"out {i + 1}", "numinlets": 1, "numoutlets": 0,
                              **gen_font}, (20.0 + 60 * i, 280.0), (40.0, 22.0))
            child.lines.append({"patchline": {"source": [code_box.id, i], "destination": [box.id, 0]}})
        inner = child.to_dict()["patcher"]
        for key in ("project", "devicewidth", "parameters", "dependency_cache", "latency"):
            inner.pop(key, None)
        inner["classnamespace"] = "jit.gen"
        data = {"maxclass": "newobj", "text": text, "numinlets": ins, "numoutlets": outs + 1,
                "outlettype": ["jit_gl_texture"] * outs + [""], "patcher": inner, **FONT}
        return self._add(data, pos, (max(40.0, 7.0 * len(text) + 10), 20.0))

    def codebox(self, code, pos=None, size=(420.0, 120.0)):
        ins, outs = _codebox_io(code)
        data = {"maxclass": "v8.codebox", "code": code, "filename": "none", "numinlets": ins, "numoutlets": outs,
                "outlettype": [""] * outs, "fontname": "Menlo", "fontsize": 10.0,
                "saved_object_attributes": {"parameter_enable": 0}}
        return self._add(data, pos, size)

    def param(self, spec, pos=None, presentation=None):
        """A live.* box for one params.json entry; it becomes a Live (LOM) device parameter."""
        name, kind = spec["name"], spec["type"]
        # Live reports parameter_shortname as the LOM DeviceParameter.name, so both are the full name.
        valueof = {"parameter_longname": name, "parameter_shortname": name,
                   "parameter_linknames": 0, "parameter_modmode": 0,
                   "parameter_initial_enable": 1}
        if kind == "enum":
            cls, outs, types, size = "live.menu", 3, ["", "", "float"], (100.0, 15.0)
            items = spec["items"]
            valueof.update(parameter_type=2, parameter_enum=items, parameter_mmax=len(items) - 1,
                           parameter_initial=[items.index(spec["default"])])
        elif kind == "toggle":
            cls, outs, types, size = "live.toggle", 1, [""], (15.0, 15.0)
            valueof.update(parameter_type=2, parameter_enum=["off", "on"], parameter_mmax=1,
                           parameter_initial=[int(spec["default"])])
        elif kind in ("int", "float"):
            cls, outs, types, size = "live.numbox", 2, ["", "float"], (44.0, 15.0)
            valueof.update(parameter_type=1 if kind == "int" else 0, parameter_mmin=spec["min"],
                           parameter_mmax=spec["max"], parameter_initial=[spec["default"]],
                           parameter_unitstyle=UNITSTYLE[spec.get("unit", kind)])
            if spec.get("unit") == "custom":
                valueof["parameter_units"] = spec["units"]
        else:
            raise SpecError(f"{name}: unknown parameter type {kind}")
        varname = re.sub(r"\W+", "_", name).strip("_").lower()
        data = {"maxclass": cls, "numinlets": 1, "numoutlets": outs, "outlettype": types, "parameter_enable": 1,
                "varname": varname, "saved_attribute_attributes": {"valueof": valueof}}
        box = self._add(data, pos, size, presentation)
        if name in {p[0] for p in self.params.values()}:
            raise SpecError(f"duplicate parameter name {name}")
        self.params[box.id] = [name, valueof["parameter_shortname"], 0]
        return box

    # -- lines -------------------------------------------------------------------------------
    def connect(self, src, outlet, dst, inlet=0):
        if not 0 <= outlet < src.outlets:
            raise SpecError(f"{src.id} '{src.data.get('text', src.data['maxclass'])}' has no outlet {outlet}")
        if not 0 <= inlet < dst.inlets:
            raise SpecError(f"{dst.id} '{dst.data.get('text', dst.data['maxclass'])}' has no inlet {inlet}")
        self.lines.append({"patchline": {"source": [src.id, outlet], "destination": [dst.id, inlet]}})

    # -- output ------------------------------------------------------------------------------
    def to_dict(self, device_type=None):
        heights = [b.data["patching_rect"][1] + b.data["patching_rect"][3] for b in self.boxes] or [100.0]
        patcher = {
            "fileversion": 1,
            "appversion": {"major": 9, "minor": 1, "revision": 5, "architecture": "x64", "modernui": 1},
            "classnamespace": "box",
            "rect": [100.0, 100.0, self.width, max(heights) + 40.0],
            "openinpresentation": 1 if self.device_width else 0,
            "default_fontsize": 10.0, "default_fontface": 0, "default_fontname": "Ableton Sans Medium",
            "gridonopen": 1, "gridsize": [8.0, 8.0], "gridsnaponopen": 1, "objectsnaponopen": 1,
            "statusbarvisible": 2, "toolbarvisible": 1,
            "devicewidth": float(self.device_width or 0.0),
            "description": "", "digest": "", "tags": "",
            "boxes": [{"box": b.data} for b in self.boxes],
            "lines": list(self.lines),
            "parameters": dict(self.params),
            "dependency_cache": [],
            "latency": 0,
            "autosave": 0,
        }
        if device_type:
            patcher["project"] = {
                "version": 1, "creationdate": 3590052493, "modificationdate": 3590052493,
                "viewrect": [0.0, 0.0, 300.0, 500.0], "autoorganize": 1, "hideprojectwindow": 1,
                "showdependencies": 1, "autolocalize": 0, "contents": {"patchers": {}}, "layout": {},
                "searchpath": {}, "detailsvisible": 0,
                "amxdtype": struct.unpack(">I", DEVICE_TYPES[device_type])[0],
                "readonly": 0, "devpathtype": 0, "devpath": ".", "sortmode": 0, "viewmode": 0,
            }
        return {"patcher": patcher}


def amxd_bytes(patch_dict, device_type):
    body = json.dumps(patch_dict, indent="\t").encode("utf-8") + b"\n\x00"
    return (b"ampf" + struct.pack("<I", 4) + DEVICE_TYPES[device_type] + b"meta" + struct.pack("<I", 4)
            + struct.pack("<I", 0) + b"ptch" + struct.pack("<I", len(body)) + body)


def read_amxd(data):
    """Inverse of amxd_bytes: (device_type, patch_dict)."""
    if data[:4] != b"ampf" or data[24:28] != b"ptch":
        raise ValueError("not an unfrozen .amxd")
    kind = {v: k for k, v in DEVICE_TYPES.items()}[data[8:12]]
    length = struct.unpack("<I", data[28:32])[0]
    body = data[32:32 + length]
    if len(body) != length or not body.endswith(b"\x00"):
        raise ValueError("ptch length mismatch")
    return kind, json.loads(body[:-1].decode("utf-8"))
