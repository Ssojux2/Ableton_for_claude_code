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
			770.0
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
						110.0,
						66.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-3",
					"maxclass": "newobj",
					"text": "+~",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"signal"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						190.0,
						20.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-4",
					"maxclass": "newobj",
					"text": "*~ 0.5",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"signal"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						190.0,
						50.0,
						52.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-5",
					"maxclass": "newobj",
					"text": "*~ 1.",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"signal"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						190.0,
						80.0,
						45.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-6",
					"maxclass": "newobj",
					"text": "*~ 1.",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"signal"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						190.0,
						110.0,
						45.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-7",
					"maxclass": "newobj",
					"text": "sig~ 16",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						"signal"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						360.0,
						20.0,
						59.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-8",
					"maxclass": "newobj",
					"text": "jit.matrix av_feat 1 float32 16 18",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"jit_matrix",
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						360.0,
						20.0,
						248.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-9",
					"maxclass": "newobj",
					"text": "jit.matrix av_wave 1 float32 2048 18",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"jit_matrix",
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						360.0,
						50.0,
						262.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-10",
					"maxclass": "newobj",
					"text": "jit.matrix av_spec 1 float32 512 18",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"jit_matrix",
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						360.0,
						80.0,
						255.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-11",
					"maxclass": "newobj",
					"text": "average~ 512 rms",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						"signal"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						530.0,
						50.0,
						122.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-12",
					"maxclass": "newobj",
					"text": "jit.poke~ av_feat 2 0",
					"numinlets": 3,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						530.0,
						80.0,
						157.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-13",
					"maxclass": "newobj",
					"text": "sig~ 0",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						"signal"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						530.0,
						110.0,
						52.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-14",
					"maxclass": "newobj",
					"text": "abs~",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						"signal"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						530.0,
						140.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-15",
					"maxclass": "newobj",
					"text": "slide~ 1 4410",
					"numinlets": 3,
					"numoutlets": 1,
					"outlettype": [
						"signal"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						530.0,
						170.0,
						101.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-16",
					"maxclass": "newobj",
					"text": "jit.poke~ av_feat 2 0",
					"numinlets": 3,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						530.0,
						200.0,
						157.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-17",
					"maxclass": "newobj",
					"text": "sig~ 1",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						"signal"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						530.0,
						230.0,
						52.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-18",
					"maxclass": "newobj",
					"text": "svf~ 200 0.1",
					"numinlets": 3,
					"numoutlets": 4,
					"outlettype": [
						"signal",
						"signal",
						"signal",
						"signal"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						530.0,
						260.0,
						94.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-19",
					"maxclass": "newobj",
					"text": "average~ 512 rms",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						"signal"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						530.0,
						290.0,
						122.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-20",
					"maxclass": "newobj",
					"text": "jit.poke~ av_feat 2 0",
					"numinlets": 3,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						530.0,
						320.0,
						157.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-21",
					"maxclass": "newobj",
					"text": "sig~ 2",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						"signal"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						530.0,
						350.0,
						52.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-22",
					"maxclass": "newobj",
					"text": "svf~ 200 0.1",
					"numinlets": 3,
					"numoutlets": 4,
					"outlettype": [
						"signal",
						"signal",
						"signal",
						"signal"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						530.0,
						380.0,
						94.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-23",
					"maxclass": "newobj",
					"text": "svf~ 2000 0.1",
					"numinlets": 3,
					"numoutlets": 4,
					"outlettype": [
						"signal",
						"signal",
						"signal",
						"signal"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						530.0,
						410.0,
						101.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-24",
					"maxclass": "newobj",
					"text": "average~ 512 rms",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						"signal"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						530.0,
						440.0,
						122.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-25",
					"maxclass": "newobj",
					"text": "jit.poke~ av_feat 2 0",
					"numinlets": 3,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						530.0,
						470.0,
						157.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-26",
					"maxclass": "newobj",
					"text": "sig~ 3",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						"signal"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						530.0,
						500.0,
						52.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-27",
					"maxclass": "newobj",
					"text": "svf~ 2000 0.1",
					"numinlets": 3,
					"numoutlets": 4,
					"outlettype": [
						"signal",
						"signal",
						"signal",
						"signal"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						530.0,
						530.0,
						101.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-28",
					"maxclass": "newobj",
					"text": "average~ 512 rms",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						"signal"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						530.0,
						560.0,
						122.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-29",
					"maxclass": "newobj",
					"text": "jit.poke~ av_feat 2 0",
					"numinlets": 3,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						530.0,
						590.0,
						157.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-30",
					"maxclass": "newobj",
					"text": "sig~ 4",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						"signal"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						530.0,
						620.0,
						52.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-31",
					"maxclass": "newobj",
					"text": "slide~ 2205 2205",
					"numinlets": 3,
					"numoutlets": 1,
					"outlettype": [
						"signal"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						530.0,
						650.0,
						122.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-32",
					"maxclass": "newobj",
					"text": "-~",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"signal"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						530.0,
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
					"text": "maximum~ 0",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"signal"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						530.0,
						710.0,
						80.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-34",
					"maxclass": "newobj",
					"text": "slide~ 1 4410",
					"numinlets": 3,
					"numoutlets": 1,
					"outlettype": [
						"signal"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						20.0,
						101.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-35",
					"maxclass": "newobj",
					"text": "jit.poke~ av_feat 2 0",
					"numinlets": 3,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						50.0,
						157.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-36",
					"maxclass": "newobj",
					"text": "sig~ 5",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						"signal"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						80.0,
						52.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-37",
					"maxclass": "newobj",
					"text": "plugphasor~",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"signal",
						"list"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						110.0,
						87.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-38",
					"maxclass": "newobj",
					"text": "jit.poke~ av_feat 2 0",
					"numinlets": 3,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						140.0,
						157.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-39",
					"maxclass": "newobj",
					"text": "sig~ 6",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						"signal"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						170.0,
						52.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-40",
					"maxclass": "newobj",
					"text": "phasor~ 1",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"signal"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						200.0,
						73.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-41",
					"maxclass": "newobj",
					"text": "jit.poke~ av_feat 2 0",
					"numinlets": 3,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						230.0,
						157.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-42",
					"maxclass": "newobj",
					"text": "sig~ 7",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						"signal"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						260.0,
						52.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-43",
					"maxclass": "newobj",
					"text": "count~ 0 2048 1 1",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"signal"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						290.0,
						129.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-44",
					"maxclass": "newobj",
					"text": "jit.poke~ av_wave 2 0",
					"numinlets": 3,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						320.0,
						157.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-45",
					"maxclass": "newobj",
					"text": "/~ 2048",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"signal"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						350.0,
						59.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-46",
					"maxclass": "newobj",
					"text": "jit.poke~ av_feat 2 0",
					"numinlets": 3,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						380.0,
						157.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-47",
					"maxclass": "newobj",
					"text": "sig~ 8",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						"signal"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						410.0,
						52.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-48",
					"maxclass": "newobj",
					"text": "fft~ 1024 1024 0",
					"numinlets": 2,
					"numoutlets": 3,
					"outlettype": [
						"signal",
						"signal",
						"signal"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						440.0,
						122.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-49",
					"maxclass": "newobj",
					"text": "cartopol~",
					"numinlets": 2,
					"numoutlets": 2,
					"outlettype": [
						"signal",
						"signal"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						470.0,
						73.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-50",
					"maxclass": "newobj",
					"text": "jit.poke~ av_spec 2 0",
					"numinlets": 3,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						500.0,
						157.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-51",
					"maxclass": "v8.codebox",
					"code": "// AV Send slot (docs/design/av-1.md 3.1): which row of av_feat / av_wave / av_spec this device writes.\n// ES5; embedded in a v8.codebox by m4l/gen/build.py and loaded by node tests.\n//\n// Inlet 0: slot <0..16> (parameter; 0 = Auto from the track index), init (after live.thisdevice),\n//          refresh (every 2 s, so Auto follows track moves and renames).\n// Outlet 0: row (float) for the jit.poke~ row inputs: 0..15 = slots 1..16, 16 = not shown\n// Outlet 1: status text (set ...) for the device view\ninlets = 1;\noutlets = 2;\n\nvar SLOTS = 16;\nvar OFF_ROW = 16;  // av_* rows: 0..15 slots, 16 writes nobody reads, 17 master (AV Render; last, see jit.spill)\n\nvar state = { slot: 0, ready: false, row: null, status: null };\n\nvar self = this;  // Max binds outlet() to the script object, which is the top-level this\nvar send = function (index, args) {\n\toutlet.apply(self, [index].concat(args));\n};\n\nvar makeApi = function (path) {\n\treturn new LiveAPI(path);\n};\n\n// 'live_set tracks 3' (Max may quote it) -> 3; return tracks, master or anything else -> null\nfunction trackIndex(path) {\n\tvar m = /^\"?live_set tracks (\\d+)\"?$/.exec(String(path));\n\treturn m ? parseInt(m[1], 10) : null;\n}\ntrackIndex.local = 1;\n\n// -> {row, status}\nfunction resolve() {\n\tif (state.slot > 0) {\n\t\treturn { row: state.slot - 1, status: \"slot \" + state.slot };\n\t}\n\tvar api = makeApi(\"this_device canonical_parent\");\n\tvar index = trackIndex(api.path);\n\tif (index === null) {\n\t\treturn { row: OFF_ROW, status: \"Auto: not a track, set Slot\" };\n\t}\n\tvar name = [].concat(api.get(\"name\")).join(\" \");\n\tif (index >= SLOTS) {\n\t\treturn { row: OFF_ROW, status: \"track \" + (index + 1) + \" > 16, set Slot\" };\n\t}\n\treturn { row: index, status: \"slot \" + (index + 1) + \"  \" + name };\n}\nresolve.local = 1;\n\nfunction update() {\n\tif (!state.ready) {\n\t\treturn;\n\t}\n\tvar r = resolve();\n\tif (r.row !== state.row) {\n\t\tstate.row = r.row;\n\t\tsend(0, [r.row]);\n\t}\n\tif (r.status !== state.status) {\n\t\tstate.status = r.status;\n\t\tsend(1, [\"set\", r.status]);\n\t}\n}\nupdate.local = 1;\n\nfunction slot(n) {\n\tstate.slot = Math.max(0, Math.min(SLOTS, Math.floor(n)));\n\tupdate();\n}\n\nfunction init() {\n\tstate.ready = true;\n\tupdate();\n}\n\nfunction refresh() {\n\tupdate();\n}\n\nif (typeof module !== \"undefined\" && module.exports) {\n\tmodule.exports = {\n\t\tslot: slot, init: init, refresh: refresh, trackIndex: trackIndex, state: state, OFF_ROW: OFF_ROW,\n\t\t_setSend: function (fn) { send = fn; },\n\t\t_setApi: function (fn) { makeApi = fn; }\n\t};\n}\n",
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
						1040.0,
						20.0,
						300.0,
						120.0
					]
				}
			},
			{
				"box": {
					"id": "obj-52",
					"maxclass": "comment",
					"text": "waiting for init",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1040.0,
						170.0,
						200.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						150.0,
						24.0,
						146.0,
						36.0
					]
				}
			},
			{
				"box": {
					"id": "obj-53",
					"maxclass": "comment",
					"text": "AV Send",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 11.0,
					"patching_rect": [
						1040.0,
						230.0,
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
					"id": "obj-54",
					"maxclass": "newobj",
					"text": "dbtoa",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1380.0,
						80.0,
						45.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-55",
					"maxclass": "comment",
					"text": "Slot",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1380.0,
						20.0,
						90.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						8.0,
						24.0,
						64.0,
						18.0
					]
				}
			},
			{
				"box": {
					"id": "obj-56",
					"maxclass": "live.numbox",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						"float"
					],
					"parameter_enable": 1,
					"varname": "slot",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "Slot",
							"parameter_shortname": "Slot",
							"parameter_linknames": 0,
							"parameter_modmode": 0,
							"parameter_initial_enable": 1,
							"parameter_type": 1,
							"parameter_mmin": 0,
							"parameter_mmax": 16,
							"parameter_initial": [
								0
							],
							"parameter_unitstyle": 0
						}
					},
					"patching_rect": [
						1550.0,
						20.0,
						44.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						72.0,
						25.0,
						50.0,
						15.0
					]
				}
			},
			{
				"box": {
					"id": "obj-57",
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
						1720.0,
						20.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-58",
					"maxclass": "newobj",
					"text": "prepend slot",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1890.0,
						20.0,
						94.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-59",
					"maxclass": "comment",
					"text": "Gain",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1380.0,
						80.0,
						90.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						8.0,
						44.0,
						64.0,
						18.0
					]
				}
			},
			{
				"box": {
					"id": "obj-60",
					"maxclass": "live.numbox",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						"float"
					],
					"parameter_enable": 1,
					"varname": "gain",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "Gain",
							"parameter_shortname": "Gain",
							"parameter_linknames": 0,
							"parameter_modmode": 0,
							"parameter_initial_enable": 1,
							"parameter_type": 0,
							"parameter_mmin": -24.0,
							"parameter_mmax": 24.0,
							"parameter_initial": [
								0.0
							],
							"parameter_unitstyle": 4
						}
					},
					"patching_rect": [
						1550.0,
						80.0,
						44.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						72.0,
						45.0,
						50.0,
						15.0
					]
				}
			},
			{
				"box": {
					"id": "obj-61",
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
						1720.0,
						80.0,
						45.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-62",
					"maxclass": "comment",
					"text": "Low Split",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1380.0,
						140.0,
						90.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						8.0,
						64.0,
						64.0,
						18.0
					]
				}
			},
			{
				"box": {
					"id": "obj-63",
					"maxclass": "live.numbox",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						"float"
					],
					"parameter_enable": 1,
					"varname": "low_split",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "Low Split",
							"parameter_shortname": "Low Split",
							"parameter_linknames": 0,
							"parameter_modmode": 0,
							"parameter_initial_enable": 1,
							"parameter_type": 0,
							"parameter_mmin": 60.0,
							"parameter_mmax": 500.0,
							"parameter_initial": [
								200.0
							],
							"parameter_unitstyle": 3
						}
					},
					"patching_rect": [
						1550.0,
						140.0,
						44.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						72.0,
						65.0,
						50.0,
						15.0
					]
				}
			},
			{
				"box": {
					"id": "obj-64",
					"maxclass": "newobj",
					"text": "f 200.0",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"float"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1720.0,
						140.0,
						59.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-65",
					"maxclass": "comment",
					"text": "High Split",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1380.0,
						200.0,
						90.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						8.0,
						84.0,
						64.0,
						18.0
					]
				}
			},
			{
				"box": {
					"id": "obj-66",
					"maxclass": "live.numbox",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						"float"
					],
					"parameter_enable": 1,
					"varname": "high_split",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "High Split",
							"parameter_shortname": "High Split",
							"parameter_linknames": 0,
							"parameter_modmode": 0,
							"parameter_initial_enable": 1,
							"parameter_type": 0,
							"parameter_mmin": 1000.0,
							"parameter_mmax": 8000.0,
							"parameter_initial": [
								2000.0
							],
							"parameter_unitstyle": 3
						}
					},
					"patching_rect": [
						1550.0,
						200.0,
						44.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						72.0,
						85.0,
						50.0,
						15.0
					]
				}
			},
			{
				"box": {
					"id": "obj-67",
					"maxclass": "newobj",
					"text": "f 2000.0",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"float"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1720.0,
						200.0,
						66.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-68",
					"maxclass": "comment",
					"text": "Send",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1380.0,
						260.0,
						90.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						8.0,
						104.0,
						64.0,
						18.0
					]
				}
			},
			{
				"box": {
					"id": "obj-69",
					"maxclass": "live.toggle",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"parameter_enable": 1,
					"varname": "send",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "Send",
							"parameter_shortname": "Send",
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
						1550.0,
						260.0,
						15.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						72.0,
						105.0,
						15.0,
						15.0
					]
				}
			},
			{
				"box": {
					"id": "obj-70",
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
						1720.0,
						260.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-71",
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
						2060.0,
						20.0,
						115.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-72",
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
						2060.0,
						50.0,
						80.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-73",
					"maxclass": "newobj",
					"text": "t b b b",
					"numinlets": 1,
					"numoutlets": 3,
					"outlettype": [
						"bang",
						"bang",
						"bang"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						2060.0,
						80.0,
						59.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-74",
					"maxclass": "message",
					"text": "1",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						2060.0,
						110.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-75",
					"maxclass": "newobj",
					"text": "metro 2000",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"bang"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						2060.0,
						140.0,
						80.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-76",
					"maxclass": "message",
					"text": "refresh",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						2060.0,
						170.0,
						59.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-77",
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
						2230.0,
						110.0,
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
						"obj-1",
						1
					],
					"destination": [
						"obj-3",
						1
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
						"obj-13",
						0
					],
					"destination": [
						"obj-12",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-7",
						0
					],
					"destination": [
						"obj-12",
						2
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
						"obj-14",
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
						"obj-16",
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
						"obj-16",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-7",
						0
					],
					"destination": [
						"obj-16",
						2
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
						"obj-18",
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
						"obj-20",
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
						"obj-20",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-7",
						0
					],
					"destination": [
						"obj-20",
						2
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
						"obj-22",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-22",
						1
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
						"obj-24",
						0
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
						"obj-26",
						0
					],
					"destination": [
						"obj-25",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-7",
						0
					],
					"destination": [
						"obj-25",
						2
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
						"obj-27",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-27",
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
						"obj-30",
						0
					],
					"destination": [
						"obj-29",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-7",
						0
					],
					"destination": [
						"obj-29",
						2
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
						"obj-31",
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
						"obj-32",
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
						"obj-33",
						0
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
						"obj-36",
						0
					],
					"destination": [
						"obj-35",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-7",
						0
					],
					"destination": [
						"obj-35",
						2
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
						"obj-39",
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
						"obj-7",
						0
					],
					"destination": [
						"obj-38",
						2
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-40",
						0
					],
					"destination": [
						"obj-41",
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
						"obj-41",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-7",
						0
					],
					"destination": [
						"obj-41",
						2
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
						"obj-44",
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
						"obj-44",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-7",
						0
					],
					"destination": [
						"obj-44",
						2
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
						"obj-45",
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
						"obj-46",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-7",
						0
					],
					"destination": [
						"obj-46",
						2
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
						"obj-48",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-48",
						0
					],
					"destination": [
						"obj-49",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-48",
						1
					],
					"destination": [
						"obj-49",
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
						"obj-50",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-48",
						2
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
						"obj-7",
						0
					],
					"destination": [
						"obj-50",
						2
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
						"obj-7",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-51",
						1
					],
					"destination": [
						"obj-52",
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
						"obj-5",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-56",
						0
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
						"obj-57",
						0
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
						"obj-58",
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
						"obj-56",
						0
					],
					"destination": [
						"obj-57",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-60",
						0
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
						"obj-61",
						0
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
						"obj-60",
						0
					],
					"destination": [
						"obj-61",
						1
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
						"obj-18",
						1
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
						"obj-22",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-64",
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
						"obj-64",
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
						"obj-63",
						0
					],
					"destination": [
						"obj-64",
						1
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
						"obj-23",
						1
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
						"obj-27",
						1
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
						"obj-23",
						1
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
						"obj-27",
						1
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
						"obj-6",
						1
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
						"obj-6",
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
						"obj-70",
						1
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
						"obj-72",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-72",
						0
					],
					"destination": [
						"obj-73",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-73",
						2
					],
					"destination": [
						"obj-57",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-73",
						2
					],
					"destination": [
						"obj-61",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-73",
						2
					],
					"destination": [
						"obj-64",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-73",
						2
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
						"obj-73",
						2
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
						"obj-73",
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
						"obj-76",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-76",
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
						"obj-73",
						0
					],
					"destination": [
						"obj-77",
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
						"obj-51",
						0
					]
				}
			}
		],
		"parameters": {
			"obj-56": [
				"Slot",
				"Slot",
				0
			],
			"obj-60": [
				"Gain",
				"Gain",
				0
			],
			"obj-63": [
				"Low Split",
				"Low Split",
				0
			],
			"obj-66": [
				"High Split",
				"High Split",
				0
			],
			"obj-69": [
				"Send",
				"Send",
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
