// Claude Panel chat window: keep the jweb as large as the [p claude_chat] window (docs/design/phase-5.md 3).
// ES5 on purpose: the same file runs in Max (v8.codebox) and in node tests.
//
// Max sends no message when a patcher window is resized, so a Task polls the window size every
// POLL_MS and resizes the box named "chat" (the jweb) to fill it. The page (ui/index.html) then
// reflows to the jweb size with CSS.
//
// Inlet 0: bang re-fits now, even when the size has not changed.
inlets = 1;
outlets = 0;

var POLL_MS = 200;
var MIN_W = 240;
var MIN_H = 200;

var self = this;  // Max binds patcher to the script object, which is the top-level this
var last = null;

// -> [width, height] of the open window, or null while it is closed.
var windowSize = function () {
	var wind = self.patcher && self.patcher.wind;
	if (!wind || !wind.visible) {
		return null;
	}
	return wind.size;
};

// -> true once the jweb has the new size (false while the box does not exist yet).
var resize = function (w, h) {
	var box = self.patcher.getnamed("chat");
	if (!box) {
		return false;
	}
	box.setboxattr("patching_rect", 0, 0, w, h);
	box.setboxattr("presentation_rect", 0, 0, w, h);
	return true;
};

// -> [w, h] for the jweb, or null when it already has that size.
function target(size) {
	if (!size || size.length < 2 || !(size[0] > 0) || !(size[1] > 0)) {
		return null;
	}
	var w = Math.max(MIN_W, Math.round(size[0]));
	var h = Math.max(MIN_H, Math.round(size[1]));
	if (last && last[0] === w && last[1] === h) {
		return null;
	}
	return [w, h];
}
target.local = 1;

function tick() {
	var next = target(windowSize());
	if (next && resize(next[0], next[1])) {
		last = next;
	}
}
tick.local = 1;

function bang() {
	last = null;
	tick();
}

var poll = null;
if (typeof Task !== "undefined") {
	poll = new Task(tick, this);
	poll.interval = POLL_MS;
	poll.repeat();
}

function notifydeleted() {
	if (poll) {
		poll.cancel();
	}
}

if (typeof module !== "undefined" && module.exports) {
	module.exports = {
		bang: bang, tick: tick, target: target, MIN_W: MIN_W, MIN_H: MIN_H,
		_setWindow: function (fn) { windowSize = fn; },
		_setResize: function (fn) { resize = fn; }
	};
}
