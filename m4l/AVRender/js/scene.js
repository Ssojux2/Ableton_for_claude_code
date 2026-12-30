// AV Render scene (docs/design/av-1.md 1.1, 4.3, 6.1, 7: scopes, Tracks boxes, post look, Test Pulse flash).
// ES5; embedded in a v8.codebox by m4l/gen/build.py and loaded by node tests.
//
// Inlet 0, parameters: main <i>, background <i>, boxes <i>, range <i>, zoom <n>, hue <deg>, intensity <%>,
//                      decay <%>, glow <%>, spin <-1..1>, drift <%>.
//          per frame:  wl <L samples...>, wr <R samples...> (jit.catch~), spec <512 magnitudes> (av_spec
//                      master row), feat <16 x 18 values> (av_feat), then bang. flash: white frame (Test Pulse).
// Outlet 0: one message per destination, routed in the patch by its first word:
//   geox/geoy <list> + geo          -> jit.fill planes of the scope geometry (line segments), then the mesh
//   barx/bary <list> + bars         -> same for the Tracks bars (triangles)
//   srow <list> + sgram             -> newest spectrogram row, then run the jit.gl.pix scroll
//   post <param> <value>            -> the post-processing jit.gl.pix (trails, glow, hue drift, kick push)
//   mesh|barmesh|torus|plane|pix|flash <message...> -> that GL object
inlets = 1;
outlets = 1;

var MAIN = ["Off", "Waveform", "Spectrum", "Lissajous", "Radial", "Torus"];
var LINE_MODES = { Waveform: 1, Spectrum: 1, Lissajous: 1, Radial: 1 };
var POINTS = 1024;      // samples per strand
var GEO_VERTS = 4096;   // jit.matrix ---geo 3 float32 4096, drawn as segment pairs (@draw_mode lines)
var PARKED = 9;         // unused vertices sit off screen
var BINS = 512;         // av_spec row length (fft~ 1024)
var SLOTS = 16;         // av_feat rows 0..15 are track slots, 16 unused writes, 17 master
var MASTER = 17;
var FEATURES = 16;      // av_feat columns: 0 rms, 1 peak, 2 low, 3 mid, 4 high, 5 onset, 6 beat, 7 heartbeat, 8 wave head
var BAR_VERTS = 6;      // two triangles per bar
var X_HALF = 1.5;       // @transform_reset 2: y spans -1..1, x spans the aspect ratio
var Y_HALF = 0.85;
var ACTIVE_MS = 2000;   // a slot is live while its heartbeat moved within this time

var state = {
	main: 4, background: 0, boxes: 0, range: 1, zoom: 1, hue: 200, intensity: 70,
	decay: 70, glow: 50, spin: 0.1, drift: 30,
	L: [], R: [], spec: [], feat: [], flash: 0, peak: 0, angle: 0, lastFrame: null, dirty: true
};
var heart = { last: [], changedAt: [] };

var self = this;  // Max binds outlet() to the script object, which is the top-level this
var send = function (args) {
	outlet.apply(self, [0].concat(args));
};

var now = function () {
	return new Date().getTime();
};

function listOf(args) {
	return Array.prototype.slice.call(args);
}
listOf.local = 1;

function clamp(v, lo, hi) {
	return v < lo ? lo : (v > hi ? hi : v);
}
clamp.local = 1;

// h in degrees, s/v 0..1 -> [r, g, b]
function hsv(h, s, v) {
	var hh = ((h % 360) + 360) % 360 / 60;
	var c = v * s;
	var x = c * (1 - Math.abs(hh % 2 - 1));
	var rgb = hh < 1 ? [c, x, 0] : hh < 2 ? [x, c, 0] : hh < 3 ? [0, c, x] : hh < 4 ? [0, x, c] : hh < 5 ? [x, 0, c] : [c, 0, x];
	var m = v - c;
	return [rgb[0] + m, rgb[1] + m, rgb[2] + m];
}
hsv.local = 1;

// fft~ 1024 magnitude -> 0..1 over -90..0 dBFS (a full-scale sine peaks at N/2 = 512)
function specLevel(mag) {
	var db = 20 * Math.log(Math.abs(mag) / 512 + 1e-9) / Math.LN10;
	return clamp((db + 90) / 90, 0, 1);
}
specLevel.local = 1;

// value of the spectrum at position p (0..1) of the x axis, linear or log frequency, interpolated
function specAt(spec, p, logScale) {
	var n = Math.min(spec.length, BINS);
	if (n < 2) {
		return 0;
	}
	var bin = logScale ? Math.pow(n, p) - 1 : p * (n - 1);
	bin = clamp(bin, 0, n - 1);
	var i = Math.floor(bin);
	var f = bin - i;
	var a = spec[i];
	var b = spec[Math.min(i + 1, n - 1)];
	return a + (b - a) * f;
}
specAt.local = 1;

function sample(list, i) {
	var v = list[i];
	return typeof v === "number" && isFinite(v) ? v : 0;
}
sample.local = 1;

// master features from av_feat's last row: {rms, peak, onset}
function master(feat) {
	var base = MASTER * FEATURES;
	return { rms: sample(feat, base), peak: sample(feat, base + 1), onset: sample(feat, base + 5) };
}
master.local = 1;

// -> [{x: [...], y: [...], closed: bool}] polylines for the current Main mode
function strands(mode, L, R, spec, zoom, logScale, angle, level) {
	var g = Y_HALF * zoom;
	var out = [];
	var a = { x: [], y: [], closed: false };
	var b = { x: [], y: [], closed: false };
	for (var i = 0; i < POINTS; i++) {
		var p = i / (POINTS - 1);
		var l = sample(L, i), r = sample(R, i);
		if (mode === "Waveform") {  // left above, right mirrored below
			var x = -X_HALF + 2 * X_HALF * p;
			a.x.push(x);
			a.y.push(clamp(0.02 + l * g, -1, 1));
			b.x.push(x);
			b.y.push(clamp(-0.02 - r * g, -1, 1));
		} else if (mode === "Spectrum") {  // a horizon: the spectrum and its reflection
			var h = 0.01 + (Y_HALF - 0.01) * specLevel(specAt(spec, p, logScale));
			var sx = -X_HALF + 2 * X_HALF * p;
			a.x.push(sx);
			a.y.push(h);
			b.x.push(sx);
			b.y.push(-h);
		} else if (mode === "Lissajous") {  // goniometer: mid up, side across
			a.x.push(clamp((r - l) * Math.SQRT1_2 * g, -X_HALF, X_HALF));
			a.y.push(clamp((l + r) * Math.SQRT1_2 * g, -1, 1));
		} else if (mode === "Radial") {  // two rings, left outside and right inside, breathing with the level
			var t = angle + 2 * Math.PI * i / POINTS;
			var ra = clamp(0.45 + 0.08 * level + 0.3 * l * zoom, 0.05, 1);
			var rb = clamp(0.28 + 0.05 * level - 0.2 * r * zoom, 0.03, 0.9);
			a.x.push(ra * Math.cos(t));
			a.y.push(ra * Math.sin(t));
			b.x.push(rb * Math.cos(-t));
			b.y.push(rb * Math.sin(-t));
			a.closed = b.closed = true;
		}
	}
	out.push(a);
	if (b.x.length) {
		out.push(b);
	}
	return out;
}
strands.local = 1;

// polylines -> GEO_VERTS segment endpoints (@draw_mode lines); the rest are parked off screen
function segments(lines) {
	var x = [], y = [];
	for (var s = 0; s < lines.length; s++) {
		var ln = lines[s];
		var n = ln.x.length;
		var last = ln.closed ? n : n - 1;
		for (var i = 0; i < last && x.length + 2 <= GEO_VERTS; i++) {
			var j = (i + 1) % n;
			x.push(ln.x[i], ln.x[j]);
			y.push(ln.y[i], ln.y[j]);
		}
	}
	while (x.length < GEO_VERTS) {
		x.push(PARKED);
		y.push(PARKED);
	}
	return { x: x, y: y };
}
segments.local = 1;

// newest spectrogram row: BINS levels 0..1 along the same x mapping as the Spectrum scope
function spectrogramRow(spec, logScale) {
	var row = [];
	for (var i = 0; i < BINS; i++) {
		row.push(specLevel(specAt(spec, i / (BINS - 1), logScale)));
	}
	return row;
}
spectrogramRow.local = 1;

// slots whose heartbeat (av_feat column 7) changed within ACTIVE_MS
function activeSlots(feat, t) {
	var active = [];
	for (var s = 0; s < SLOTS; s++) {
		var beat = sample(feat, s * FEATURES + 7);
		if (heart.last[s] === undefined || heart.last[s] !== beat) {
			if (heart.last[s] !== undefined) {
				heart.changedAt[s] = t;
			}
			heart.last[s] = beat;
		}
		if (heart.changedAt[s] !== undefined && t - heart.changedAt[s] <= ACTIVE_MS) {
			active.push(s);
		}
	}
	return active;
}
activeSlots.local = 1;

// Tracks boxes: one bar per active slot, height from its rms (-60..0 dB), as SLOTS x 6 triangle vertices
function bars(feat, active) {
	var x = [], y = [];
	var n = active.length;
	var gap = 0.04;
	var width = n ? (2 * X_HALF - gap * (n + 1)) / n : 0;
	for (var s = 0; s < SLOTS; s++) {
		var k = active.indexOf(s);
		var x0 = 0, x1 = 0, y0 = -Y_HALF, y1 = -Y_HALF;
		if (k >= 0) {
			var rms = sample(feat, s * FEATURES);
			var db = 20 * Math.log(Math.abs(rms) + 1e-9) / Math.LN10;
			x0 = -X_HALF + gap + k * (width + gap);
			x1 = x0 + width;
			y1 = y0 + 0.03 + (2 * Y_HALF - 0.03) * clamp((db + 60) / 60, 0, 1);
		}
		x.push(x0, x1, x1, x0, x1, x0);
		y.push(y0, y0, y1, y0, y1, y1);
	}
	return { x: x, y: y };
}
bars.local = 1;

// post-processing values for this frame: parameters plus the master's onset and level
function post(m) {
	var d = clamp(state.decay / 100, 0, 1);
	var kick = clamp(m.onset * 8, 0, 1);
	return {
		decay: d > 0 ? 0.7 + 0.29 * d : 0,
		zoom: 1.003 + 0.04 * kick,
		rot: state.spin * 0.01,
		glow: clamp(state.glow / 100, 0, 1) * (0.8 + 1.5 * clamp(m.rms * 4, 0, 1)),
		shift: clamp(state.drift / 100, 0, 1) * 0.03,
		aberr: 0.002 + 0.02 * kick
	};
}
post.local = 1;

function color(offset) {
	var c = hsv(state.hue + offset, 0.75, clamp(state.intensity / 100, 0, 1));
	return [c[0], c[1], c[2], 1];
}
color.local = 1;

// enable flags and colors; sent once after every parameter change
function refresh() {
	var mode = MAIN[state.main] || "Off";
	send(["mesh", "enable", LINE_MODES[mode] ? 1 : 0]);
	send(["mesh", "color"].concat(color(0)));
	send(["torus", "enable", mode === "Torus" ? 1 : 0]);
	send(["torus", "color"].concat(color(0)));
	send(["barmesh", "enable", state.boxes === 1 ? 1 : 0]);
	send(["barmesh", "color"].concat(color(40)));
	send(["plane", "enable", state.background === 1 ? 1 : 0]);
	var c = color(-20);
	send(["pix", "cr", c[0]]);
	send(["pix", "cg", c[1]]);
	send(["pix", "cb", c[2]]);
	state.dirty = false;
}
refresh.local = 1;

function setParam(key, value) {
	state[key] = value;
	state.dirty = true;
}
setParam.local = 1;

function main(i) { setParam("main", Math.floor(i)); }
function background(i) { setParam("background", Math.floor(i)); }
function boxes(i) { setParam("boxes", Math.floor(i)); }
function range(i) { setParam("range", Math.floor(i)); }
function zoom(n) { setParam("zoom", Math.max(1, n)); }
function hue(deg) { setParam("hue", deg); }
function intensity(pct) { setParam("intensity", pct); }
function decay(pct) { state.decay = pct; }
function glow(pct) { state.glow = pct; }
function spin(v) { state.spin = v; }
function drift(pct) { state.drift = pct; }
function flash() { state.flash = 2; }

function wl() { state.L = listOf(arguments); }
function wr() { state.R = listOf(arguments); }
function spec() { state.spec = listOf(arguments); }
function feat() { state.feat = listOf(arguments); }

function bang() {
	var t = now();
	var dt = state.lastFrame === null ? 0 : Math.min(0.1, (t - state.lastFrame) / 1000);
	state.lastFrame = t;
	state.angle = (state.angle + state.spin * 2 * Math.PI * dt) % (2 * Math.PI);
	if (state.dirty) {
		refresh();
	}
	var mode = MAIN[state.main] || "Off";
	var logScale = state.range === 1;
	var m = master(state.feat);
	if (LINE_MODES[mode]) {
		var level = clamp(m.rms * 4, 0, 1);
		var g = segments(strands(mode, state.L, state.R, state.spec, state.zoom, logScale, state.angle, level));
		send(["geox"].concat(g.x));
		send(["geoy"].concat(g.y));
		send(["geo"]);
	} else if (mode === "Torus") {
		var peak = 0;
		for (var i = 0; i < state.L.length; i++) {
			peak = Math.max(peak, Math.abs(sample(state.L, i)));
		}
		state.peak = Math.max(peak, state.peak * 0.9);
		var s = 0.6 + 0.6 * Math.min(1, state.peak);
		send(["torus", "rotatexyz", 20, state.angle * 180 / Math.PI * 4 % 360, 0]);
		send(["torus", "scale", s, s, s]);
	}
	var fx = post(m);
	for (var k in fx) {
		send(["post", k, fx[k]]);
	}
	if (state.background === 1) {
		send(["srow"].concat(spectrogramRow(state.spec, logScale)));
		send(["sgram"]);
	}
	var active = activeSlots(state.feat, t);
	if (state.boxes === 1) {
		var b = bars(state.feat, active);
		send(["barx"].concat(b.x));
		send(["bary"].concat(b.y));
		send(["bars"]);
	}
	if (state.flash === 2) {
		send(["flash", "enable", 1]);
		state.flash = 1;
	} else if (state.flash === 1) {
		send(["flash", "enable", 0]);
		state.flash = 0;
	}
}

if (typeof module !== "undefined" && module.exports) {
	module.exports = {
		main: main, background: background, boxes: boxes, range: range, zoom: zoom, hue: hue,
		intensity: intensity, decay: decay, glow: glow, spin: spin, drift: drift, flash: flash,
		wl: wl, wr: wr, spec: spec, feat: feat, bang: bang,
		hsv: hsv, specLevel: specLevel, specAt: specAt, strands: strands, segments: segments,
		spectrogramRow: spectrogramRow, bars: bars, activeSlots: activeSlots, post: post, master: master,
		state: state, MAIN: MAIN, POINTS: POINTS, GEO_VERTS: GEO_VERTS, PARKED: PARKED, BINS: BINS,
		SLOTS: SLOTS, FEATURES: FEATURES, BAR_VERTS: BAR_VERTS, MASTER: MASTER,
		_setSend: function (fn) { send = fn; },
		_setNow: function (fn) { now = fn; }
	};
}
