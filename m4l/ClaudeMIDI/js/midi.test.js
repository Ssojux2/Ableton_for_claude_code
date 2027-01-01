// node --test m4l/ClaudeMIDI/js/
const test = require("node:test");
const assert = require("node:assert/strict");

const BANG = [1, "bang"];

function fresh() {
	delete require.cache[require.resolve("./midi.js")];
	const m = require("./midi.js");
	const sent = [];
	m._setSend((i, args) => sent.push([i].concat(args)));
	return { m, sent, take: () => sent.splice(0) };
}

// A device after load with nothing sent yet.
function ready() {
	const d = fresh();
	d.m.send_on_load(0);
	d.m.init();
	assert.deepEqual(d.take(), []);
	return d;
}

function fill(m) {
	m.cc(3, 30);
	m.cc_num(3, 74);
	m.cc_num(1, 7);
	m.cc(1, 100);
	m.cc(2, 55);  // slot 2 stays off
	m.pressure(9);
	m.bend(1);
	m.program(5);
	m.program_on(1);
	m.bank_lsb(2);
	m.bank_msb(1);
	m.bank_on(1);
}

const ALL = [
	[0, 176, 0, 1], [0, 176, 32, 2], [0, 192, 5],
	[0, 176, 7, 100], [0, 176, 74, 30],
	[0, 224, 127, 127], [0, 208, 9],
];

test("nothing leaves either outlet before init", () => {
	const { m, sent } = fresh();
	fill(m);
	m.resend(1);
	m.resend(0);
	m.flush();
	assert.deepEqual(sent, []);
});

test("init sends everything once: bank, program, CC slots, bend, pressure", () => {
	const { m, take } = fresh();
	fill(m);
	m.init();
	assert.deepEqual(take(), ALL);
	m.flush();
	assert.deepEqual(take(), [], "the program must not go out twice");
});

test("a new device sends only the centred bend and zero pressure", () => {
	const { m, sent } = fresh();
	m.init();
	assert.deepEqual(sent, [[0, 224, 0, 64], [0, 208, 0]]);
});

test("Send On Load off: neither init nor the following flush sends", () => {
	const { m, sent } = fresh();
	fill(m);
	m.send_on_load(0);
	m.init();
	m.flush();
	assert.deepEqual(sent, []);
});

test("values from before init still go out after a silent init", () => {
	const { m, take } = fresh();
	fill(m);
	m.send_on_load(0);
	m.init();
	m.cc(1, 100);
	m.bend(1);
	assert.deepEqual(take(), [[0, 176, 7, 100], [0, 224, 127, 127]]);
});

test("cc sends its bytes and skips a repeated value", () => {
	const { m, take } = ready();
	m.cc_num(1, 74);
	assert.deepEqual(take(), [], "a number alone sends nothing");
	m.cc(1, 64);
	m.cc(1, 64);
	m.cc(1, 63.6);  // rounds to the same value
	m.cc(1, 65);
	assert.deepEqual(take(), [[0, 176, 74, 64], [0, 176, 74, 65]]);
});

test("slots are independent", () => {
	const { m, take } = ready();
	m.cc_num(1, 74);
	m.cc_num(16, 71);
	m.cc(1, 10);
	m.cc(16, 10);
	assert.deepEqual(take(), [[0, 176, 74, 10], [0, 176, 71, 10]]);
});

test("the same value goes out again on a new number", () => {
	const { m, take } = ready();
	m.cc_num(2, 74);
	m.cc(2, 64);
	m.cc_num(2, 71);
	m.cc(2, 64);
	assert.deepEqual(take(), [[0, 176, 74, 64], [0, 176, 71, 64]]);
});

test("a slot with number 0 is off", () => {
	const { m, take } = ready();
	m.cc(1, 64);
	m.cc_num(1, 74);
	m.cc(1, 64);  // not sent while the slot was off, so it is not a repeat
	m.cc_num(1, 0);
	m.cc(1, 70);
	assert.deepEqual(take(), [[0, 176, 74, 64]]);
});

test("bend covers both ends with 0 in the centre and skips repeats", () => {
	const { m, take } = ready();
	m.bend(0);
	m.bend(0.00001);
	m.bend(1);
	m.bend(-1);
	m.bend(0);
	assert.deepEqual(take(), [[0, 224, 0, 64], [0, 224, 127, 127], [0, 224, 0, 0], [0, 224, 0, 64]]);
});

test("pressure is a two-byte message", () => {
	const { m, take } = ready();
	m.pressure(80);
	assert.deepEqual(take(), [[0, 208, 80]]);
});

test("program and bank changes wait for one flush, bank first", () => {
	const { m, take } = ready();
	m.bank_on(1);
	assert.deepEqual(take(), [], "bank_on is only remembered");
	m.program(5);
	m.program_on(1);
	m.bank_lsb(2);
	m.bank_msb(1);
	assert.deepEqual(take(), [BANG, BANG, BANG, BANG]);
	m.flush();
	assert.deepEqual(take(), [[0, 176, 0, 1], [0, 176, 32, 2], [0, 192, 5]]);
	m.flush();
	assert.deepEqual(take(), []);
});

test("Bank On off sends the program alone", () => {
	const { m, take } = ready();
	m.program_on(1);
	m.bank_msb(1);
	m.program(5);
	take();
	m.flush();
	assert.deepEqual(take(), [[0, 192, 5]]);
});

test("Program On off sends neither bank nor program", () => {
	const { m, take } = ready();
	m.bank_on(1);
	m.bank_msb(1);
	m.program(5);
	take();
	m.flush();
	assert.deepEqual(take(), []);
	m.resend(1);
	assert.deepEqual(take(), [[0, 224, 0, 64], [0, 208, 0]]);
});

test("resend sends everything on each change of its value, in both directions", () => {
	const { m, take } = fresh();
	fill(m);
	m.init();
	take();
	m.resend(0);
	assert.deepEqual(take(), [], "0 is where it started");
	m.resend(1);
	assert.deepEqual(take(), ALL);
	m.resend(1);
	assert.deepEqual(take(), []);
	m.resend(0);
	assert.deepEqual(take(), ALL);
});

test("resend also covers a program change that still waits for flush", () => {
	const { m, take } = ready();
	m.program_on(1);
	m.program(5);
	m.resend(1);
	assert.deepEqual(take(), [BANG, BANG, [0, 192, 5], [0, 224, 0, 64], [0, 208, 0]]);
	m.flush();
	assert.deepEqual(take(), []);
});

test("a Resend left on in the saved set does not count as a change after init", () => {
	const { m, take } = fresh();
	m.resend(1);
	m.init();
	take();
	m.resend(1);
	assert.deepEqual(take(), []);
});

test("values outside the range are clamped, fractions rounded", () => {
	const { m, take } = ready();
	m.cc_num(1, 200);
	m.cc(1, 300);
	m.cc(1, -5);
	m.pressure(127.6);
	m.bend(2);
	m.bend(-2);
	m.program_on(1);
	m.bank_on(1);
	m.program(128);
	m.bank_msb(-1);
	m.bank_lsb(1000);
	m.flush();
	assert.deepEqual(take().filter((x) => x[0] === 0), [
		[0, 176, 127, 127], [0, 176, 127, 0], [0, 208, 127], [0, 224, 127, 127], [0, 224, 0, 0],
		[0, 176, 0, 0], [0, 176, 32, 127], [0, 192, 127],
	]);
});
