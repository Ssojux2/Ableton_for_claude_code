// AV Send slot (docs/design/av-1.md 3.1): which row of av_feat / av_wave / av_spec this device writes.
// ES5; embedded in a v8.codebox by m4l/gen/build.py and loaded by node tests.
//
// Inlet 0: slot <0..16> (parameter; 0 = Auto from the track index), init (after live.thisdevice),
//          refresh (every 2 s, so Auto follows track moves and renames).
// Outlet 0: row (float) for the jit.poke~ row inputs: 0..15 = slots 1..16, 16 = not shown
// Outlet 1: status text (set ...) for the device view
inlets = 1;
outlets = 2;

var SLOTS = 16;
var OFF_ROW = 16;  // av_* rows: 0..15 slots, 16 writes nobody reads, 17 master (AV Render; last, see jit.spill)

var state = { slot: 0, ready: false, row: null, status: null };

var self = this;  // Max binds outlet() to the script object, which is the top-level this
var send = function (index, args) {
	outlet.apply(self, [index].concat(args));
};

var makeApi = function (path) {
	return new LiveAPI(path);
};

// 'live_set tracks 3' (Max may quote it) -> 3; return tracks, master or anything else -> null
function trackIndex(path) {
	var m = /^"?live_set tracks (\d+)"?$/.exec(String(path));
	return m ? parseInt(m[1], 10) : null;
}
trackIndex.local = 1;

// -> {row, status}
function resolve() {
	if (state.slot > 0) {
		return { row: state.slot - 1, status: "slot " + state.slot };
	}
	var api = makeApi("this_device canonical_parent");
	var index = trackIndex(api.path);
	if (index === null) {
		return { row: OFF_ROW, status: "Auto: not a track, set Slot" };
	}
	var name = [].concat(api.get("name")).join(" ");
	if (index >= SLOTS) {
		return { row: OFF_ROW, status: "track " + (index + 1) + " > 16, set Slot" };
	}
	return { row: index, status: "slot " + (index + 1) + "  " + name };
}
resolve.local = 1;

function update() {
	if (!state.ready) {
		return;
	}
	var r = resolve();
	if (r.row !== state.row) {
		state.row = r.row;
		send(0, [r.row]);
	}
	if (r.status !== state.status) {
		state.status = r.status;
		send(1, ["set", r.status]);
	}
}
update.local = 1;

function slot(n) {
	state.slot = Math.max(0, Math.min(SLOTS, Math.floor(n)));
	update();
}

function init() {
	state.ready = true;
	update();
}

function refresh() {
	update();
}

if (typeof module !== "undefined" && module.exports) {
	module.exports = {
		slot: slot, init: init, refresh: refresh, trackIndex: trackIndex, state: state, OFF_ROW: OFF_ROW,
		_setSend: function (fn) { send = fn; },
		_setApi: function (fn) { makeApi = fn; }
	};
}
