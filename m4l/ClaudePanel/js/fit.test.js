// node --test m4l/ClaudePanel/js/
const test = require("node:test");
const assert = require("node:assert/strict");

function fresh(size) {
	delete require.cache[require.resolve("./fit.js")];
	const f = require("./fit.js");
	const sized = [];
	const win = { size };
	let boxReady = true;
	f._setWindow(() => win.size);
	f._setResize((w, h) => {
		if (!boxReady) return false;
		sized.push([w, h]);
		return true;
	});
	return { f, sized, win, setBoxReady: (v) => { boxReady = v; } };
}

test("the jweb follows the window size and is left alone while it does not change", () => {
	const { f, sized, win } = fresh([520, 680]);
	f.tick();
	f.tick();
	win.size = [800, 900.4];
	f.tick();
	assert.deepEqual(sized, [[520, 680], [800, 900]]);
});

test("a closed window changes nothing", () => {
	const { f, sized } = fresh(null);
	f.tick();
	assert.deepEqual(sized, []);
});

test("tiny windows keep a usable minimum size", () => {
	const { f, sized } = fresh([100, 50]);
	f.tick();
	assert.deepEqual(sized, [[f.MIN_W, f.MIN_H]]);
});

test("a missing jweb box is retried on the next tick", () => {
	const { f, sized, setBoxReady } = fresh([600, 700]);
	setBoxReady(false);
	f.tick();
	setBoxReady(true);
	f.tick();
	assert.deepEqual(sized, [[600, 700]]);
});

test("bang re-fits even at the same size", () => {
	const { f, sized } = fresh([600, 700]);
	f.tick();
	f.bang();
	assert.deepEqual(sized, [[600, 700], [600, 700]]);
});
