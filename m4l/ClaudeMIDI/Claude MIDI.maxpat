{
	"patcher": {
		"fileversion": 1,
		"appversion": {
			"major": 9,
			"minor": 1,
			"revision": 5,
			"architecture": "x64",
			"modernui": 1
		},
		"classnamespace": "box",
		"rect": [
			100.0,
			100.0,
			1000.0,
			2480.0
		],
		"openinpresentation": 1,
		"default_fontsize": 10.0,
		"default_fontface": 0,
		"default_fontname": "Ableton Sans Medium",
		"gridonopen": 1,
		"gridsize": [
			8.0,
			8.0
		],
		"gridsnaponopen": 1,
		"objectsnaponopen": 1,
		"statusbarvisible": 2,
		"toolbarvisible": 1,
		"devicewidth": 930.0,
		"description": "",
		"digest": "",
		"tags": "",
		"boxes": [
			{
				"box": {
					"id": "obj-1",
					"maxclass": "newobj",
					"text": "midiin",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						"int"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						20.0,
						20.0,
						52.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-2",
					"maxclass": "newobj",
					"text": "midiout",
					"numinlets": 1,
					"numoutlets": 0,
					"outlettype": [],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						20.0,
						80.0,
						59.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-3",
					"maxclass": "v8.codebox",
					"code": "// Claude MIDI (docs/design/phase-7.md 3.2): Live parameters -> MIDI messages on channel 1.\n// Embedded in a v8.codebox by m4l/gen/build.py. ES5 on purpose: the same file runs in Max and in node tests.\n//\n// Inlet 0: program, program_on, bank_msb, bank_lsb, bank_on, bend, pressure, cc_num <slot> <number>,\n//          cc <slot> <value>, resend, send_on_load (parameters), init (after live.thisdevice + delay),\n//          flush (20 ms after the last bang of outlet 1)\n// Outlet 0: one MIDI message as a list of bytes, for midiout\n// Outlet 1: bang, restarts the 20 ms delay, so bank and program changes go out together, bank first\ninlets = 1;\noutlets = 2;\n\nvar SLOTS = 16;\nvar CC = 176;\nvar PROGRAM = 192;\nvar PRESSURE = 208;\nvar BEND = 224;\n\n// Before init, values are only remembered: when a set opens, the order of the live.* boxes is unknown.\nvar state = {\n\tready: false, dirty: false,  // dirty: a program or bank change waits for flush\n\tprogram: 0, programOn: 0, bankMsb: 0, bankLsb: 0, bankOn: 0,\n\tbend: 8192, bendSent: null, pressure: 0,  // bend: 14-bit wire value, 8192 = centre\n\tnum: [], value: [], sent: [],  // per CC slot; number 0 = off; sent: last value sent, null = none\n\tresend: 0, sendOnLoad: 1\n};\nfor (var i = 0; i < SLOTS; i++) {\n\tstate.num.push(0);\n\tstate.value.push(0);\n\tstate.sent.push(null);\n}\n\nvar self = this;  // Max binds outlet() to the script object, which is the top-level this\nvar send = function (index, args) {\n\toutlet.apply(self, [index].concat(args));\n};\n\nfunction data(v) {\n\treturn Math.max(0, Math.min(127, Math.round(v)));\n}\ndata.local = 1;\n\n// -1..1 -> 0..16383 with 0 at 8192; the two halves differ by one step, so both ends are reached\nfunction bendValue(v) {\n\tvar x = Math.max(-1, Math.min(1, v));\n\treturn 8192 + Math.round(x * (x >= 0 ? 8191 : 8192));\n}\nbendValue.local = 1;\n\nfunction sendProgram() {\n\tstate.dirty = false;\n\tif (!state.programOn) {\n\t\treturn;\n\t}\n\tif (state.bankOn) {\n\t\tsend(0, [CC, 0, state.bankMsb]);\n\t\tsend(0, [CC, 32, state.bankLsb]);\n\t}\n\tsend(0, [PROGRAM, state.program]);\n}\nsendProgram.local = 1;\n\nfunction sendSlot(index) {\n\tif (state.num[index] === 0) {\n\t\treturn;\n\t}\n\tstate.sent[index] = state.value[index];\n\tsend(0, [CC, state.num[index], state.value[index]]);\n}\nsendSlot.local = 1;\n\nfunction sendBend() {\n\tstate.bendSent = state.bend;\n\tsend(0, [BEND, state.bend & 127, state.bend >> 7]);\n}\nsendBend.local = 1;\n\nfunction sendPressure() {\n\tsend(0, [PRESSURE, state.pressure]);\n}\nsendPressure.local = 1;\n\nfunction sendAll() {\n\tsendProgram();\n\tfor (var i = 0; i < SLOTS; i++) {\n\t\tsendSlot(i);\n\t}\n\tsendBend();\n\tsendPressure();\n}\nsendAll.local = 1;\n\nfunction programChanged() {\n\tif (state.ready) {\n\t\tstate.dirty = true;\n\t\tsend(1, [\"bang\"]);\n\t}\n}\nprogramChanged.local = 1;\n\nfunction program(v) {\n\tstate.program = data(v);\n\tprogramChanged();\n}\n\nfunction program_on(v) {\n\tstate.programOn = v ? 1 : 0;\n\tprogramChanged();\n}\n\nfunction bank_msb(v) {\n\tstate.bankMsb = data(v);\n\tprogramChanged();\n}\n\nfunction bank_lsb(v) {\n\tstate.bankLsb = data(v);\n\tprogramChanged();\n}\n\nfunction bank_on(v) {\n\tstate.bankOn = v ? 1 : 0;\n}\n\nfunction bend(v) {\n\tstate.bend = bendValue(v);\n\tif (state.ready && state.bend !== state.bendSent) {\n\t\tsendBend();\n\t}\n}\n\nfunction pressure(v) {\n\tstate.pressure = data(v);\n\tif (state.ready) {\n\t\tsendPressure();\n\t}\n}\n\n// A new number sends nothing by itself; the next value goes out even when it equals the last one.\nfunction cc_num(slot, v) {\n\tstate.num[slot - 1] = data(v);\n\tstate.sent[slot - 1] = null;\n}\n\nfunction cc(slot, v) {\n\tstate.value[slot - 1] = data(v);\n\tif (state.ready && state.value[slot - 1] !== state.sent[slot - 1]) {\n\t\tsendSlot(slot - 1);\n\t}\n}\n\n// Either direction of the toggle sends everything, so the patch never has to reset the parameter.\nfunction resend(v) {\n\tvar on = v ? 1 : 0;\n\tvar changed = on !== state.resend;\n\tstate.resend = on;\n\tif (state.ready && changed) {\n\t\tsendAll();\n\t}\n}\n\nfunction send_on_load(v) {\n\tstate.sendOnLoad = v ? 1 : 0;\n}\n\nfunction init() {\n\tstate.ready = true;\n\tstate.dirty = false;\n\tif (state.sendOnLoad) {\n\t\tsendAll();\n\t}\n}\n\nfunction flush() {\n\tif (state.dirty) {\n\t\tsendProgram();\n\t}\n}\n\nif (typeof module !== \"undefined\" && module.exports) {\n\tmodule.exports = {\n\t\tprogram: program, program_on: program_on, bank_msb: bank_msb, bank_lsb: bank_lsb, bank_on: bank_on,\n\t\tbend: bend, pressure: pressure, cc_num: cc_num, cc: cc, resend: resend, send_on_load: send_on_load,\n\t\tinit: init, flush: flush, state: state,\n\t\t_setSend: function (fn) { send = fn; }\n\t};\n}\n",
					"filename": "none",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						""
					],
					"fontname": "Menlo",
					"fontsize": 10.0,
					"saved_object_attributes": {
						"parameter_enable": 0
					},
					"patching_rect": [
						190.0,
						20.0,
						300.0,
						120.0
					]
				}
			},
			{
				"box": {
					"id": "obj-4",
					"maxclass": "newobj",
					"text": "midiout",
					"numinlets": 1,
					"numoutlets": 0,
					"outlettype": [],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						190.0,
						200.0,
						59.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-5",
					"maxclass": "newobj",
					"text": "delay 20",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"bang"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						360.0,
						200.0,
						66.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-6",
					"maxclass": "message",
					"text": "flush",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						360.0,
						230.0,
						45.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-7",
					"maxclass": "comment",
					"text": "Claude MIDI",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 11.0,
					"patching_rect": [
						190.0,
						260.0,
						200.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						8.0,
						4.0,
						200.0,
						18.0
					]
				}
			},
			{
				"box": {
					"id": "obj-8",
					"maxclass": "comment",
					"text": "Program",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						20.0,
						90.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						8.0,
						24.0,
						72.0,
						18.0
					]
				}
			},
			{
				"box": {
					"id": "obj-9",
					"maxclass": "live.numbox",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						"float"
					],
					"parameter_enable": 1,
					"varname": "program",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "Program",
							"parameter_shortname": "Program",
							"parameter_linknames": 0,
							"parameter_modmode": 0,
							"parameter_initial_enable": 1,
							"parameter_type": 1,
							"parameter_mmin": 0,
							"parameter_mmax": 127,
							"parameter_initial": [
								0
							],
							"parameter_unitstyle": 0
						}
					},
					"patching_rect": [
						870.0,
						20.0,
						44.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						80.0,
						25.0,
						50.0,
						15.0
					]
				}
			},
			{
				"box": {
					"id": "obj-10",
					"maxclass": "newobj",
					"text": "i 0",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"int"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1040.0,
						20.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-11",
					"maxclass": "newobj",
					"text": "prepend program",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1210.0,
						20.0,
						115.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-12",
					"maxclass": "comment",
					"text": "Program On",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						80.0,
						90.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						8.0,
						44.0,
						72.0,
						18.0
					]
				}
			},
			{
				"box": {
					"id": "obj-13",
					"maxclass": "live.toggle",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"parameter_enable": 1,
					"varname": "program_on",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "Program On",
							"parameter_shortname": "Program On",
							"parameter_linknames": 0,
							"parameter_modmode": 0,
							"parameter_initial_enable": 1,
							"parameter_type": 2,
							"parameter_enum": [
								"off",
								"on"
							],
							"parameter_mmax": 1,
							"parameter_initial": [
								0
							]
						}
					},
					"patching_rect": [
						870.0,
						80.0,
						15.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						80.0,
						45.0,
						15.0,
						15.0
					]
				}
			},
			{
				"box": {
					"id": "obj-14",
					"maxclass": "newobj",
					"text": "i 0",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"int"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1040.0,
						80.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-15",
					"maxclass": "newobj",
					"text": "prepend program_on",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1210.0,
						80.0,
						136.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-16",
					"maxclass": "comment",
					"text": "Bank MSB",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						140.0,
						90.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						8.0,
						64.0,
						72.0,
						18.0
					]
				}
			},
			{
				"box": {
					"id": "obj-17",
					"maxclass": "live.numbox",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						"float"
					],
					"parameter_enable": 1,
					"varname": "bank_msb",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "Bank MSB",
							"parameter_shortname": "Bank MSB",
							"parameter_linknames": 0,
							"parameter_modmode": 0,
							"parameter_initial_enable": 1,
							"parameter_type": 1,
							"parameter_mmin": 0,
							"parameter_mmax": 127,
							"parameter_initial": [
								0
							],
							"parameter_unitstyle": 0
						}
					},
					"patching_rect": [
						870.0,
						140.0,
						44.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						80.0,
						65.0,
						50.0,
						15.0
					]
				}
			},
			{
				"box": {
					"id": "obj-18",
					"maxclass": "newobj",
					"text": "i 0",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"int"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1040.0,
						140.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-19",
					"maxclass": "newobj",
					"text": "prepend bank_msb",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1210.0,
						140.0,
						122.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-20",
					"maxclass": "comment",
					"text": "Bank LSB",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						200.0,
						90.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						8.0,
						84.0,
						72.0,
						18.0
					]
				}
			},
			{
				"box": {
					"id": "obj-21",
					"maxclass": "live.numbox",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						"float"
					],
					"parameter_enable": 1,
					"varname": "bank_lsb",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "Bank LSB",
							"parameter_shortname": "Bank LSB",
							"parameter_linknames": 0,
							"parameter_modmode": 0,
							"parameter_initial_enable": 1,
							"parameter_type": 1,
							"parameter_mmin": 0,
							"parameter_mmax": 127,
							"parameter_initial": [
								0
							],
							"parameter_unitstyle": 0
						}
					},
					"patching_rect": [
						870.0,
						200.0,
						44.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						80.0,
						85.0,
						50.0,
						15.0
					]
				}
			},
			{
				"box": {
					"id": "obj-22",
					"maxclass": "newobj",
					"text": "i 0",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"int"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1040.0,
						200.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-23",
					"maxclass": "newobj",
					"text": "prepend bank_lsb",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1210.0,
						200.0,
						122.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-24",
					"maxclass": "comment",
					"text": "Bank On",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						260.0,
						90.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						8.0,
						104.0,
						72.0,
						18.0
					]
				}
			},
			{
				"box": {
					"id": "obj-25",
					"maxclass": "live.toggle",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"parameter_enable": 1,
					"varname": "bank_on",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "Bank On",
							"parameter_shortname": "Bank On",
							"parameter_linknames": 0,
							"parameter_modmode": 0,
							"parameter_initial_enable": 1,
							"parameter_type": 2,
							"parameter_enum": [
								"off",
								"on"
							],
							"parameter_mmax": 1,
							"parameter_initial": [
								0
							]
						}
					},
					"patching_rect": [
						870.0,
						260.0,
						15.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						80.0,
						105.0,
						15.0,
						15.0
					]
				}
			},
			{
				"box": {
					"id": "obj-26",
					"maxclass": "newobj",
					"text": "i 0",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"int"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1040.0,
						260.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-27",
					"maxclass": "newobj",
					"text": "prepend bank_on",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1210.0,
						260.0,
						115.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-28",
					"maxclass": "comment",
					"text": "Pitch Bend",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						320.0,
						90.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						8.0,
						124.0,
						72.0,
						18.0
					]
				}
			},
			{
				"box": {
					"id": "obj-29",
					"maxclass": "live.numbox",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						"float"
					],
					"parameter_enable": 1,
					"varname": "pitch_bend",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "Pitch Bend",
							"parameter_shortname": "Pitch Bend",
							"parameter_linknames": 0,
							"parameter_modmode": 0,
							"parameter_initial_enable": 1,
							"parameter_type": 0,
							"parameter_mmin": -1.0,
							"parameter_mmax": 1.0,
							"parameter_initial": [
								0.0
							],
							"parameter_unitstyle": 1
						}
					},
					"patching_rect": [
						870.0,
						320.0,
						44.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						80.0,
						125.0,
						50.0,
						15.0
					]
				}
			},
			{
				"box": {
					"id": "obj-30",
					"maxclass": "newobj",
					"text": "f 0.0",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"float"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1040.0,
						320.0,
						45.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-31",
					"maxclass": "newobj",
					"text": "prepend bend",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1210.0,
						320.0,
						94.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-32",
					"maxclass": "comment",
					"text": "Pressure",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						380.0,
						90.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						8.0,
						144.0,
						72.0,
						18.0
					]
				}
			},
			{
				"box": {
					"id": "obj-33",
					"maxclass": "live.numbox",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						"float"
					],
					"parameter_enable": 1,
					"varname": "pressure",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "Pressure",
							"parameter_shortname": "Pressure",
							"parameter_linknames": 0,
							"parameter_modmode": 0,
							"parameter_initial_enable": 1,
							"parameter_type": 1,
							"parameter_mmin": 0,
							"parameter_mmax": 127,
							"parameter_initial": [
								0
							],
							"parameter_unitstyle": 0
						}
					},
					"patching_rect": [
						870.0,
						380.0,
						44.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						80.0,
						145.0,
						50.0,
						15.0
					]
				}
			},
			{
				"box": {
					"id": "obj-34",
					"maxclass": "newobj",
					"text": "i 0",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"int"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1040.0,
						380.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-35",
					"maxclass": "newobj",
					"text": "prepend pressure",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1210.0,
						380.0,
						122.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-36",
					"maxclass": "comment",
					"text": "CC 1 Num",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						440.0,
						90.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						160.0,
						24.0,
						72.0,
						18.0
					]
				}
			},
			{
				"box": {
					"id": "obj-37",
					"maxclass": "live.numbox",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						"float"
					],
					"parameter_enable": 1,
					"varname": "cc_1_num",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "CC 1 Num",
							"parameter_shortname": "CC 1 Num",
							"parameter_linknames": 0,
							"parameter_modmode": 0,
							"parameter_initial_enable": 1,
							"parameter_type": 1,
							"parameter_mmin": 0,
							"parameter_mmax": 127,
							"parameter_initial": [
								0
							],
							"parameter_unitstyle": 0
						}
					},
					"patching_rect": [
						870.0,
						440.0,
						44.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						232.0,
						25.0,
						50.0,
						15.0
					]
				}
			},
			{
				"box": {
					"id": "obj-38",
					"maxclass": "newobj",
					"text": "i 0",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"int"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1040.0,
						440.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-39",
					"maxclass": "newobj",
					"text": "prepend cc_num 1",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1210.0,
						440.0,
						122.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-40",
					"maxclass": "comment",
					"text": "CC 1",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						500.0,
						90.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						160.0,
						44.0,
						72.0,
						18.0
					]
				}
			},
			{
				"box": {
					"id": "obj-41",
					"maxclass": "live.numbox",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						"float"
					],
					"parameter_enable": 1,
					"varname": "cc_1",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "CC 1",
							"parameter_shortname": "CC 1",
							"parameter_linknames": 0,
							"parameter_modmode": 0,
							"parameter_initial_enable": 1,
							"parameter_type": 1,
							"parameter_mmin": 0,
							"parameter_mmax": 127,
							"parameter_initial": [
								0
							],
							"parameter_unitstyle": 0
						}
					},
					"patching_rect": [
						870.0,
						500.0,
						44.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						232.0,
						45.0,
						50.0,
						15.0
					]
				}
			},
			{
				"box": {
					"id": "obj-42",
					"maxclass": "newobj",
					"text": "i 0",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"int"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1040.0,
						500.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-43",
					"maxclass": "newobj",
					"text": "prepend cc 1",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1210.0,
						500.0,
						94.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-44",
					"maxclass": "comment",
					"text": "CC 2 Num",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						560.0,
						90.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						160.0,
						64.0,
						72.0,
						18.0
					]
				}
			},
			{
				"box": {
					"id": "obj-45",
					"maxclass": "live.numbox",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						"float"
					],
					"parameter_enable": 1,
					"varname": "cc_2_num",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "CC 2 Num",
							"parameter_shortname": "CC 2 Num",
							"parameter_linknames": 0,
							"parameter_modmode": 0,
							"parameter_initial_enable": 1,
							"parameter_type": 1,
							"parameter_mmin": 0,
							"parameter_mmax": 127,
							"parameter_initial": [
								0
							],
							"parameter_unitstyle": 0
						}
					},
					"patching_rect": [
						870.0,
						560.0,
						44.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						232.0,
						65.0,
						50.0,
						15.0
					]
				}
			},
			{
				"box": {
					"id": "obj-46",
					"maxclass": "newobj",
					"text": "i 0",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"int"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1040.0,
						560.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-47",
					"maxclass": "newobj",
					"text": "prepend cc_num 2",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1210.0,
						560.0,
						122.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-48",
					"maxclass": "comment",
					"text": "CC 2",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						620.0,
						90.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						160.0,
						84.0,
						72.0,
						18.0
					]
				}
			},
			{
				"box": {
					"id": "obj-49",
					"maxclass": "live.numbox",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						"float"
					],
					"parameter_enable": 1,
					"varname": "cc_2",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "CC 2",
							"parameter_shortname": "CC 2",
							"parameter_linknames": 0,
							"parameter_modmode": 0,
							"parameter_initial_enable": 1,
							"parameter_type": 1,
							"parameter_mmin": 0,
							"parameter_mmax": 127,
							"parameter_initial": [
								0
							],
							"parameter_unitstyle": 0
						}
					},
					"patching_rect": [
						870.0,
						620.0,
						44.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						232.0,
						85.0,
						50.0,
						15.0
					]
				}
			},
			{
				"box": {
					"id": "obj-50",
					"maxclass": "newobj",
					"text": "i 0",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"int"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1040.0,
						620.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-51",
					"maxclass": "newobj",
					"text": "prepend cc 2",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1210.0,
						620.0,
						94.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-52",
					"maxclass": "comment",
					"text": "CC 3 Num",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						680.0,
						90.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						160.0,
						104.0,
						72.0,
						18.0
					]
				}
			},
			{
				"box": {
					"id": "obj-53",
					"maxclass": "live.numbox",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						"float"
					],
					"parameter_enable": 1,
					"varname": "cc_3_num",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "CC 3 Num",
							"parameter_shortname": "CC 3 Num",
							"parameter_linknames": 0,
							"parameter_modmode": 0,
							"parameter_initial_enable": 1,
							"parameter_type": 1,
							"parameter_mmin": 0,
							"parameter_mmax": 127,
							"parameter_initial": [
								0
							],
							"parameter_unitstyle": 0
						}
					},
					"patching_rect": [
						870.0,
						680.0,
						44.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						232.0,
						105.0,
						50.0,
						15.0
					]
				}
			},
			{
				"box": {
					"id": "obj-54",
					"maxclass": "newobj",
					"text": "i 0",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"int"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1040.0,
						680.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-55",
					"maxclass": "newobj",
					"text": "prepend cc_num 3",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1210.0,
						680.0,
						122.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-56",
					"maxclass": "comment",
					"text": "CC 3",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						740.0,
						90.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						160.0,
						124.0,
						72.0,
						18.0
					]
				}
			},
			{
				"box": {
					"id": "obj-57",
					"maxclass": "live.numbox",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						"float"
					],
					"parameter_enable": 1,
					"varname": "cc_3",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "CC 3",
							"parameter_shortname": "CC 3",
							"parameter_linknames": 0,
							"parameter_modmode": 0,
							"parameter_initial_enable": 1,
							"parameter_type": 1,
							"parameter_mmin": 0,
							"parameter_mmax": 127,
							"parameter_initial": [
								0
							],
							"parameter_unitstyle": 0
						}
					},
					"patching_rect": [
						870.0,
						740.0,
						44.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						232.0,
						125.0,
						50.0,
						15.0
					]
				}
			},
			{
				"box": {
					"id": "obj-58",
					"maxclass": "newobj",
					"text": "i 0",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"int"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1040.0,
						740.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-59",
					"maxclass": "newobj",
					"text": "prepend cc 3",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1210.0,
						740.0,
						94.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-60",
					"maxclass": "comment",
					"text": "CC 4 Num",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						800.0,
						90.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						160.0,
						144.0,
						72.0,
						18.0
					]
				}
			},
			{
				"box": {
					"id": "obj-61",
					"maxclass": "live.numbox",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						"float"
					],
					"parameter_enable": 1,
					"varname": "cc_4_num",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "CC 4 Num",
							"parameter_shortname": "CC 4 Num",
							"parameter_linknames": 0,
							"parameter_modmode": 0,
							"parameter_initial_enable": 1,
							"parameter_type": 1,
							"parameter_mmin": 0,
							"parameter_mmax": 127,
							"parameter_initial": [
								0
							],
							"parameter_unitstyle": 0
						}
					},
					"patching_rect": [
						870.0,
						800.0,
						44.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						232.0,
						145.0,
						50.0,
						15.0
					]
				}
			},
			{
				"box": {
					"id": "obj-62",
					"maxclass": "newobj",
					"text": "i 0",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"int"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1040.0,
						800.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-63",
					"maxclass": "newobj",
					"text": "prepend cc_num 4",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1210.0,
						800.0,
						122.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-64",
					"maxclass": "comment",
					"text": "CC 4",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						860.0,
						90.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						312.0,
						24.0,
						72.0,
						18.0
					]
				}
			},
			{
				"box": {
					"id": "obj-65",
					"maxclass": "live.numbox",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						"float"
					],
					"parameter_enable": 1,
					"varname": "cc_4",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "CC 4",
							"parameter_shortname": "CC 4",
							"parameter_linknames": 0,
							"parameter_modmode": 0,
							"parameter_initial_enable": 1,
							"parameter_type": 1,
							"parameter_mmin": 0,
							"parameter_mmax": 127,
							"parameter_initial": [
								0
							],
							"parameter_unitstyle": 0
						}
					},
					"patching_rect": [
						870.0,
						860.0,
						44.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						384.0,
						25.0,
						50.0,
						15.0
					]
				}
			},
			{
				"box": {
					"id": "obj-66",
					"maxclass": "newobj",
					"text": "i 0",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"int"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1040.0,
						860.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-67",
					"maxclass": "newobj",
					"text": "prepend cc 4",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1210.0,
						860.0,
						94.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-68",
					"maxclass": "comment",
					"text": "CC 5 Num",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						920.0,
						90.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						312.0,
						44.0,
						72.0,
						18.0
					]
				}
			},
			{
				"box": {
					"id": "obj-69",
					"maxclass": "live.numbox",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						"float"
					],
					"parameter_enable": 1,
					"varname": "cc_5_num",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "CC 5 Num",
							"parameter_shortname": "CC 5 Num",
							"parameter_linknames": 0,
							"parameter_modmode": 0,
							"parameter_initial_enable": 1,
							"parameter_type": 1,
							"parameter_mmin": 0,
							"parameter_mmax": 127,
							"parameter_initial": [
								0
							],
							"parameter_unitstyle": 0
						}
					},
					"patching_rect": [
						870.0,
						920.0,
						44.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						384.0,
						45.0,
						50.0,
						15.0
					]
				}
			},
			{
				"box": {
					"id": "obj-70",
					"maxclass": "newobj",
					"text": "i 0",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"int"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1040.0,
						920.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-71",
					"maxclass": "newobj",
					"text": "prepend cc_num 5",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1210.0,
						920.0,
						122.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-72",
					"maxclass": "comment",
					"text": "CC 5",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						980.0,
						90.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						312.0,
						64.0,
						72.0,
						18.0
					]
				}
			},
			{
				"box": {
					"id": "obj-73",
					"maxclass": "live.numbox",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						"float"
					],
					"parameter_enable": 1,
					"varname": "cc_5",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "CC 5",
							"parameter_shortname": "CC 5",
							"parameter_linknames": 0,
							"parameter_modmode": 0,
							"parameter_initial_enable": 1,
							"parameter_type": 1,
							"parameter_mmin": 0,
							"parameter_mmax": 127,
							"parameter_initial": [
								0
							],
							"parameter_unitstyle": 0
						}
					},
					"patching_rect": [
						870.0,
						980.0,
						44.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						384.0,
						65.0,
						50.0,
						15.0
					]
				}
			},
			{
				"box": {
					"id": "obj-74",
					"maxclass": "newobj",
					"text": "i 0",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"int"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1040.0,
						980.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-75",
					"maxclass": "newobj",
					"text": "prepend cc 5",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1210.0,
						980.0,
						94.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-76",
					"maxclass": "comment",
					"text": "CC 6 Num",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						1040.0,
						90.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						312.0,
						84.0,
						72.0,
						18.0
					]
				}
			},
			{
				"box": {
					"id": "obj-77",
					"maxclass": "live.numbox",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						"float"
					],
					"parameter_enable": 1,
					"varname": "cc_6_num",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "CC 6 Num",
							"parameter_shortname": "CC 6 Num",
							"parameter_linknames": 0,
							"parameter_modmode": 0,
							"parameter_initial_enable": 1,
							"parameter_type": 1,
							"parameter_mmin": 0,
							"parameter_mmax": 127,
							"parameter_initial": [
								0
							],
							"parameter_unitstyle": 0
						}
					},
					"patching_rect": [
						870.0,
						1040.0,
						44.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						384.0,
						85.0,
						50.0,
						15.0
					]
				}
			},
			{
				"box": {
					"id": "obj-78",
					"maxclass": "newobj",
					"text": "i 0",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"int"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1040.0,
						1040.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-79",
					"maxclass": "newobj",
					"text": "prepend cc_num 6",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1210.0,
						1040.0,
						122.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-80",
					"maxclass": "comment",
					"text": "CC 6",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						1100.0,
						90.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						312.0,
						104.0,
						72.0,
						18.0
					]
				}
			},
			{
				"box": {
					"id": "obj-81",
					"maxclass": "live.numbox",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						"float"
					],
					"parameter_enable": 1,
					"varname": "cc_6",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "CC 6",
							"parameter_shortname": "CC 6",
							"parameter_linknames": 0,
							"parameter_modmode": 0,
							"parameter_initial_enable": 1,
							"parameter_type": 1,
							"parameter_mmin": 0,
							"parameter_mmax": 127,
							"parameter_initial": [
								0
							],
							"parameter_unitstyle": 0
						}
					},
					"patching_rect": [
						870.0,
						1100.0,
						44.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						384.0,
						105.0,
						50.0,
						15.0
					]
				}
			},
			{
				"box": {
					"id": "obj-82",
					"maxclass": "newobj",
					"text": "i 0",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"int"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1040.0,
						1100.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-83",
					"maxclass": "newobj",
					"text": "prepend cc 6",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1210.0,
						1100.0,
						94.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-84",
					"maxclass": "comment",
					"text": "CC 7 Num",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						1160.0,
						90.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						312.0,
						124.0,
						72.0,
						18.0
					]
				}
			},
			{
				"box": {
					"id": "obj-85",
					"maxclass": "live.numbox",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						"float"
					],
					"parameter_enable": 1,
					"varname": "cc_7_num",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "CC 7 Num",
							"parameter_shortname": "CC 7 Num",
							"parameter_linknames": 0,
							"parameter_modmode": 0,
							"parameter_initial_enable": 1,
							"parameter_type": 1,
							"parameter_mmin": 0,
							"parameter_mmax": 127,
							"parameter_initial": [
								0
							],
							"parameter_unitstyle": 0
						}
					},
					"patching_rect": [
						870.0,
						1160.0,
						44.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						384.0,
						125.0,
						50.0,
						15.0
					]
				}
			},
			{
				"box": {
					"id": "obj-86",
					"maxclass": "newobj",
					"text": "i 0",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"int"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1040.0,
						1160.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-87",
					"maxclass": "newobj",
					"text": "prepend cc_num 7",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1210.0,
						1160.0,
						122.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-88",
					"maxclass": "comment",
					"text": "CC 7",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						1220.0,
						90.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						312.0,
						144.0,
						72.0,
						18.0
					]
				}
			},
			{
				"box": {
					"id": "obj-89",
					"maxclass": "live.numbox",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						"float"
					],
					"parameter_enable": 1,
					"varname": "cc_7",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "CC 7",
							"parameter_shortname": "CC 7",
							"parameter_linknames": 0,
							"parameter_modmode": 0,
							"parameter_initial_enable": 1,
							"parameter_type": 1,
							"parameter_mmin": 0,
							"parameter_mmax": 127,
							"parameter_initial": [
								0
							],
							"parameter_unitstyle": 0
						}
					},
					"patching_rect": [
						870.0,
						1220.0,
						44.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						384.0,
						145.0,
						50.0,
						15.0
					]
				}
			},
			{
				"box": {
					"id": "obj-90",
					"maxclass": "newobj",
					"text": "i 0",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"int"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1040.0,
						1220.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-91",
					"maxclass": "newobj",
					"text": "prepend cc 7",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1210.0,
						1220.0,
						94.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-92",
					"maxclass": "comment",
					"text": "CC 8 Num",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						1280.0,
						90.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						464.0,
						24.0,
						72.0,
						18.0
					]
				}
			},
			{
				"box": {
					"id": "obj-93",
					"maxclass": "live.numbox",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						"float"
					],
					"parameter_enable": 1,
					"varname": "cc_8_num",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "CC 8 Num",
							"parameter_shortname": "CC 8 Num",
							"parameter_linknames": 0,
							"parameter_modmode": 0,
							"parameter_initial_enable": 1,
							"parameter_type": 1,
							"parameter_mmin": 0,
							"parameter_mmax": 127,
							"parameter_initial": [
								0
							],
							"parameter_unitstyle": 0
						}
					},
					"patching_rect": [
						870.0,
						1280.0,
						44.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						536.0,
						25.0,
						50.0,
						15.0
					]
				}
			},
			{
				"box": {
					"id": "obj-94",
					"maxclass": "newobj",
					"text": "i 0",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"int"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1040.0,
						1280.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-95",
					"maxclass": "newobj",
					"text": "prepend cc_num 8",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1210.0,
						1280.0,
						122.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-96",
					"maxclass": "comment",
					"text": "CC 8",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						1340.0,
						90.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						464.0,
						44.0,
						72.0,
						18.0
					]
				}
			},
			{
				"box": {
					"id": "obj-97",
					"maxclass": "live.numbox",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						"float"
					],
					"parameter_enable": 1,
					"varname": "cc_8",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "CC 8",
							"parameter_shortname": "CC 8",
							"parameter_linknames": 0,
							"parameter_modmode": 0,
							"parameter_initial_enable": 1,
							"parameter_type": 1,
							"parameter_mmin": 0,
							"parameter_mmax": 127,
							"parameter_initial": [
								0
							],
							"parameter_unitstyle": 0
						}
					},
					"patching_rect": [
						870.0,
						1340.0,
						44.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						536.0,
						45.0,
						50.0,
						15.0
					]
				}
			},
			{
				"box": {
					"id": "obj-98",
					"maxclass": "newobj",
					"text": "i 0",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"int"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1040.0,
						1340.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-99",
					"maxclass": "newobj",
					"text": "prepend cc 8",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1210.0,
						1340.0,
						94.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-100",
					"maxclass": "comment",
					"text": "CC 9 Num",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						1400.0,
						90.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						464.0,
						64.0,
						72.0,
						18.0
					]
				}
			},
			{
				"box": {
					"id": "obj-101",
					"maxclass": "live.numbox",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						"float"
					],
					"parameter_enable": 1,
					"varname": "cc_9_num",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "CC 9 Num",
							"parameter_shortname": "CC 9 Num",
							"parameter_linknames": 0,
							"parameter_modmode": 0,
							"parameter_initial_enable": 1,
							"parameter_type": 1,
							"parameter_mmin": 0,
							"parameter_mmax": 127,
							"parameter_initial": [
								0
							],
							"parameter_unitstyle": 0
						}
					},
					"patching_rect": [
						870.0,
						1400.0,
						44.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						536.0,
						65.0,
						50.0,
						15.0
					]
				}
			},
			{
				"box": {
					"id": "obj-102",
					"maxclass": "newobj",
					"text": "i 0",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"int"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1040.0,
						1400.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-103",
					"maxclass": "newobj",
					"text": "prepend cc_num 9",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1210.0,
						1400.0,
						122.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-104",
					"maxclass": "comment",
					"text": "CC 9",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						1460.0,
						90.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						464.0,
						84.0,
						72.0,
						18.0
					]
				}
			},
			{
				"box": {
					"id": "obj-105",
					"maxclass": "live.numbox",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						"float"
					],
					"parameter_enable": 1,
					"varname": "cc_9",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "CC 9",
							"parameter_shortname": "CC 9",
							"parameter_linknames": 0,
							"parameter_modmode": 0,
							"parameter_initial_enable": 1,
							"parameter_type": 1,
							"parameter_mmin": 0,
							"parameter_mmax": 127,
							"parameter_initial": [
								0
							],
							"parameter_unitstyle": 0
						}
					},
					"patching_rect": [
						870.0,
						1460.0,
						44.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						536.0,
						85.0,
						50.0,
						15.0
					]
				}
			},
			{
				"box": {
					"id": "obj-106",
					"maxclass": "newobj",
					"text": "i 0",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"int"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1040.0,
						1460.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-107",
					"maxclass": "newobj",
					"text": "prepend cc 9",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1210.0,
						1460.0,
						94.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-108",
					"maxclass": "comment",
					"text": "CC 10 Num",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						1520.0,
						90.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						464.0,
						104.0,
						72.0,
						18.0
					]
				}
			},
			{
				"box": {
					"id": "obj-109",
					"maxclass": "live.numbox",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						"float"
					],
					"parameter_enable": 1,
					"varname": "cc_10_num",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "CC 10 Num",
							"parameter_shortname": "CC 10 Num",
							"parameter_linknames": 0,
							"parameter_modmode": 0,
							"parameter_initial_enable": 1,
							"parameter_type": 1,
							"parameter_mmin": 0,
							"parameter_mmax": 127,
							"parameter_initial": [
								0
							],
							"parameter_unitstyle": 0
						}
					},
					"patching_rect": [
						870.0,
						1520.0,
						44.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						536.0,
						105.0,
						50.0,
						15.0
					]
				}
			},
			{
				"box": {
					"id": "obj-110",
					"maxclass": "newobj",
					"text": "i 0",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"int"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1040.0,
						1520.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-111",
					"maxclass": "newobj",
					"text": "prepend cc_num 10",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1210.0,
						1520.0,
						129.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-112",
					"maxclass": "comment",
					"text": "CC 10",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						1580.0,
						90.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						464.0,
						124.0,
						72.0,
						18.0
					]
				}
			},
			{
				"box": {
					"id": "obj-113",
					"maxclass": "live.numbox",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						"float"
					],
					"parameter_enable": 1,
					"varname": "cc_10",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "CC 10",
							"parameter_shortname": "CC 10",
							"parameter_linknames": 0,
							"parameter_modmode": 0,
							"parameter_initial_enable": 1,
							"parameter_type": 1,
							"parameter_mmin": 0,
							"parameter_mmax": 127,
							"parameter_initial": [
								0
							],
							"parameter_unitstyle": 0
						}
					},
					"patching_rect": [
						870.0,
						1580.0,
						44.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						536.0,
						125.0,
						50.0,
						15.0
					]
				}
			},
			{
				"box": {
					"id": "obj-114",
					"maxclass": "newobj",
					"text": "i 0",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"int"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1040.0,
						1580.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-115",
					"maxclass": "newobj",
					"text": "prepend cc 10",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1210.0,
						1580.0,
						101.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-116",
					"maxclass": "comment",
					"text": "CC 11 Num",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						1640.0,
						90.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						464.0,
						144.0,
						72.0,
						18.0
					]
				}
			},
			{
				"box": {
					"id": "obj-117",
					"maxclass": "live.numbox",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						"float"
					],
					"parameter_enable": 1,
					"varname": "cc_11_num",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "CC 11 Num",
							"parameter_shortname": "CC 11 Num",
							"parameter_linknames": 0,
							"parameter_modmode": 0,
							"parameter_initial_enable": 1,
							"parameter_type": 1,
							"parameter_mmin": 0,
							"parameter_mmax": 127,
							"parameter_initial": [
								0
							],
							"parameter_unitstyle": 0
						}
					},
					"patching_rect": [
						870.0,
						1640.0,
						44.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						536.0,
						145.0,
						50.0,
						15.0
					]
				}
			},
			{
				"box": {
					"id": "obj-118",
					"maxclass": "newobj",
					"text": "i 0",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"int"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1040.0,
						1640.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-119",
					"maxclass": "newobj",
					"text": "prepend cc_num 11",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1210.0,
						1640.0,
						129.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-120",
					"maxclass": "comment",
					"text": "CC 11",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						1700.0,
						90.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						616.0,
						24.0,
						72.0,
						18.0
					]
				}
			},
			{
				"box": {
					"id": "obj-121",
					"maxclass": "live.numbox",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						"float"
					],
					"parameter_enable": 1,
					"varname": "cc_11",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "CC 11",
							"parameter_shortname": "CC 11",
							"parameter_linknames": 0,
							"parameter_modmode": 0,
							"parameter_initial_enable": 1,
							"parameter_type": 1,
							"parameter_mmin": 0,
							"parameter_mmax": 127,
							"parameter_initial": [
								0
							],
							"parameter_unitstyle": 0
						}
					},
					"patching_rect": [
						870.0,
						1700.0,
						44.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						688.0,
						25.0,
						50.0,
						15.0
					]
				}
			},
			{
				"box": {
					"id": "obj-122",
					"maxclass": "newobj",
					"text": "i 0",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"int"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1040.0,
						1700.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-123",
					"maxclass": "newobj",
					"text": "prepend cc 11",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1210.0,
						1700.0,
						101.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-124",
					"maxclass": "comment",
					"text": "CC 12 Num",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						1760.0,
						90.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						616.0,
						44.0,
						72.0,
						18.0
					]
				}
			},
			{
				"box": {
					"id": "obj-125",
					"maxclass": "live.numbox",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						"float"
					],
					"parameter_enable": 1,
					"varname": "cc_12_num",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "CC 12 Num",
							"parameter_shortname": "CC 12 Num",
							"parameter_linknames": 0,
							"parameter_modmode": 0,
							"parameter_initial_enable": 1,
							"parameter_type": 1,
							"parameter_mmin": 0,
							"parameter_mmax": 127,
							"parameter_initial": [
								0
							],
							"parameter_unitstyle": 0
						}
					},
					"patching_rect": [
						870.0,
						1760.0,
						44.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						688.0,
						45.0,
						50.0,
						15.0
					]
				}
			},
			{
				"box": {
					"id": "obj-126",
					"maxclass": "newobj",
					"text": "i 0",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"int"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1040.0,
						1760.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-127",
					"maxclass": "newobj",
					"text": "prepend cc_num 12",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1210.0,
						1760.0,
						129.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-128",
					"maxclass": "comment",
					"text": "CC 12",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						1820.0,
						90.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						616.0,
						64.0,
						72.0,
						18.0
					]
				}
			},
			{
				"box": {
					"id": "obj-129",
					"maxclass": "live.numbox",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						"float"
					],
					"parameter_enable": 1,
					"varname": "cc_12",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "CC 12",
							"parameter_shortname": "CC 12",
							"parameter_linknames": 0,
							"parameter_modmode": 0,
							"parameter_initial_enable": 1,
							"parameter_type": 1,
							"parameter_mmin": 0,
							"parameter_mmax": 127,
							"parameter_initial": [
								0
							],
							"parameter_unitstyle": 0
						}
					},
					"patching_rect": [
						870.0,
						1820.0,
						44.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						688.0,
						65.0,
						50.0,
						15.0
					]
				}
			},
			{
				"box": {
					"id": "obj-130",
					"maxclass": "newobj",
					"text": "i 0",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"int"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1040.0,
						1820.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-131",
					"maxclass": "newobj",
					"text": "prepend cc 12",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1210.0,
						1820.0,
						101.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-132",
					"maxclass": "comment",
					"text": "CC 13 Num",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						1880.0,
						90.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						616.0,
						84.0,
						72.0,
						18.0
					]
				}
			},
			{
				"box": {
					"id": "obj-133",
					"maxclass": "live.numbox",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						"float"
					],
					"parameter_enable": 1,
					"varname": "cc_13_num",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "CC 13 Num",
							"parameter_shortname": "CC 13 Num",
							"parameter_linknames": 0,
							"parameter_modmode": 0,
							"parameter_initial_enable": 1,
							"parameter_type": 1,
							"parameter_mmin": 0,
							"parameter_mmax": 127,
							"parameter_initial": [
								0
							],
							"parameter_unitstyle": 0
						}
					},
					"patching_rect": [
						870.0,
						1880.0,
						44.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						688.0,
						85.0,
						50.0,
						15.0
					]
				}
			},
			{
				"box": {
					"id": "obj-134",
					"maxclass": "newobj",
					"text": "i 0",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"int"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1040.0,
						1880.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-135",
					"maxclass": "newobj",
					"text": "prepend cc_num 13",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1210.0,
						1880.0,
						129.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-136",
					"maxclass": "comment",
					"text": "CC 13",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						1940.0,
						90.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						616.0,
						104.0,
						72.0,
						18.0
					]
				}
			},
			{
				"box": {
					"id": "obj-137",
					"maxclass": "live.numbox",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						"float"
					],
					"parameter_enable": 1,
					"varname": "cc_13",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "CC 13",
							"parameter_shortname": "CC 13",
							"parameter_linknames": 0,
							"parameter_modmode": 0,
							"parameter_initial_enable": 1,
							"parameter_type": 1,
							"parameter_mmin": 0,
							"parameter_mmax": 127,
							"parameter_initial": [
								0
							],
							"parameter_unitstyle": 0
						}
					},
					"patching_rect": [
						870.0,
						1940.0,
						44.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						688.0,
						105.0,
						50.0,
						15.0
					]
				}
			},
			{
				"box": {
					"id": "obj-138",
					"maxclass": "newobj",
					"text": "i 0",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"int"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1040.0,
						1940.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-139",
					"maxclass": "newobj",
					"text": "prepend cc 13",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1210.0,
						1940.0,
						101.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-140",
					"maxclass": "comment",
					"text": "CC 14 Num",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						2000.0,
						90.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						616.0,
						124.0,
						72.0,
						18.0
					]
				}
			},
			{
				"box": {
					"id": "obj-141",
					"maxclass": "live.numbox",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						"float"
					],
					"parameter_enable": 1,
					"varname": "cc_14_num",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "CC 14 Num",
							"parameter_shortname": "CC 14 Num",
							"parameter_linknames": 0,
							"parameter_modmode": 0,
							"parameter_initial_enable": 1,
							"parameter_type": 1,
							"parameter_mmin": 0,
							"parameter_mmax": 127,
							"parameter_initial": [
								0
							],
							"parameter_unitstyle": 0
						}
					},
					"patching_rect": [
						870.0,
						2000.0,
						44.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						688.0,
						125.0,
						50.0,
						15.0
					]
				}
			},
			{
				"box": {
					"id": "obj-142",
					"maxclass": "newobj",
					"text": "i 0",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"int"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1040.0,
						2000.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-143",
					"maxclass": "newobj",
					"text": "prepend cc_num 14",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1210.0,
						2000.0,
						129.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-144",
					"maxclass": "comment",
					"text": "CC 14",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						2060.0,
						90.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						616.0,
						144.0,
						72.0,
						18.0
					]
				}
			},
			{
				"box": {
					"id": "obj-145",
					"maxclass": "live.numbox",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						"float"
					],
					"parameter_enable": 1,
					"varname": "cc_14",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "CC 14",
							"parameter_shortname": "CC 14",
							"parameter_linknames": 0,
							"parameter_modmode": 0,
							"parameter_initial_enable": 1,
							"parameter_type": 1,
							"parameter_mmin": 0,
							"parameter_mmax": 127,
							"parameter_initial": [
								0
							],
							"parameter_unitstyle": 0
						}
					},
					"patching_rect": [
						870.0,
						2060.0,
						44.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						688.0,
						145.0,
						50.0,
						15.0
					]
				}
			},
			{
				"box": {
					"id": "obj-146",
					"maxclass": "newobj",
					"text": "i 0",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"int"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1040.0,
						2060.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-147",
					"maxclass": "newobj",
					"text": "prepend cc 14",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1210.0,
						2060.0,
						101.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-148",
					"maxclass": "comment",
					"text": "CC 15 Num",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						2120.0,
						90.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						768.0,
						24.0,
						72.0,
						18.0
					]
				}
			},
			{
				"box": {
					"id": "obj-149",
					"maxclass": "live.numbox",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						"float"
					],
					"parameter_enable": 1,
					"varname": "cc_15_num",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "CC 15 Num",
							"parameter_shortname": "CC 15 Num",
							"parameter_linknames": 0,
							"parameter_modmode": 0,
							"parameter_initial_enable": 1,
							"parameter_type": 1,
							"parameter_mmin": 0,
							"parameter_mmax": 127,
							"parameter_initial": [
								0
							],
							"parameter_unitstyle": 0
						}
					},
					"patching_rect": [
						870.0,
						2120.0,
						44.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						840.0,
						25.0,
						50.0,
						15.0
					]
				}
			},
			{
				"box": {
					"id": "obj-150",
					"maxclass": "newobj",
					"text": "i 0",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"int"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1040.0,
						2120.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-151",
					"maxclass": "newobj",
					"text": "prepend cc_num 15",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1210.0,
						2120.0,
						129.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-152",
					"maxclass": "comment",
					"text": "CC 15",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						2180.0,
						90.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						768.0,
						44.0,
						72.0,
						18.0
					]
				}
			},
			{
				"box": {
					"id": "obj-153",
					"maxclass": "live.numbox",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						"float"
					],
					"parameter_enable": 1,
					"varname": "cc_15",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "CC 15",
							"parameter_shortname": "CC 15",
							"parameter_linknames": 0,
							"parameter_modmode": 0,
							"parameter_initial_enable": 1,
							"parameter_type": 1,
							"parameter_mmin": 0,
							"parameter_mmax": 127,
							"parameter_initial": [
								0
							],
							"parameter_unitstyle": 0
						}
					},
					"patching_rect": [
						870.0,
						2180.0,
						44.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						840.0,
						45.0,
						50.0,
						15.0
					]
				}
			},
			{
				"box": {
					"id": "obj-154",
					"maxclass": "newobj",
					"text": "i 0",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"int"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1040.0,
						2180.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-155",
					"maxclass": "newobj",
					"text": "prepend cc 15",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1210.0,
						2180.0,
						101.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-156",
					"maxclass": "comment",
					"text": "CC 16 Num",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						2240.0,
						90.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						768.0,
						64.0,
						72.0,
						18.0
					]
				}
			},
			{
				"box": {
					"id": "obj-157",
					"maxclass": "live.numbox",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						"float"
					],
					"parameter_enable": 1,
					"varname": "cc_16_num",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "CC 16 Num",
							"parameter_shortname": "CC 16 Num",
							"parameter_linknames": 0,
							"parameter_modmode": 0,
							"parameter_initial_enable": 1,
							"parameter_type": 1,
							"parameter_mmin": 0,
							"parameter_mmax": 127,
							"parameter_initial": [
								0
							],
							"parameter_unitstyle": 0
						}
					},
					"patching_rect": [
						870.0,
						2240.0,
						44.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						840.0,
						65.0,
						50.0,
						15.0
					]
				}
			},
			{
				"box": {
					"id": "obj-158",
					"maxclass": "newobj",
					"text": "i 0",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"int"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1040.0,
						2240.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-159",
					"maxclass": "newobj",
					"text": "prepend cc_num 16",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1210.0,
						2240.0,
						129.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-160",
					"maxclass": "comment",
					"text": "CC 16",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						2300.0,
						90.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						768.0,
						84.0,
						72.0,
						18.0
					]
				}
			},
			{
				"box": {
					"id": "obj-161",
					"maxclass": "live.numbox",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						"float"
					],
					"parameter_enable": 1,
					"varname": "cc_16",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "CC 16",
							"parameter_shortname": "CC 16",
							"parameter_linknames": 0,
							"parameter_modmode": 0,
							"parameter_initial_enable": 1,
							"parameter_type": 1,
							"parameter_mmin": 0,
							"parameter_mmax": 127,
							"parameter_initial": [
								0
							],
							"parameter_unitstyle": 0
						}
					},
					"patching_rect": [
						870.0,
						2300.0,
						44.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						840.0,
						85.0,
						50.0,
						15.0
					]
				}
			},
			{
				"box": {
					"id": "obj-162",
					"maxclass": "newobj",
					"text": "i 0",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"int"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1040.0,
						2300.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-163",
					"maxclass": "newobj",
					"text": "prepend cc 16",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1210.0,
						2300.0,
						101.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-164",
					"maxclass": "comment",
					"text": "Resend",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						2360.0,
						90.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						768.0,
						104.0,
						72.0,
						18.0
					]
				}
			},
			{
				"box": {
					"id": "obj-165",
					"maxclass": "live.toggle",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"parameter_enable": 1,
					"varname": "resend",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "Resend",
							"parameter_shortname": "Resend",
							"parameter_linknames": 0,
							"parameter_modmode": 0,
							"parameter_initial_enable": 1,
							"parameter_type": 2,
							"parameter_enum": [
								"off",
								"on"
							],
							"parameter_mmax": 1,
							"parameter_initial": [
								0
							]
						}
					},
					"patching_rect": [
						870.0,
						2360.0,
						15.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						840.0,
						105.0,
						15.0,
						15.0
					]
				}
			},
			{
				"box": {
					"id": "obj-166",
					"maxclass": "newobj",
					"text": "i 0",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"int"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1040.0,
						2360.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-167",
					"maxclass": "newobj",
					"text": "prepend resend",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1210.0,
						2360.0,
						108.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-168",
					"maxclass": "comment",
					"text": "Send On Load",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						2420.0,
						90.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						768.0,
						124.0,
						72.0,
						18.0
					]
				}
			},
			{
				"box": {
					"id": "obj-169",
					"maxclass": "live.toggle",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"parameter_enable": 1,
					"varname": "send_on_load",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "Send On Load",
							"parameter_shortname": "Send On Load",
							"parameter_linknames": 0,
							"parameter_modmode": 0,
							"parameter_initial_enable": 1,
							"parameter_type": 2,
							"parameter_enum": [
								"off",
								"on"
							],
							"parameter_mmax": 1,
							"parameter_initial": [
								1
							]
						}
					},
					"patching_rect": [
						870.0,
						2420.0,
						15.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						840.0,
						125.0,
						15.0,
						15.0
					]
				}
			},
			{
				"box": {
					"id": "obj-170",
					"maxclass": "newobj",
					"text": "i 1",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"int"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1040.0,
						2420.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-171",
					"maxclass": "newobj",
					"text": "prepend send_on_load",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1210.0,
						2420.0,
						150.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-172",
					"maxclass": "newobj",
					"text": "live.thisdevice",
					"numinlets": 1,
					"numoutlets": 3,
					"outlettype": [
						"bang",
						"int",
						"int"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						190.0,
						320.0,
						115.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-173",
					"maxclass": "newobj",
					"text": "delay 1000",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"bang"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						190.0,
						350.0,
						80.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-174",
					"maxclass": "newobj",
					"text": "t b b",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"bang",
						"bang"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						190.0,
						380.0,
						45.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-175",
					"maxclass": "message",
					"text": "init",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						190.0,
						410.0,
						40.0,
						20.0
					]
				}
			}
		],
		"lines": [
			{
				"patchline": {
					"source": [
						"obj-1",
						0
					],
					"destination": [
						"obj-2",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-3",
						0
					],
					"destination": [
						"obj-4",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-3",
						1
					],
					"destination": [
						"obj-5",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-5",
						0
					],
					"destination": [
						"obj-6",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-6",
						0
					],
					"destination": [
						"obj-3",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-9",
						0
					],
					"destination": [
						"obj-11",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-10",
						0
					],
					"destination": [
						"obj-11",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-11",
						0
					],
					"destination": [
						"obj-3",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-9",
						0
					],
					"destination": [
						"obj-10",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-13",
						0
					],
					"destination": [
						"obj-15",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-14",
						0
					],
					"destination": [
						"obj-15",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-15",
						0
					],
					"destination": [
						"obj-3",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-13",
						0
					],
					"destination": [
						"obj-14",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-17",
						0
					],
					"destination": [
						"obj-19",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-18",
						0
					],
					"destination": [
						"obj-19",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-19",
						0
					],
					"destination": [
						"obj-3",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-17",
						0
					],
					"destination": [
						"obj-18",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-21",
						0
					],
					"destination": [
						"obj-23",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-22",
						0
					],
					"destination": [
						"obj-23",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-23",
						0
					],
					"destination": [
						"obj-3",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-21",
						0
					],
					"destination": [
						"obj-22",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-25",
						0
					],
					"destination": [
						"obj-27",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-26",
						0
					],
					"destination": [
						"obj-27",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-27",
						0
					],
					"destination": [
						"obj-3",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-25",
						0
					],
					"destination": [
						"obj-26",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-29",
						0
					],
					"destination": [
						"obj-31",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-30",
						0
					],
					"destination": [
						"obj-31",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-31",
						0
					],
					"destination": [
						"obj-3",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-29",
						0
					],
					"destination": [
						"obj-30",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-33",
						0
					],
					"destination": [
						"obj-35",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-34",
						0
					],
					"destination": [
						"obj-35",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-35",
						0
					],
					"destination": [
						"obj-3",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-33",
						0
					],
					"destination": [
						"obj-34",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-37",
						0
					],
					"destination": [
						"obj-39",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-38",
						0
					],
					"destination": [
						"obj-39",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-39",
						0
					],
					"destination": [
						"obj-3",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-37",
						0
					],
					"destination": [
						"obj-38",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-41",
						0
					],
					"destination": [
						"obj-43",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-42",
						0
					],
					"destination": [
						"obj-43",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-43",
						0
					],
					"destination": [
						"obj-3",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-41",
						0
					],
					"destination": [
						"obj-42",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-45",
						0
					],
					"destination": [
						"obj-47",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-46",
						0
					],
					"destination": [
						"obj-47",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-47",
						0
					],
					"destination": [
						"obj-3",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-45",
						0
					],
					"destination": [
						"obj-46",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-49",
						0
					],
					"destination": [
						"obj-51",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-50",
						0
					],
					"destination": [
						"obj-51",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-51",
						0
					],
					"destination": [
						"obj-3",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-49",
						0
					],
					"destination": [
						"obj-50",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-53",
						0
					],
					"destination": [
						"obj-55",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-54",
						0
					],
					"destination": [
						"obj-55",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-55",
						0
					],
					"destination": [
						"obj-3",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-53",
						0
					],
					"destination": [
						"obj-54",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-57",
						0
					],
					"destination": [
						"obj-59",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-58",
						0
					],
					"destination": [
						"obj-59",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-59",
						0
					],
					"destination": [
						"obj-3",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-57",
						0
					],
					"destination": [
						"obj-58",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-61",
						0
					],
					"destination": [
						"obj-63",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-62",
						0
					],
					"destination": [
						"obj-63",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-63",
						0
					],
					"destination": [
						"obj-3",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-61",
						0
					],
					"destination": [
						"obj-62",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-65",
						0
					],
					"destination": [
						"obj-67",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-66",
						0
					],
					"destination": [
						"obj-67",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-67",
						0
					],
					"destination": [
						"obj-3",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-65",
						0
					],
					"destination": [
						"obj-66",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-69",
						0
					],
					"destination": [
						"obj-71",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-70",
						0
					],
					"destination": [
						"obj-71",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-71",
						0
					],
					"destination": [
						"obj-3",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-69",
						0
					],
					"destination": [
						"obj-70",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-73",
						0
					],
					"destination": [
						"obj-75",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-74",
						0
					],
					"destination": [
						"obj-75",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-75",
						0
					],
					"destination": [
						"obj-3",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-73",
						0
					],
					"destination": [
						"obj-74",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-77",
						0
					],
					"destination": [
						"obj-79",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-78",
						0
					],
					"destination": [
						"obj-79",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-79",
						0
					],
					"destination": [
						"obj-3",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-77",
						0
					],
					"destination": [
						"obj-78",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-81",
						0
					],
					"destination": [
						"obj-83",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-82",
						0
					],
					"destination": [
						"obj-83",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-83",
						0
					],
					"destination": [
						"obj-3",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-81",
						0
					],
					"destination": [
						"obj-82",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-85",
						0
					],
					"destination": [
						"obj-87",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-86",
						0
					],
					"destination": [
						"obj-87",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-87",
						0
					],
					"destination": [
						"obj-3",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-85",
						0
					],
					"destination": [
						"obj-86",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-89",
						0
					],
					"destination": [
						"obj-91",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-90",
						0
					],
					"destination": [
						"obj-91",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-91",
						0
					],
					"destination": [
						"obj-3",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-89",
						0
					],
					"destination": [
						"obj-90",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-93",
						0
					],
					"destination": [
						"obj-95",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-94",
						0
					],
					"destination": [
						"obj-95",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-95",
						0
					],
					"destination": [
						"obj-3",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-93",
						0
					],
					"destination": [
						"obj-94",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-97",
						0
					],
					"destination": [
						"obj-99",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-98",
						0
					],
					"destination": [
						"obj-99",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-99",
						0
					],
					"destination": [
						"obj-3",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-97",
						0
					],
					"destination": [
						"obj-98",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-101",
						0
					],
					"destination": [
						"obj-103",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-102",
						0
					],
					"destination": [
						"obj-103",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-103",
						0
					],
					"destination": [
						"obj-3",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-101",
						0
					],
					"destination": [
						"obj-102",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-105",
						0
					],
					"destination": [
						"obj-107",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-106",
						0
					],
					"destination": [
						"obj-107",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-107",
						0
					],
					"destination": [
						"obj-3",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-105",
						0
					],
					"destination": [
						"obj-106",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-109",
						0
					],
					"destination": [
						"obj-111",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-110",
						0
					],
					"destination": [
						"obj-111",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-111",
						0
					],
					"destination": [
						"obj-3",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-109",
						0
					],
					"destination": [
						"obj-110",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-113",
						0
					],
					"destination": [
						"obj-115",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-114",
						0
					],
					"destination": [
						"obj-115",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-115",
						0
					],
					"destination": [
						"obj-3",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-113",
						0
					],
					"destination": [
						"obj-114",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-117",
						0
					],
					"destination": [
						"obj-119",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-118",
						0
					],
					"destination": [
						"obj-119",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-119",
						0
					],
					"destination": [
						"obj-3",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-117",
						0
					],
					"destination": [
						"obj-118",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-121",
						0
					],
					"destination": [
						"obj-123",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-122",
						0
					],
					"destination": [
						"obj-123",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-123",
						0
					],
					"destination": [
						"obj-3",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-121",
						0
					],
					"destination": [
						"obj-122",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-125",
						0
					],
					"destination": [
						"obj-127",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-126",
						0
					],
					"destination": [
						"obj-127",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-127",
						0
					],
					"destination": [
						"obj-3",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-125",
						0
					],
					"destination": [
						"obj-126",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-129",
						0
					],
					"destination": [
						"obj-131",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-130",
						0
					],
					"destination": [
						"obj-131",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-131",
						0
					],
					"destination": [
						"obj-3",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-129",
						0
					],
					"destination": [
						"obj-130",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-133",
						0
					],
					"destination": [
						"obj-135",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-134",
						0
					],
					"destination": [
						"obj-135",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-135",
						0
					],
					"destination": [
						"obj-3",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-133",
						0
					],
					"destination": [
						"obj-134",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-137",
						0
					],
					"destination": [
						"obj-139",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-138",
						0
					],
					"destination": [
						"obj-139",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-139",
						0
					],
					"destination": [
						"obj-3",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-137",
						0
					],
					"destination": [
						"obj-138",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-141",
						0
					],
					"destination": [
						"obj-143",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-142",
						0
					],
					"destination": [
						"obj-143",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-143",
						0
					],
					"destination": [
						"obj-3",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-141",
						0
					],
					"destination": [
						"obj-142",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-145",
						0
					],
					"destination": [
						"obj-147",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-146",
						0
					],
					"destination": [
						"obj-147",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-147",
						0
					],
					"destination": [
						"obj-3",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-145",
						0
					],
					"destination": [
						"obj-146",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-149",
						0
					],
					"destination": [
						"obj-151",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-150",
						0
					],
					"destination": [
						"obj-151",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-151",
						0
					],
					"destination": [
						"obj-3",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-149",
						0
					],
					"destination": [
						"obj-150",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-153",
						0
					],
					"destination": [
						"obj-155",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-154",
						0
					],
					"destination": [
						"obj-155",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-155",
						0
					],
					"destination": [
						"obj-3",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-153",
						0
					],
					"destination": [
						"obj-154",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-157",
						0
					],
					"destination": [
						"obj-159",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-158",
						0
					],
					"destination": [
						"obj-159",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-159",
						0
					],
					"destination": [
						"obj-3",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-157",
						0
					],
					"destination": [
						"obj-158",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-161",
						0
					],
					"destination": [
						"obj-163",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-162",
						0
					],
					"destination": [
						"obj-163",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-163",
						0
					],
					"destination": [
						"obj-3",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-161",
						0
					],
					"destination": [
						"obj-162",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-165",
						0
					],
					"destination": [
						"obj-167",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-166",
						0
					],
					"destination": [
						"obj-167",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-167",
						0
					],
					"destination": [
						"obj-3",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-165",
						0
					],
					"destination": [
						"obj-166",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-169",
						0
					],
					"destination": [
						"obj-171",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-170",
						0
					],
					"destination": [
						"obj-171",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-171",
						0
					],
					"destination": [
						"obj-3",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-169",
						0
					],
					"destination": [
						"obj-170",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-172",
						0
					],
					"destination": [
						"obj-173",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-173",
						0
					],
					"destination": [
						"obj-174",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-174",
						1
					],
					"destination": [
						"obj-10",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-174",
						1
					],
					"destination": [
						"obj-14",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-174",
						1
					],
					"destination": [
						"obj-18",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-174",
						1
					],
					"destination": [
						"obj-22",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-174",
						1
					],
					"destination": [
						"obj-26",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-174",
						1
					],
					"destination": [
						"obj-30",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-174",
						1
					],
					"destination": [
						"obj-34",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-174",
						1
					],
					"destination": [
						"obj-38",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-174",
						1
					],
					"destination": [
						"obj-42",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-174",
						1
					],
					"destination": [
						"obj-46",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-174",
						1
					],
					"destination": [
						"obj-50",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-174",
						1
					],
					"destination": [
						"obj-54",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-174",
						1
					],
					"destination": [
						"obj-58",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-174",
						1
					],
					"destination": [
						"obj-62",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-174",
						1
					],
					"destination": [
						"obj-66",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-174",
						1
					],
					"destination": [
						"obj-70",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-174",
						1
					],
					"destination": [
						"obj-74",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-174",
						1
					],
					"destination": [
						"obj-78",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-174",
						1
					],
					"destination": [
						"obj-82",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-174",
						1
					],
					"destination": [
						"obj-86",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-174",
						1
					],
					"destination": [
						"obj-90",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-174",
						1
					],
					"destination": [
						"obj-94",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-174",
						1
					],
					"destination": [
						"obj-98",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-174",
						1
					],
					"destination": [
						"obj-102",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-174",
						1
					],
					"destination": [
						"obj-106",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-174",
						1
					],
					"destination": [
						"obj-110",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-174",
						1
					],
					"destination": [
						"obj-114",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-174",
						1
					],
					"destination": [
						"obj-118",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-174",
						1
					],
					"destination": [
						"obj-122",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-174",
						1
					],
					"destination": [
						"obj-126",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-174",
						1
					],
					"destination": [
						"obj-130",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-174",
						1
					],
					"destination": [
						"obj-134",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-174",
						1
					],
					"destination": [
						"obj-138",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-174",
						1
					],
					"destination": [
						"obj-142",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-174",
						1
					],
					"destination": [
						"obj-146",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-174",
						1
					],
					"destination": [
						"obj-150",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-174",
						1
					],
					"destination": [
						"obj-154",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-174",
						1
					],
					"destination": [
						"obj-158",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-174",
						1
					],
					"destination": [
						"obj-162",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-174",
						1
					],
					"destination": [
						"obj-166",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-174",
						1
					],
					"destination": [
						"obj-170",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-174",
						0
					],
					"destination": [
						"obj-175",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-175",
						0
					],
					"destination": [
						"obj-3",
						0
					]
				}
			}
		],
		"parameters": {
			"obj-9": [
				"Program",
				"Program",
				0
			],
			"obj-13": [
				"Program On",
				"Program On",
				0
			],
			"obj-17": [
				"Bank MSB",
				"Bank MSB",
				0
			],
			"obj-21": [
				"Bank LSB",
				"Bank LSB",
				0
			],
			"obj-25": [
				"Bank On",
				"Bank On",
				0
			],
			"obj-29": [
				"Pitch Bend",
				"Pitch Bend",
				0
			],
			"obj-33": [
				"Pressure",
				"Pressure",
				0
			],
			"obj-37": [
				"CC 1 Num",
				"CC 1 Num",
				0
			],
			"obj-41": [
				"CC 1",
				"CC 1",
				0
			],
			"obj-45": [
				"CC 2 Num",
				"CC 2 Num",
				0
			],
			"obj-49": [
				"CC 2",
				"CC 2",
				0
			],
			"obj-53": [
				"CC 3 Num",
				"CC 3 Num",
				0
			],
			"obj-57": [
				"CC 3",
				"CC 3",
				0
			],
			"obj-61": [
				"CC 4 Num",
				"CC 4 Num",
				0
			],
			"obj-65": [
				"CC 4",
				"CC 4",
				0
			],
			"obj-69": [
				"CC 5 Num",
				"CC 5 Num",
				0
			],
			"obj-73": [
				"CC 5",
				"CC 5",
				0
			],
			"obj-77": [
				"CC 6 Num",
				"CC 6 Num",
				0
			],
			"obj-81": [
				"CC 6",
				"CC 6",
				0
			],
			"obj-85": [
				"CC 7 Num",
				"CC 7 Num",
				0
			],
			"obj-89": [
				"CC 7",
				"CC 7",
				0
			],
			"obj-93": [
				"CC 8 Num",
				"CC 8 Num",
				0
			],
			"obj-97": [
				"CC 8",
				"CC 8",
				0
			],
			"obj-101": [
				"CC 9 Num",
				"CC 9 Num",
				0
			],
			"obj-105": [
				"CC 9",
				"CC 9",
				0
			],
			"obj-109": [
				"CC 10 Num",
				"CC 10 Num",
				0
			],
			"obj-113": [
				"CC 10",
				"CC 10",
				0
			],
			"obj-117": [
				"CC 11 Num",
				"CC 11 Num",
				0
			],
			"obj-121": [
				"CC 11",
				"CC 11",
				0
			],
			"obj-125": [
				"CC 12 Num",
				"CC 12 Num",
				0
			],
			"obj-129": [
				"CC 12",
				"CC 12",
				0
			],
			"obj-133": [
				"CC 13 Num",
				"CC 13 Num",
				0
			],
			"obj-137": [
				"CC 13",
				"CC 13",
				0
			],
			"obj-141": [
				"CC 14 Num",
				"CC 14 Num",
				0
			],
			"obj-145": [
				"CC 14",
				"CC 14",
				0
			],
			"obj-149": [
				"CC 15 Num",
				"CC 15 Num",
				0
			],
			"obj-153": [
				"CC 15",
				"CC 15",
				0
			],
			"obj-157": [
				"CC 16 Num",
				"CC 16 Num",
				0
			],
			"obj-161": [
				"CC 16",
				"CC 16",
				0
			],
			"obj-165": [
				"Resend",
				"Resend",
				0
			],
			"obj-169": [
				"Send On Load",
				"Send On Load",
				0
			]
		},
		"dependency_cache": [],
		"latency": 0,
		"autosave": 0,
		"project": {
			"version": 1,
			"creationdate": 3590052493,
			"modificationdate": 3590052493,
			"viewrect": [
				0.0,
				0.0,
				300.0,
				500.0
			],
			"autoorganize": 1,
			"hideprojectwindow": 1,
			"showdependencies": 1,
			"autolocalize": 0,
			"contents": {
				"patchers": {}
			},
			"layout": {},
			"searchpath": {},
			"detailsvisible": 0,
			"amxdtype": 1835887981,
			"readonly": 0,
			"devpathtype": 0,
			"devpath": ".",
			"sortmode": 0,
			"viewmode": 0
		}
	}
}
