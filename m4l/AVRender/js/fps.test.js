// node --test m4l/AVRender/js/
const test = require("node:test");
const assert = require("node:assert/strict");

function fresh() {
	delete require.cache[require.resolve("./fps.js")];
	const f = require("./fps.js");
	const sent = [];
	let t = 1000;
	f._setSend((i, args) => sent.push([i].concat(args)));
	f._setNow(() => t);
	return { f, sent, advance: (ms) => { t += ms; } };
}

test("stats reports frame rate and worst interval", () => {
	const { f } = fresh();
	assert.equal(f.stats([0]), null);
	const s = f.stats([0, 16, 33, 50, 100]);
	assert.equal(s.worst, 50);
	assert.equal(s.fps.toFixed(1), "40.0");
});

test("a steady 60 fps stream reports ~60 every 500 ms", () => {
	const { f, sent, advance } = fresh();
	for (let i = 0; i < 90; i++) {
		f.bang();
		advance(1000 / 60);
	}
	const reports = sent.filter((m) => m[0] === 1);
	assert.ok(reports.length >= 2);
	const last = reports[reports.length - 1][2];
	assert.match(last, /^fps (59|60)\.\d {2}worst 1[67](\.\d+)? ms$/);
});

test("every frame updates the test scene; the peak decays", () => {
	const { f, sent, advance } = fresh();
	f.level(1);
	f.bang();
	advance(16);
	const first = sent.filter((m) => m[0] === 2 && m[1] === "scale")[0];
	assert.equal(first[2], 1.2);
	for (let i = 0; i < 40; i++) {
		f.bang();
		advance(16);
	}
	const scales = sent.filter((m) => m[0] === 2 && m[1] === "scale");
	assert.ok(scales[scales.length - 1][2] < 0.62);
});
