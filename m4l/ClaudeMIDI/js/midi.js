// Claude MIDI (docs/design/phase-7.md 3.2): Live parameters -> MIDI messages on channel 1.
// Embedded in a v8.codebox by m4l/gen/build.py. ES5 on purpose: the same file runs in Max and in node tests.
//
// Inlet 0: program, program_on, bank_msb, bank_lsb, bank_on, bend, pressure, cc_num <slot> <number>,
//          cc <slot> <value>, resend, send_on_load (parameters), init (after live.thisdevice + delay),
//          flush (20 ms after the last bang of outlet 1)
// Outlet 0: one MIDI message as a list of bytes, for midiout
// Outlet 1: bang, restarts the 20 ms delay, so bank and program changes go out together, bank first
inlets = 1;
outlets = 2;

var SLOTS = 16;
var CC = 176;
var PROGRAM = 192;
var PRESSURE = 208;
var BEND = 224;

// Before init, values are only remembered: when a set opens, the order of the live.* boxes is unknown.
var state = {
	ready: false, dirty: false,  // dirty: a program or bank change waits for flush
	program: 0, programOn: 0, bankMsb: 0, bankLsb: 0, bankOn: 0,
	bend: 8192, bendSent: null, pressure: 0,  // bend: 14-bit wire value, 8192 = centre
	num: [], value: [], sent: [],  // per CC slot; number 0 = off; sent: last value sent, null = none
	resend: 0, sendOnLoad: 1
};
for (var i = 0; i < SLOTS; i++) {
	state.num.push(0);
	state.value.push(0);
	state.sent.push(null);
}

var self = this;  // Max binds outlet() to the script object, which is the top-level this
var send = function (index, args) {
	outlet.apply(self, [index].concat(args));
};

function data(v) {
	return Math.max(0, Math.min(127, Math.round(v)));
}
data.local = 1;

// -1..1 -> 0..16383 with 0 at 8192; the two halves differ by one step, so both ends are reached
function bendValue(v) {
	var x = Math.max(-1, Math.min(1, v));
	return 8192 + Math.round(x * (x >= 0 ? 8191 : 8192));
}
bendValue.local = 1;

function sendProgram() {
	state.dirty = false;
	if (!state.programOn) {
		return;
	}
	if (state.bankOn) {
		send(0, [CC, 0, state.bankMsb]);
		send(0, [CC, 32, state.bankLsb]);
	}
	send(0, [PROGRAM, state.program]);
}
sendProgram.local = 1;

function sendSlot(index) {
	if (state.num[index] === 0) {
		return;
	}
	state.sent[index] = state.value[index];
	send(0, [CC, state.num[index], state.value[index]]);
}
sendSlot.local = 1;

function sendBend() {
	state.bendSent = state.bend;
	send(0, [BEND, state.bend & 127, state.bend >> 7]);
}
sendBend.local = 1;

function sendPressure() {
	send(0, [PRESSURE, state.pressure]);
}
sendPressure.local = 1;

function sendAll() {
	sendProgram();
	for (var i = 0; i < SLOTS; i++) {
		sendSlot(i);
	}
	sendBend();
	sendPressure();
}
sendAll.local = 1;

function programChanged() {
	if (state.ready) {
		state.dirty = true;
		send(1, ["bang"]);
	}
}
programChanged.local = 1;

function program(v) {
	state.program = data(v);
	programChanged();
}

function program_on(v) {
	state.programOn = v ? 1 : 0;
	programChanged();
}

function bank_msb(v) {
	state.bankMsb = data(v);
	programChanged();
}

function bank_lsb(v) {
	state.bankLsb = data(v);
	programChanged();
}

function bank_on(v) {
	state.bankOn = v ? 1 : 0;
}

function bend(v) {
	state.bend = bendValue(v);
	if (state.ready && state.bend !== state.bendSent) {
		sendBend();
	}
}

function pressure(v) {
	state.pressure = data(v);
	if (state.ready) {
		sendPressure();
	}
}

// A new number sends nothing by itself; the next value goes out even when it equals the last one.
function cc_num(slot, v) {
	state.num[slot - 1] = data(v);
	state.sent[slot - 1] = null;
}

function cc(slot, v) {
	state.value[slot - 1] = data(v);
	if (state.ready && state.value[slot - 1] !== state.sent[slot - 1]) {
		sendSlot(slot - 1);
	}
}

// Either direction of the toggle sends everything, so the patch never has to reset the parameter.
function resend(v) {
	var on = v ? 1 : 0;
	var changed = on !== state.resend;
	state.resend = on;
	if (state.ready && changed) {
		sendAll();
	}
}

function send_on_load(v) {
	state.sendOnLoad = v ? 1 : 0;
}

function init() {
	state.ready = true;
	state.dirty = false;
	if (state.sendOnLoad) {
		sendAll();
	}
}

function flush() {
	if (state.dirty) {
		sendProgram();
	}
}

if (typeof module !== "undefined" && module.exports) {
	module.exports = {
		program: program, program_on: program_on, bank_msb: bank_msb, bank_lsb: bank_lsb, bank_on: bank_on,
		bend: bend, pressure: pressure, cc_num: cc_num, cc: cc, resend: resend, send_on_load: send_on_load,
		init: init, flush: flush, state: state,
		_setSend: function (fn) { send = fn; }
	};
}
