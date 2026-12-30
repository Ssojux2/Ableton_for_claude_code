// node --test m4l/AVRender/js/
const test = require("node:test");
const assert = require("node:assert/strict");

function fresh() {
	delete require.cache[require.resolve("./scene.js")];
	const s = require("./scene.js");
	const sent = [];
	let t = 1000;
	s._setSend((args) => sent.push(args));
	s._setNow(() => t);
	return { s, sent, advance: (ms) => { t += ms; } };
}

const byHead = (sent, head) => sent.filter((m) => m[0] === head);

test("hsv covers the primaries", () => {
	const { s } = fresh();
	assert.deepEqual(s.hsv(0, 1, 1), [1, 0, 0]);
	assert.deepEqual(s.hsv(120, 1, 1), [0, 1, 0]);
	assert.deepEqual(s.hsv(240, 1, 1), [0, 0, 1]);
	assert.deepEqual(s.hsv(360, 0, 0.5), [0.5, 0.5, 0.5]);
});

test("spectrum level maps -90..0 dBFS to 0..1", () => {
	const { s } = fresh();
	assert.equal(s.specLevel(512), 1);
	assert.equal(s.specLevel(0), 0);
	assert.ok(Math.abs(s.specLevel(512 * Math.pow(10, -45 / 20)) - 0.5) < 1e-6);
});

test("specAt interpolates bins, linear and log", () => {
	const { s } = fresh();
	const spec = Array.from({ length: 512 }, (_, i) => i);
	assert.equal(s.specAt(spec, 0, false), 0);
	assert.equal(s.specAt(spec, 1, false), 511);
	assert.equal(s.specAt(spec, 0.5, false), 255.5);
	assert.equal(s.specAt(spec, 0, true), 0);
	assert.ok(Math.abs(s.specAt(spec, 1, true) - 511) < 1e-9);
	assert.ok(s.specAt(spec, 0.5, true) < 30);  // log axis spends half the width below ~22 bins
	assert.equal(s.specAt([], 0.5, true), 0);
});

test("strands for each line mode stay on screen", () => {
	const { s } = fresh();
	const L = Array.from({ length: 1024 }, (_, i) => Math.sin(i / 10) * 2);
	const R = L.map((v) => -v);
	for (const mode of ["Waveform", "Lissajous", "Spectrum", "Radial"]) {
		const lines = s.strands(mode, L, R, [512, 10, 1], 4, true, 0.3, 0.5);
		assert.equal(lines.length, mode === "Lissajous" ? 1 : 2, mode);
		for (const ln of lines) {
			assert.equal(ln.x.length, s.POINTS);
			assert.ok(ln.y.every((v) => v >= -1 && v <= 1), mode);
			assert.ok(ln.x.every((v) => v >= -1.5 && v <= 1.5), mode);
		}
	}
	const mono = s.strands("Lissajous", [0.5], [0.5], [], 1, true, 0, 0)[0];
	assert.ok(Math.abs(mono.x[0]) < 1e-12 && mono.y[0] > 0);  // mono is a vertical line
	const wave = s.strands("Waveform", [0.1], [], [], 1, false, 0, 0);
	assert.ok(wave[0].y[5] > 0 && wave[1].y[5] < 0);  // left above, right mirrored below
	const ring = s.strands("Radial", [], [], [], 1, false, 0, 0)[0];
	assert.ok(ring.closed && Math.abs(Math.hypot(ring.x[0], ring.y[0]) - 0.45) < 1e-9);
});

test("segments fill a fixed vertex count and park the rest", () => {
	const { s } = fresh();
	const open = { x: [0, 1, 2], y: [0, 0, 0], closed: false };
	const g = s.segments([open]);
	assert.equal(g.x.length, s.GEO_VERTS);
	assert.deepEqual(g.x.slice(0, 4), [0, 1, 1, 2]);
	assert.equal(g.x[4], s.PARKED);
	const closed = s.segments([{ x: [0, 1, 2], y: [0, 1, 0], closed: true }]);
	assert.deepEqual(closed.x.slice(0, 6), [0, 1, 1, 2, 2, 0]);
	const full = s.segments(s.strands("Radial", [], [], [], 1, false, 0, 0));
	assert.equal(full.x.length, s.GEO_VERTS);
	assert.ok(!full.x.includes(s.PARKED));  // two closed rings of 1024 fill all 4096 vertices
});

test("post follows the parameters and kicks", () => {
	const { s } = fresh();
	s.decay(0);
	assert.equal(s.post({ rms: 0, onset: 0 }).decay, 0);
	s.decay(100);
	const calm = s.post({ rms: 0, onset: 0 });
	const kick = s.post({ rms: 0.25, onset: 0.2 });
	assert.ok(calm.decay > 0.98 && calm.decay < 1);
	assert.ok(kick.zoom > calm.zoom && kick.aberr > calm.aberr && kick.glow > calm.glow);
	s.spin(-0.5);
	assert.equal(s.post({ rms: 0, onset: 0 }).rot, -0.005);
});

test("bars only for slots whose heartbeat moves", () => {
	const { s, advance } = fresh();
	const feat = new Array(16 * 18).fill(0);
	feat[0] = 1;            // slot 1 rms 0 dB
	feat[2 * 16] = 0.001;   // slot 3 rms -60 dB
	s.activeSlots(feat, 0);
	feat[7] = 0.5;          // slot 1 heartbeat moves
	feat[2 * 16 + 7] = 0.3; // slot 3 too
	const active = s.activeSlots(feat, 100);
	assert.deepEqual(active, [0, 2]);
	const b = s.bars(feat, active);
	assert.equal(b.x.length, 16 * s.BAR_VERTS);
	const top = (slot) => Math.max(...b.y.slice(slot * 6, slot * 6 + 6));
	assert.ok(top(0) > 0.8);
	assert.ok(top(2) < -0.8);
	assert.equal(top(1), -0.85);  // inactive: collapsed
	assert.deepEqual(s.activeSlots(feat, 100 + 2500), []);  // stalled heartbeat drops out
	advance(0);
});

test("a frame sends geometry for the current mode; parameter changes refresh enables once", () => {
	const { s, sent } = fresh();
	s.wl(...Array.from({ length: 1024 }, () => 0.25));
	s.bang();
	assert.deepEqual(byHead(sent, "mesh")[0], ["mesh", "enable", 1]);
	assert.equal(byHead(sent, "geox")[0].length, 1 + s.GEO_VERTS);
	assert.deepEqual(byHead(sent, "post").map((m) => m[1]).sort(), ["aberr", "decay", "glow", "rot", "shift", "zoom"]);
	assert.equal(byHead(sent, "geo").length, 1);
	sent.length = 0;
	s.bang();
	assert.equal(byHead(sent, "mesh").length, 0);  // nothing changed
	s.main(s.MAIN.indexOf("Torus"));
	sent.length = 0;
	s.bang();
	assert.deepEqual(byHead(sent, "torus")[0], ["torus", "enable", 1]);
	assert.ok(byHead(sent, "torus").some((m) => m[1] === "scale"));
	assert.equal(byHead(sent, "geo").length, 0);
});

test("spectrogram and bars only when enabled", () => {
	const { s, sent } = fresh();
	s.bang();
	assert.equal(byHead(sent, "sgram").length + byHead(sent, "bars").length, 0);
	s.background(1);
	s.boxes(1);
	s.spec(...new Array(512).fill(512));
	s.bang();
	const row = byHead(sent, "srow")[0];
	assert.equal(row.length, 1 + 512);
	assert.ok(row.slice(1).every((v) => v === 1));
	assert.equal(byHead(sent, "bars").length, 1);
	assert.deepEqual(byHead(sent, "plane").pop(), ["plane", "enable", 1]);
});

test("flash shows one white frame", () => {
	const { s, sent } = fresh();
	s.flash();
	s.bang();
	s.bang();
	s.bang();
	assert.deepEqual(byHead(sent, "flash"), [["flash", "enable", 1], ["flash", "enable", 0]]);
});
