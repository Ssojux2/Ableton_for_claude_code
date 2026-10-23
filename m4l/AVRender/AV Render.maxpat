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
			740.0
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
		"devicewidth": 300.0,
		"description": "",
		"digest": "",
		"tags": "",
		"boxes": [
			{
				"box": {
					"id": "obj-1",
					"maxclass": "newobj",
					"text": "plugin~",
					"numinlets": 2,
					"numoutlets": 2,
					"outlettype": [
						"signal",
						"signal"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						20.0,
						20.0,
						59.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-2",
					"maxclass": "newobj",
					"text": "plugout~",
					"numinlets": 2,
					"numoutlets": 2,
					"outlettype": [
						"signal",
						"signal"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						20.0,
						300.0,
						66.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-3",
					"maxclass": "newobj",
					"text": "peakamp~ 33",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"float"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						140.0,
						60.0,
						87.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-4",
					"maxclass": "newobj",
					"text": "prepend level",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						140.0,
						90.0,
						101.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-5",
					"maxclass": "newobj",
					"text": "jit.world ---av @enable 1 @erase_color 0 0 0 1 @fsmenubar 0 @size 960 540",
					"numinlets": 1,
					"numoutlets": 3,
					"outlettype": [
						"jit_matrix",
						"bang",
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						420.0,
						300.0,
						521.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-6",
					"maxclass": "newobj",
					"text": "jit.gl.gridshape ---av @shape torus @dim 96 96 @poly_mode 1 1 @color 0.2 0.8 1 1",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"jit_matrix",
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						420.0,
						420.0,
						570.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-7",
					"maxclass": "newobj",
					"text": "jit.gl.text ---av @screenmode 1 @position -1.3 0.7 0 @fontsize 18 @color 0.6 1 0.6 1",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"jit_matrix",
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						420.0,
						390.0,
						598.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-8",
					"maxclass": "v8.codebox",
					"code": "// AV Render frame timing and the AV-1 test scene (docs/design/av-1.md 7, AV-1 fps gate).\n// ES5; embedded in a v8.codebox by m4l/gen/build.py and loaded by node tests.\n//\n// Inlet 0: bang (jit.world draw bang, once per frame), level <peak 0..1> (from peakamp~).\n// Outlet 0: jit.gl.text (text ...)            \u2014 fps overlay in the render window\n// Outlet 1: device view comment (set ...)     \u2014 same numbers in Live\n// Outlet 2: jit.gl.gridshape (rotatexyz, scale) \u2014 the test scene, updated every frame\ninlets = 1;\noutlets = 3;\n\nvar WINDOW_MS = 1000;\nvar REPORT_MS = 500;\n\nvar times = [];\nvar lastReport = 0;\nvar peak = 0;\nvar startedAt = null;\n\nvar self = this;  // Max binds outlet() to the script object, which is the top-level this\nvar send = function (index, args) {\n\toutlet.apply(self, [index].concat(args));\n};\n\nvar now = function () {\n\treturn new Date().getTime();\n};\n\n// -> {fps, worst} over the frame times in the window, or null with fewer than two frames.\nfunction stats(list) {\n\tif (list.length < 2) {\n\t\treturn null;\n\t}\n\tvar worst = 0;\n\tfor (var i = 1; i < list.length; i++) {\n\t\tworst = Math.max(worst, list[i] - list[i - 1]);\n\t}\n\tvar span = list[list.length - 1] - list[0];\n\treturn { fps: span > 0 ? (list.length - 1) * 1000 / span : 0, worst: worst };\n}\nstats.local = 1;\n\nfunction bang() {\n\tvar t = now();\n\tif (startedAt === null) {\n\t\tstartedAt = t;\n\t}\n\ttimes.push(t);\n\twhile (times.length && times[0] < t - WINDOW_MS) {\n\t\ttimes.shift();\n\t}\n\tvar seconds = (t - startedAt) / 1000;\n\tvar s = 0.6 + 0.6 * peak;\n\tsend(2, [\"rotatexyz\", 20, (seconds * 45) % 360, 0]);\n\tsend(2, [\"scale\", s, s, s]);\n\tpeak *= 0.9;\n\tif (t - lastReport >= REPORT_MS) {\n\t\tlastReport = t;\n\t\tvar st = stats(times);\n\t\tif (st) {\n\t\t\tvar text = \"fps \" + st.fps.toFixed(1) + \"  worst \" + st.worst + \" ms\";\n\t\t\tsend(0, [\"text\", text]);\n\t\t\tsend(1, [\"set\", text]);\n\t\t}\n\t}\n}\n\nfunction level(value) {\n\tpeak = Math.max(peak, Math.min(1, Math.abs(value)));\n}\n\nif (typeof module !== \"undefined\" && module.exports) {\n\tmodule.exports = {\n\t\tbang: bang, level: level, stats: stats,\n\t\t_setSend: function (fn) { send = fn; },\n\t\t_setNow: function (fn) { now = fn; }\n\t};\n}\n",
					"filename": "none",
					"numinlets": 1,
					"numoutlets": 3,
					"outlettype": [
						"",
						"",
						""
					],
					"fontname": "Menlo",
					"fontsize": 10.0,
					"saved_object_attributes": {
						"parameter_enable": 0
					},
					"patching_rect": [
						140.0,
						130.0,
						260.0,
						120.0
					]
				}
			},
			{
				"box": {
					"id": "obj-9",
					"maxclass": "v8.codebox",
					"code": "// AV Render window placement (docs/design/av-1.md 3.3). Embedded in a v8.codebox by m4l/gen/build.py.\n// ES5 on purpose: the same file runs in Max (v8 or js) and in node tests.\n//\n// Inlet 0: init (after live.thisdevice + delay), display <index>, fullscreen <0|1>,\n//          count <n> and coords <index> <a> <b> <c> <d> (both from jit.displays).\n// Outlet 0: jit.world messages (fullscreen 0, rect l t r b)\n// Outlet 1: jit.displays messages (count, coords <index>)\n// Outlet 2: status text (set ...) for the device view\n// Outlet 3: 1 to enter fullscreen, delayed by a pipe in the patch so the move lands first\ninlets = 1;\noutlets = 4;\n\nvar WIN_W = 960;\nvar WIN_H = 540;\nvar MARGIN = 40;\n\nvar state = { ready: false, display: 1, fullscreen: 0, count: 0, rect: null };\n\nvar self = this;  // Max binds outlet() to the script object, which is the top-level this\nvar send = function (index, args) {\n\toutlet.apply(self, [index].concat(args));\n};\n\n// jit.displays documents its reply as \"coords index left top bottom right\"; accept either order of\n// the last two values by keeping the landscape reading (projectors and monitors are landscape).\nfunction displayRect(a, b, c, d) {\n\tvar options = [[a, b, c, d], [a, b, d, c]];\n\tvar valid = [];\n\tfor (var i = 0; i < options.length; i++) {\n\t\tvar r = options[i];\n\t\tif (r[2] > r[0] && r[3] > r[1]) {\n\t\t\tvalid.push(r);\n\t\t}\n\t}\n\tif (!valid.length) {\n\t\treturn null;\n\t}\n\tfor (var j = 0; j < valid.length; j++) {\n\t\tif (valid[j][2] - valid[j][0] >= valid[j][3] - valid[j][1]) {\n\t\t\treturn valid[j];\n\t\t}\n\t}\n\treturn valid[0];\n}\ndisplayRect.local = 1;\n\nfunction windowRect(screen) {\n\tvar w = Math.min(WIN_W, screen[2] - screen[0] - 2 * MARGIN);\n\tvar h = Math.min(WIN_H, screen[3] - screen[1] - 2 * MARGIN);\n\tvar l = screen[0] + MARGIN;\n\tvar t = screen[1] + MARGIN;\n\treturn [l, t, l + w, t + h];\n}\nwindowRect.local = 1;\n\nfunction target() {\n\treturn state.display < state.count ? state.display : 0;\n}\ntarget.local = 1;\n\nfunction status() {\n\tvar name = state.display === 0 ? \"Main\" : String(state.display + 1);\n\tvar text = \"display \" + name;\n\tif (state.count && state.display >= state.count) {\n\t\ttext = \"display \" + name + \" missing, using Main\";\n\t}\n\tif (state.rect) {\n\t\ttext += \"  \" + (state.rect[2] - state.rect[0]) + \"x\" + (state.rect[3] - state.rect[1]);\n\t}\n\ttext += state.fullscreen ? \"  fullscreen\" : \"  window\";\n\tsend(2, [\"set\", text]);\n}\nstatus.local = 1;\n\nfunction init() {\n\tstate.ready = true;\n\tsend(1, [\"count\"]);\n}\n\nfunction display(index) {\n\tstate.display = Math.max(0, Math.floor(index));\n\tif (state.ready) {\n\t\tsend(1, [\"count\"]);\n\t}\n}\n\nfunction fullscreen(on) {\n\tstate.fullscreen = on ? 1 : 0;\n\tif (!state.ready) {\n\t\treturn;\n\t}\n\tif (state.fullscreen) {\n\t\tsend(1, [\"count\"]);  // re-place first: the window goes fullscreen on the display it is on\n\t} else {\n\t\tsend(0, [\"fullscreen\", 0]);\n\t\tstatus();\n\t}\n}\n\nfunction count(n) {\n\tstate.count = Math.max(0, Math.floor(n));\n\tif (state.ready) {\n\t\tsend(1, [\"coords\", target()]);\n\t}\n}\n\nfunction coords(index, a, b, c, d) {\n\tvar screen = displayRect(a, b, c, d);\n\tif (!screen) {\n\t\tsend(2, [\"set\", \"display \" + index + \": bad coords \" + [a, b, c, d].join(\" \")]);\n\t\treturn;\n\t}\n\tstate.rect = screen;\n\tsend(0, [\"fullscreen\", 0]);\n\tsend(0, [\"rect\"].concat(windowRect(screen)));\n\tif (state.fullscreen) {\n\t\tsend(3, [1]);\n\t}\n\tstatus();\n}\n\nif (typeof module !== \"undefined\" && module.exports) {\n\tmodule.exports = {\n\t\tinit: init, display: display, fullscreen: fullscreen, count: count, coords: coords,\n\t\tdisplayRect: displayRect, windowRect: windowRect, state: state,\n\t\t_setSend: function (fn) { send = fn; }\n\t};\n}\n",
					"filename": "none",
					"numinlets": 1,
					"numoutlets": 4,
					"outlettype": [
						"",
						"",
						"",
						""
					],
					"fontname": "Menlo",
					"fontsize": 10.0,
					"saved_object_attributes": {
						"parameter_enable": 0
					},
					"patching_rect": [
						420.0,
						20.0,
						300.0,
						120.0
					]
				}
			},
			{
				"box": {
					"id": "obj-10",
					"maxclass": "newobj",
					"text": "jit.displays",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						740.0,
						60.0,
						94.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-11",
					"maxclass": "newobj",
					"text": "pipe 250",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						560.0,
						200.0,
						66.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-12",
					"maxclass": "newobj",
					"text": "prepend fullscreen",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						560.0,
						230.0,
						136.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-13",
					"maxclass": "comment",
					"text": "AV Render  \u00b7  AV-1 fps test",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 11.0,
					"patching_rect": [
						20.0,
						520.0,
						200.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						8.0,
						4.0,
						240.0,
						18.0
					]
				}
			},
			{
				"box": {
					"id": "obj-14",
					"maxclass": "comment",
					"text": "Display",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						20.0,
						560.0,
						80.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						8.0,
						26.0,
						70.0,
						18.0
					]
				}
			},
			{
				"box": {
					"id": "obj-15",
					"maxclass": "live.menu",
					"numinlets": 1,
					"numoutlets": 3,
					"outlettype": [
						"",
						"",
						"float"
					],
					"parameter_enable": 1,
					"varname": "display",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "Display",
							"parameter_shortname": "Display",
							"parameter_linknames": 0,
							"parameter_modmode": 0,
							"parameter_initial_enable": 1,
							"parameter_type": 2,
							"parameter_enum": [
								"Main",
								"2",
								"3",
								"4"
							],
							"parameter_mmax": 3,
							"parameter_initial": [
								1
							]
						}
					},
					"patching_rect": [
						110.0,
						560.0,
						100.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						80.0,
						27.0,
						70.0,
						15.0
					]
				}
			},
			{
				"box": {
					"id": "obj-16",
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
						180.0,
						560.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-17",
					"maxclass": "newobj",
					"text": "prepend display",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						240.0,
						560.0,
						115.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-18",
					"maxclass": "comment",
					"text": "Fullscreen",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						20.0,
						590.0,
						80.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						8.0,
						46.0,
						70.0,
						18.0
					]
				}
			},
			{
				"box": {
					"id": "obj-19",
					"maxclass": "live.toggle",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"parameter_enable": 1,
					"varname": "fullscreen",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "Fullscreen",
							"parameter_shortname": "Fullscreen",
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
						110.0,
						590.0,
						15.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						80.0,
						47.0,
						44.0,
						15.0
					]
				}
			},
			{
				"box": {
					"id": "obj-20",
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
						180.0,
						590.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-21",
					"maxclass": "newobj",
					"text": "prepend fullscreen",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						240.0,
						590.0,
						136.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-22",
					"maxclass": "comment",
					"text": "Display Link",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						20.0,
						620.0,
						80.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						8.0,
						66.0,
						70.0,
						18.0
					]
				}
			},
			{
				"box": {
					"id": "obj-23",
					"maxclass": "live.toggle",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"parameter_enable": 1,
					"varname": "display_link",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "Display Link",
							"parameter_shortname": "Display Link",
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
						110.0,
						620.0,
						15.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						80.0,
						67.0,
						44.0,
						15.0
					]
				}
			},
			{
				"box": {
					"id": "obj-24",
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
						180.0,
						620.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-25",
					"maxclass": "newobj",
					"text": "prepend displaylink",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						240.0,
						620.0,
						143.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-26",
					"maxclass": "comment",
					"text": "Sync",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						20.0,
						650.0,
						80.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						8.0,
						86.0,
						70.0,
						18.0
					]
				}
			},
			{
				"box": {
					"id": "obj-27",
					"maxclass": "live.toggle",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"parameter_enable": 1,
					"varname": "sync",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "Sync",
							"parameter_shortname": "Sync",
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
						110.0,
						650.0,
						15.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						80.0,
						87.0,
						44.0,
						15.0
					]
				}
			},
			{
				"box": {
					"id": "obj-28",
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
						180.0,
						650.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-29",
					"maxclass": "newobj",
					"text": "prepend sync",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						240.0,
						650.0,
						94.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-30",
					"maxclass": "comment",
					"text": "Target FPS",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						20.0,
						680.0,
						80.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						8.0,
						106.0,
						70.0,
						18.0
					]
				}
			},
			{
				"box": {
					"id": "obj-31",
					"maxclass": "live.numbox",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						"float"
					],
					"parameter_enable": 1,
					"varname": "target_fps",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "Target FPS",
							"parameter_shortname": "Target FPS",
							"parameter_linknames": 0,
							"parameter_modmode": 0,
							"parameter_initial_enable": 1,
							"parameter_type": 1,
							"parameter_mmin": 15,
							"parameter_mmax": 120,
							"parameter_initial": [
								60
							],
							"parameter_unitstyle": 0
						}
					},
					"patching_rect": [
						110.0,
						680.0,
						44.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						80.0,
						107.0,
						44.0,
						15.0
					]
				}
			},
			{
				"box": {
					"id": "obj-32",
					"maxclass": "newobj",
					"text": "i 60",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"int"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						180.0,
						680.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-33",
					"maxclass": "newobj",
					"text": "prepend fps",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						240.0,
						680.0,
						87.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-34",
					"maxclass": "comment",
					"text": "waiting for init",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						560.0,
						120.0,
						200.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						160.0,
						26.0,
						136.0,
						36.0
					]
				}
			},
			{
				"box": {
					"id": "obj-35",
					"maxclass": "comment",
					"text": "fps -",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						140.0,
						260.0,
						200.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						160.0,
						66.0,
						136.0,
						18.0
					]
				}
			},
			{
				"box": {
					"id": "obj-36",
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
						740.0,
						120.0,
						115.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-37",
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
						740.0,
						150.0,
						80.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-38",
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
						740.0,
						180.0,
						45.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-39",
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
						740.0,
						210.0,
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
						"obj-1",
						1
					],
					"destination": [
						"obj-2",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-1",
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
						"obj-4",
						0
					],
					"destination": [
						"obj-8",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-5",
						1
					],
					"destination": [
						"obj-8",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-8",
						0
					],
					"destination": [
						"obj-7",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-8",
						2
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
						"obj-9",
						0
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
						"obj-9",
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
						"obj-10",
						0
					],
					"destination": [
						"obj-9",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-9",
						3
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
						"obj-12",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-12",
						0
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
						"obj-15",
						0
					],
					"destination": [
						"obj-17",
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
						"obj-9",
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
						"obj-16",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-16",
						0
					],
					"destination": [
						"obj-17",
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
						"obj-21",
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
						"obj-9",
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
						"obj-20",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-20",
						0
					],
					"destination": [
						"obj-21",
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
						"obj-25",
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
						"obj-5",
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
						"obj-24",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-24",
						0
					],
					"destination": [
						"obj-25",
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
						"obj-29",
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
						"obj-5",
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
						"obj-28",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-28",
						0
					],
					"destination": [
						"obj-29",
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
						"obj-33",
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
						"obj-5",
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
						"obj-32",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-32",
						0
					],
					"destination": [
						"obj-33",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-9",
						2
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
						"obj-8",
						1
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
						"obj-36",
						0
					],
					"destination": [
						"obj-37",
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
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-38",
						1
					],
					"destination": [
						"obj-16",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-38",
						1
					],
					"destination": [
						"obj-20",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-38",
						1
					],
					"destination": [
						"obj-24",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-38",
						1
					],
					"destination": [
						"obj-28",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-38",
						1
					],
					"destination": [
						"obj-32",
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
						"obj-9",
						0
					]
				}
			}
		],
		"parameters": {
			"obj-15": [
				"Display",
				"Display",
				0
			],
			"obj-19": [
				"Fullscreen",
				"Fullscreen",
				0
			],
			"obj-23": [
				"Display Link",
				"Display Link",
				0
			],
			"obj-27": [
				"Sync",
				"Sync",
				0
			],
			"obj-31": [
				"Target FPS",
				"Target FPS",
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
			"amxdtype": 1633771873,
			"readonly": 0,
			"devpathtype": 0,
			"devpath": ".",
			"sortmode": 0,
			"viewmode": 0
		}
	}
}
