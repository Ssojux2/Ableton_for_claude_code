// AV Render frame timing and the AV-1 test scene (docs/design/av-1.md 7, AV-1 fps gate).
// ES5; embedded in a v8.codebox by m4l/gen/build.py and loaded by node tests.
//
// Inlet 0: bang (jit.world draw bang, once per frame), level <peak 0..1> (from peakamp~).
// Outlet 0: jit.gl.text (text ...)            — fps overlay in the render window
// Outlet 1: device view comment (set ...)     — same numbers in Live
// Outlet 2: jit.gl.gridshape (rotatexyz, scale) — the test scene, updated every frame
inlets = 1;
outlets = 3;

var WINDOW_MS = 1000;
var REPORT_MS = 500;

var times = [];
var lastReport = 0;
var peak = 0;
var startedAt = null;

var self = this;  // Max binds outlet() to the script object, which is the top-level this
var send = function (index, args) {
	outlet.apply(self, [index].concat(args));
};

var now = function () {
	return new Date().getTime();
};

// -> {fps, worst} over the frame times in the window, or null with fewer than two frames.
function stats(list) {
	if (list.length < 2) {
		return null;
	}
	var worst = 0;
	for (var i = 1; i < list.length; i++) {
		worst = Math.max(worst, list[i] - list[i - 1]);
	}
	var span = list[list.length - 1] - list[0];
	return { fps: span > 0 ? (list.length - 1) * 1000 / span : 0, worst: worst };
}
stats.local = 1;

function bang() {
	var t = now();
	if (startedAt === null) {
		startedAt = t;
	}
	times.push(t);
	while (times.length && times[0] < t - WINDOW_MS) {
		times.shift();
	}
	var seconds = (t - startedAt) / 1000;
	var s = 0.6 + 0.6 * peak;
	send(2, ["rotatexyz", 20, (seconds * 45) % 360, 0]);
	send(2, ["scale", s, s, s]);
	peak *= 0.9;
	if (t - lastReport >= REPORT_MS) {
		lastReport = t;
		var st = stats(times);
		if (st) {
			var text = "fps " + st.fps.toFixed(1) + "  worst " + st.worst + " ms";
			send(0, ["text", text]);
			send(1, ["set", text]);
		}
	}
}

function level(value) {
	peak = Math.max(peak, Math.min(1, Math.abs(value)));
}

if (typeof module !== "undefined" && module.exports) {
	module.exports = {
		bang: bang, level: level, stats: stats,
		_setSend: function (fn) { send = fn; },
		_setNow: function (fn) { now = fn; }
	};
}
