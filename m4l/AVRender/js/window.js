// AV Render window placement (docs/design/av-1.md 3.3). Embedded in a v8.codebox by m4l/gen/build.py.
// ES5 on purpose: the same file runs in Max (v8 or js) and in node tests.
//
// Inlet 0: init (after live.thisdevice + delay), display <index>, fullscreen <0|1>,
//          count <n> and coords <index> <a> <b> <c> <d> (both from jit.displays).
// Outlet 0: jit.world messages (fullscreen 0, rect l t r b)
// Outlet 1: jit.displays messages (count, coords <index>)
// Outlet 2: status text (set ...) for the device view
// Outlet 3: 1 to enter fullscreen, delayed by a pipe in the patch so the move lands first
inlets = 1;
outlets = 4;

var WIN_W = 960;
var WIN_H = 540;
var MARGIN = 40;

var state = { ready: false, display: 1, fullscreen: 0, count: 0, rect: null };

var self = this;  // Max binds outlet() to the script object, which is the top-level this
var send = function (index, args) {
	outlet.apply(self, [index].concat(args));
};

// jit.displays documents its reply as "coords index left top bottom right"; accept either order of
// the last two values by keeping the landscape reading (projectors and monitors are landscape).
function displayRect(a, b, c, d) {
	var options = [[a, b, c, d], [a, b, d, c]];
	var valid = [];
	for (var i = 0; i < options.length; i++) {
		var r = options[i];
		if (r[2] > r[0] && r[3] > r[1]) {
			valid.push(r);
		}
	}
	if (!valid.length) {
		return null;
	}
	for (var j = 0; j < valid.length; j++) {
		if (valid[j][2] - valid[j][0] >= valid[j][3] - valid[j][1]) {
			return valid[j];
		}
	}
	return valid[0];
}
displayRect.local = 1;

function windowRect(screen) {
	var w = Math.min(WIN_W, screen[2] - screen[0] - 2 * MARGIN);
	var h = Math.min(WIN_H, screen[3] - screen[1] - 2 * MARGIN);
	var l = screen[0] + MARGIN;
	var t = screen[1] + MARGIN;
	return [l, t, l + w, t + h];
}
windowRect.local = 1;

function target() {
	return state.display < state.count ? state.display : 0;
}
target.local = 1;

function status() {
	var name = state.display === 0 ? "Main" : String(state.display + 1);
	var text = "display " + name;
	if (state.count && state.display >= state.count) {
		text = "display " + name + " missing, using Main";
	}
	if (state.rect) {
		text += "  " + (state.rect[2] - state.rect[0]) + "x" + (state.rect[3] - state.rect[1]);
	}
	text += state.fullscreen ? "  fullscreen" : "  window";
	send(2, ["set", text]);
}
status.local = 1;

function init() {
	state.ready = true;
	send(1, ["count"]);
}

function display(index) {
	state.display = Math.max(0, Math.floor(index));
	if (state.ready) {
		send(1, ["count"]);
	}
}

function fullscreen(on) {
	state.fullscreen = on ? 1 : 0;
	if (!state.ready) {
		return;
	}
	if (state.fullscreen) {
		send(1, ["count"]);  // re-place first: the window goes fullscreen on the display it is on
	} else {
		send(0, ["fullscreen", 0]);
		status();
	}
}

function count(n) {
	state.count = Math.max(0, Math.floor(n));
	if (state.ready) {
		send(1, ["coords", target()]);
	}
}

function coords(index, a, b, c, d) {
	var screen = displayRect(a, b, c, d);
	if (!screen) {
		send(2, ["set", "display " + index + ": bad coords " + [a, b, c, d].join(" ")]);
		return;
	}
	state.rect = screen;
	send(0, ["fullscreen", 0]);
	send(0, ["rect"].concat(windowRect(screen)));
	if (state.fullscreen) {
		send(3, [1]);
	}
	status();
}

if (typeof module !== "undefined" && module.exports) {
	module.exports = {
		init: init, display: display, fullscreen: fullscreen, count: count, coords: coords,
		displayRect: displayRect, windowRect: windowRect, state: state,
		_setSend: function (fn) { send = fn; }
	};
}
