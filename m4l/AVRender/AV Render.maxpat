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
			1100.0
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
		"devicewidth": 616.0,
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
						260.0,
						66.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-3",
					"maxclass": "newobj",
					"text": "delay~ 12000 0",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"signal"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						20.0,
						110.0,
						108.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-4",
					"maxclass": "newobj",
					"text": "delay~ 12000 0",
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
						108.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-5",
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
						20.0,
						200.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-6",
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
						200.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-7",
					"maxclass": "newobj",
					"text": "mstosamps~",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"signal",
						"float"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						190.0,
						80.0,
						80.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-8",
					"maxclass": "newobj",
					"text": "metro 1000",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"bang"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						360.0,
						80.0,
						80.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-9",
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
						360.0,
						110.0,
						45.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-10",
					"maxclass": "message",
					"text": "0.25, 0 30",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						360.0,
						140.0,
						80.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-11",
					"maxclass": "newobj",
					"text": "line~",
					"numinlets": 2,
					"numoutlets": 2,
					"outlettype": [
						"signal",
						"bang"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						360.0,
						170.0,
						45.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-12",
					"maxclass": "newobj",
					"text": "*~",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"signal"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						360.0,
						200.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-13",
					"maxclass": "newobj",
					"text": "cycle~ 1000",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"signal"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						530.0,
						170.0,
						87.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-14",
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
						530.0,
						20.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-15",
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
						530.0,
						50.0,
						52.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-16",
					"maxclass": "newobj",
					"text": "sig~ 17",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						"signal"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						530.0,
						80.0,
						59.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-17",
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
						700.0,
						20.0,
						248.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-18",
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
						700.0,
						50.0,
						262.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-19",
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
						700.0,
						80.0,
						255.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-20",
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
						870.0,
						50.0,
						122.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-21",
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
						870.0,
						80.0,
						157.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-22",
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
						870.0,
						110.0,
						52.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-23",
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
						870.0,
						140.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-24",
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
						870.0,
						170.0,
						101.0,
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
						870.0,
						200.0,
						157.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-26",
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
						870.0,
						230.0,
						52.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-27",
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
						870.0,
						260.0,
						94.0,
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
						870.0,
						290.0,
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
						870.0,
						320.0,
						157.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-30",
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
						870.0,
						350.0,
						52.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-31",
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
						870.0,
						380.0,
						94.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-32",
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
						870.0,
						410.0,
						101.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-33",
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
						870.0,
						440.0,
						122.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-34",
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
						870.0,
						470.0,
						157.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-35",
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
						870.0,
						500.0,
						52.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-36",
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
						870.0,
						530.0,
						101.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-37",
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
						870.0,
						560.0,
						122.0,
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
						870.0,
						590.0,
						157.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-39",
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
						870.0,
						620.0,
						52.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-40",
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
						870.0,
						650.0,
						122.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-41",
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
						870.0,
						680.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-42",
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
						870.0,
						710.0,
						80.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-43",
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
						1040.0,
						20.0,
						101.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-44",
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
						1040.0,
						50.0,
						157.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-45",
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
						1040.0,
						80.0,
						52.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-46",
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
						1040.0,
						110.0,
						87.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-47",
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
						1040.0,
						140.0,
						157.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-48",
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
						1040.0,
						170.0,
						52.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-49",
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
						1040.0,
						200.0,
						73.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-50",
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
						1040.0,
						230.0,
						157.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-51",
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
						1040.0,
						260.0,
						52.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-52",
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
						1040.0,
						290.0,
						129.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-53",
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
						1040.0,
						320.0,
						157.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-54",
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
						1040.0,
						350.0,
						59.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-55",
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
						1040.0,
						380.0,
						157.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-56",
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
						1040.0,
						410.0,
						52.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-57",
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
						1040.0,
						440.0,
						122.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-58",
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
						1040.0,
						470.0,
						73.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-59",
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
						1040.0,
						500.0,
						157.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-60",
					"maxclass": "newobj",
					"text": "jit.catch~ 2 @mode 2 @framesize 1024",
					"numinlets": 2,
					"numoutlets": 2,
					"outlettype": [
						"jit_matrix",
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						140.0,
						262.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-61",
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
						1380.0,
						20.0,
						360.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-62",
					"maxclass": "v8.codebox",
					"code": "// AV Render frame timing (docs/design/av-1.md 7, AV-1 fps gate).\n// ES5; embedded in a v8.codebox by m4l/gen/build.py and loaded by node tests.\n//\n// Inlet 0: bang (jit.world draw bang, once per frame).\n// Outlet 0: jit.gl.text (text ...)        \u2014 fps overlay in the render window\n// Outlet 1: device view comment (set ...) \u2014 same numbers in Live\ninlets = 1;\noutlets = 2;\n\nvar WINDOW_MS = 1000;\nvar REPORT_MS = 500;\n\nvar times = [];\nvar lastReport = 0;\n\nvar self = this;  // Max binds outlet() to the script object, which is the top-level this\nvar send = function (index, args) {\n\toutlet.apply(self, [index].concat(args));\n};\n\nvar now = function () {\n\treturn new Date().getTime();\n};\n\n// -> {fps, worst} over the frame times in the window, or null with fewer than two frames.\nfunction stats(list) {\n\tif (list.length < 2) {\n\t\treturn null;\n\t}\n\tvar worst = 0;\n\tfor (var i = 1; i < list.length; i++) {\n\t\tworst = Math.max(worst, list[i] - list[i - 1]);\n\t}\n\tvar span = list[list.length - 1] - list[0];\n\treturn { fps: span > 0 ? (list.length - 1) * 1000 / span : 0, worst: worst };\n}\nstats.local = 1;\n\nfunction bang() {\n\tvar t = now();\n\ttimes.push(t);\n\twhile (times.length && times[0] < t - WINDOW_MS) {\n\t\ttimes.shift();\n\t}\n\tif (t - lastReport >= REPORT_MS) {\n\t\tlastReport = t;\n\t\tvar st = stats(times);\n\t\tif (st) {\n\t\t\tvar text = \"fps \" + st.fps.toFixed(1) + \"  worst \" + st.worst + \" ms\";\n\t\t\tsend(0, [\"text\", text]);\n\t\t\tsend(1, [\"set\", text]);\n\t\t}\n\t}\n}\n\nif (typeof module !== \"undefined\" && module.exports) {\n\tmodule.exports = {\n\t\tbang: bang, stats: stats,\n\t\t_setSend: function (fn) { send = fn; },\n\t\t_setNow: function (fn) { now = fn; }\n\t};\n}\n",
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
						1380.0,
						80.0,
						260.0,
						90.0
					]
				}
			},
			{
				"box": {
					"id": "obj-63",
					"maxclass": "newobj",
					"text": "jit.gl.text ---av @screenmode 1 @position -1.3 0.7 0 @fontsize 18 @color 0.6 1 0.6 1 @layer 3 @depth_enable 0",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"jit_matrix",
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1380.0,
						200.0,
						360.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-64",
					"maxclass": "v8.codebox",
					"code": "// AV Render scene (docs/design/av-1.md 1.1, 4.3, 6.1, 7: scopes, Tracks boxes, post look, Test Pulse flash).\n// ES5; embedded in a v8.codebox by m4l/gen/build.py and loaded by node tests.\n//\n// Inlet 0, parameters: main <i>, background <i>, boxes <i>, range <i>, zoom <n>, hue <deg>, intensity <%>,\n//                      decay <%>, glow <%>, spin <-1..1>, drift <%>.\n//          per frame:  wl <L samples...>, wr <R samples...> (jit.catch~), spec <512 magnitudes> (av_spec\n//                      master row), feat <16 x 18 values> (av_feat), then bang. flash: white frame (Test Pulse).\n// Outlet 0: one message per destination, routed in the patch by its first word:\n//   geox/geoy <list> + geo          -> jit.fill planes of the scope geometry (line segments), then the mesh\n//   barx/bary <list> + bars         -> same for the Tracks bars (triangles)\n//   srow <list> + sgram             -> newest spectrogram row, then run the jit.gl.pix scroll\n//   post <param> <value>            -> the post-processing jit.gl.pix (trails, glow, hue drift, kick push)\n//   mesh|barmesh|torus|plane|pix|flash <message...> -> that GL object\ninlets = 1;\noutlets = 1;\n\nvar MAIN = [\"Off\", \"Waveform\", \"Spectrum\", \"Lissajous\", \"Radial\", \"Torus\"];\nvar LINE_MODES = { Waveform: 1, Spectrum: 1, Lissajous: 1, Radial: 1 };\nvar POINTS = 1024;      // samples per strand\nvar GEO_VERTS = 4096;   // jit.matrix ---geo 3 float32 4096, drawn as segment pairs (@draw_mode lines)\nvar PARKED = 9;         // unused vertices sit off screen\nvar BINS = 512;         // av_spec row length (fft~ 1024)\nvar SLOTS = 16;         // av_feat rows 0..15 are track slots, 16 unused writes, 17 master\nvar MASTER = 17;\nvar FEATURES = 16;      // av_feat columns: 0 rms, 1 peak, 2 low, 3 mid, 4 high, 5 onset, 6 beat, 7 heartbeat, 8 wave head\nvar BAR_VERTS = 6;      // two triangles per bar\nvar X_HALF = 1.5;       // @transform_reset 2: y spans -1..1, x spans the aspect ratio\nvar Y_HALF = 0.85;\nvar ACTIVE_MS = 2000;   // a slot is live while its heartbeat moved within this time\n\nvar state = {\n\tmain: 4, background: 0, boxes: 0, range: 1, zoom: 1, hue: 200, intensity: 70,\n\tdecay: 70, glow: 50, spin: 0.1, drift: 30,\n\tL: [], R: [], spec: [], feat: [], flash: 0, peak: 0, angle: 0, lastFrame: null, dirty: true\n};\nvar heart = { last: [], changedAt: [] };\n\nvar self = this;  // Max binds outlet() to the script object, which is the top-level this\nvar send = function (args) {\n\toutlet.apply(self, [0].concat(args));\n};\n\nvar now = function () {\n\treturn new Date().getTime();\n};\n\nfunction listOf(args) {\n\treturn Array.prototype.slice.call(args);\n}\nlistOf.local = 1;\n\nfunction clamp(v, lo, hi) {\n\treturn v < lo ? lo : (v > hi ? hi : v);\n}\nclamp.local = 1;\n\n// h in degrees, s/v 0..1 -> [r, g, b]\nfunction hsv(h, s, v) {\n\tvar hh = ((h % 360) + 360) % 360 / 60;\n\tvar c = v * s;\n\tvar x = c * (1 - Math.abs(hh % 2 - 1));\n\tvar rgb = hh < 1 ? [c, x, 0] : hh < 2 ? [x, c, 0] : hh < 3 ? [0, c, x] : hh < 4 ? [0, x, c] : hh < 5 ? [x, 0, c] : [c, 0, x];\n\tvar m = v - c;\n\treturn [rgb[0] + m, rgb[1] + m, rgb[2] + m];\n}\nhsv.local = 1;\n\n// fft~ 1024 magnitude -> 0..1 over -90..0 dBFS (a full-scale sine peaks at N/2 = 512)\nfunction specLevel(mag) {\n\tvar db = 20 * Math.log(Math.abs(mag) / 512 + 1e-9) / Math.LN10;\n\treturn clamp((db + 90) / 90, 0, 1);\n}\nspecLevel.local = 1;\n\n// value of the spectrum at position p (0..1) of the x axis, linear or log frequency, interpolated\nfunction specAt(spec, p, logScale) {\n\tvar n = Math.min(spec.length, BINS);\n\tif (n < 2) {\n\t\treturn 0;\n\t}\n\tvar bin = logScale ? Math.pow(n, p) - 1 : p * (n - 1);\n\tbin = clamp(bin, 0, n - 1);\n\tvar i = Math.floor(bin);\n\tvar f = bin - i;\n\tvar a = spec[i];\n\tvar b = spec[Math.min(i + 1, n - 1)];\n\treturn a + (b - a) * f;\n}\nspecAt.local = 1;\n\nfunction sample(list, i) {\n\tvar v = list[i];\n\treturn typeof v === \"number\" && isFinite(v) ? v : 0;\n}\nsample.local = 1;\n\n// master features from av_feat's last row: {rms, peak, onset}\nfunction master(feat) {\n\tvar base = MASTER * FEATURES;\n\treturn { rms: sample(feat, base), peak: sample(feat, base + 1), onset: sample(feat, base + 5) };\n}\nmaster.local = 1;\n\n// -> [{x: [...], y: [...], closed: bool}] polylines for the current Main mode\nfunction strands(mode, L, R, spec, zoom, logScale, angle, level) {\n\tvar g = Y_HALF * zoom;\n\tvar out = [];\n\tvar a = { x: [], y: [], closed: false };\n\tvar b = { x: [], y: [], closed: false };\n\tfor (var i = 0; i < POINTS; i++) {\n\t\tvar p = i / (POINTS - 1);\n\t\tvar l = sample(L, i), r = sample(R, i);\n\t\tif (mode === \"Waveform\") {  // left above, right mirrored below\n\t\t\tvar x = -X_HALF + 2 * X_HALF * p;\n\t\t\ta.x.push(x);\n\t\t\ta.y.push(clamp(0.02 + l * g, -1, 1));\n\t\t\tb.x.push(x);\n\t\t\tb.y.push(clamp(-0.02 - r * g, -1, 1));\n\t\t} else if (mode === \"Spectrum\") {  // a horizon: the spectrum and its reflection\n\t\t\tvar h = 0.01 + (Y_HALF - 0.01) * specLevel(specAt(spec, p, logScale));\n\t\t\tvar sx = -X_HALF + 2 * X_HALF * p;\n\t\t\ta.x.push(sx);\n\t\t\ta.y.push(h);\n\t\t\tb.x.push(sx);\n\t\t\tb.y.push(-h);\n\t\t} else if (mode === \"Lissajous\") {  // goniometer: mid up, side across\n\t\t\ta.x.push(clamp((r - l) * Math.SQRT1_2 * g, -X_HALF, X_HALF));\n\t\t\ta.y.push(clamp((l + r) * Math.SQRT1_2 * g, -1, 1));\n\t\t} else if (mode === \"Radial\") {  // two rings, left outside and right inside, breathing with the level\n\t\t\tvar t = angle + 2 * Math.PI * i / POINTS;\n\t\t\tvar ra = clamp(0.45 + 0.08 * level + 0.3 * l * zoom, 0.05, 1);\n\t\t\tvar rb = clamp(0.28 + 0.05 * level - 0.2 * r * zoom, 0.03, 0.9);\n\t\t\ta.x.push(ra * Math.cos(t));\n\t\t\ta.y.push(ra * Math.sin(t));\n\t\t\tb.x.push(rb * Math.cos(-t));\n\t\t\tb.y.push(rb * Math.sin(-t));\n\t\t\ta.closed = b.closed = true;\n\t\t}\n\t}\n\tout.push(a);\n\tif (b.x.length) {\n\t\tout.push(b);\n\t}\n\treturn out;\n}\nstrands.local = 1;\n\n// polylines -> GEO_VERTS segment endpoints (@draw_mode lines); the rest are parked off screen\nfunction segments(lines) {\n\tvar x = [], y = [];\n\tfor (var s = 0; s < lines.length; s++) {\n\t\tvar ln = lines[s];\n\t\tvar n = ln.x.length;\n\t\tvar last = ln.closed ? n : n - 1;\n\t\tfor (var i = 0; i < last && x.length + 2 <= GEO_VERTS; i++) {\n\t\t\tvar j = (i + 1) % n;\n\t\t\tx.push(ln.x[i], ln.x[j]);\n\t\t\ty.push(ln.y[i], ln.y[j]);\n\t\t}\n\t}\n\twhile (x.length < GEO_VERTS) {\n\t\tx.push(PARKED);\n\t\ty.push(PARKED);\n\t}\n\treturn { x: x, y: y };\n}\nsegments.local = 1;\n\n// newest spectrogram row: BINS levels 0..1 along the same x mapping as the Spectrum scope\nfunction spectrogramRow(spec, logScale) {\n\tvar row = [];\n\tfor (var i = 0; i < BINS; i++) {\n\t\trow.push(specLevel(specAt(spec, i / (BINS - 1), logScale)));\n\t}\n\treturn row;\n}\nspectrogramRow.local = 1;\n\n// slots whose heartbeat (av_feat column 7) changed within ACTIVE_MS\nfunction activeSlots(feat, t) {\n\tvar active = [];\n\tfor (var s = 0; s < SLOTS; s++) {\n\t\tvar beat = sample(feat, s * FEATURES + 7);\n\t\tif (heart.last[s] === undefined || heart.last[s] !== beat) {\n\t\t\tif (heart.last[s] !== undefined) {\n\t\t\t\theart.changedAt[s] = t;\n\t\t\t}\n\t\t\theart.last[s] = beat;\n\t\t}\n\t\tif (heart.changedAt[s] !== undefined && t - heart.changedAt[s] <= ACTIVE_MS) {\n\t\t\tactive.push(s);\n\t\t}\n\t}\n\treturn active;\n}\nactiveSlots.local = 1;\n\n// Tracks boxes: one bar per active slot, height from its rms (-60..0 dB), as SLOTS x 6 triangle vertices\nfunction bars(feat, active) {\n\tvar x = [], y = [];\n\tvar n = active.length;\n\tvar gap = 0.04;\n\tvar width = n ? (2 * X_HALF - gap * (n + 1)) / n : 0;\n\tfor (var s = 0; s < SLOTS; s++) {\n\t\tvar k = active.indexOf(s);\n\t\tvar x0 = 0, x1 = 0, y0 = -Y_HALF, y1 = -Y_HALF;\n\t\tif (k >= 0) {\n\t\t\tvar rms = sample(feat, s * FEATURES);\n\t\t\tvar db = 20 * Math.log(Math.abs(rms) + 1e-9) / Math.LN10;\n\t\t\tx0 = -X_HALF + gap + k * (width + gap);\n\t\t\tx1 = x0 + width;\n\t\t\ty1 = y0 + 0.03 + (2 * Y_HALF - 0.03) * clamp((db + 60) / 60, 0, 1);\n\t\t}\n\t\tx.push(x0, x1, x1, x0, x1, x0);\n\t\ty.push(y0, y0, y1, y0, y1, y1);\n\t}\n\treturn { x: x, y: y };\n}\nbars.local = 1;\n\n// post-processing values for this frame: parameters plus the master's onset and level\nfunction post(m) {\n\tvar d = clamp(state.decay / 100, 0, 1);\n\tvar kick = clamp(m.onset * 8, 0, 1);\n\treturn {\n\t\tdecay: d > 0 ? 0.7 + 0.29 * d : 0,\n\t\tzoom: 1.003 + 0.04 * kick,\n\t\trot: state.spin * 0.01,\n\t\tglow: clamp(state.glow / 100, 0, 1) * (0.8 + 1.5 * clamp(m.rms * 4, 0, 1)),\n\t\tshift: clamp(state.drift / 100, 0, 1) * 0.03,\n\t\taberr: 0.002 + 0.02 * kick\n\t};\n}\npost.local = 1;\n\nfunction color(offset) {\n\tvar c = hsv(state.hue + offset, 0.75, clamp(state.intensity / 100, 0, 1));\n\treturn [c[0], c[1], c[2], 1];\n}\ncolor.local = 1;\n\n// enable flags and colors; sent once after every parameter change\nfunction refresh() {\n\tvar mode = MAIN[state.main] || \"Off\";\n\tsend([\"mesh\", \"enable\", LINE_MODES[mode] ? 1 : 0]);\n\tsend([\"mesh\", \"color\"].concat(color(0)));\n\tsend([\"torus\", \"enable\", mode === \"Torus\" ? 1 : 0]);\n\tsend([\"torus\", \"color\"].concat(color(0)));\n\tsend([\"barmesh\", \"enable\", state.boxes === 1 ? 1 : 0]);\n\tsend([\"barmesh\", \"color\"].concat(color(40)));\n\tsend([\"plane\", \"enable\", state.background === 1 ? 1 : 0]);\n\tvar c = color(-20);\n\tsend([\"pix\", \"cr\", c[0]]);\n\tsend([\"pix\", \"cg\", c[1]]);\n\tsend([\"pix\", \"cb\", c[2]]);\n\tstate.dirty = false;\n}\nrefresh.local = 1;\n\nfunction setParam(key, value) {\n\tstate[key] = value;\n\tstate.dirty = true;\n}\nsetParam.local = 1;\n\nfunction main(i) { setParam(\"main\", Math.floor(i)); }\nfunction background(i) { setParam(\"background\", Math.floor(i)); }\nfunction boxes(i) { setParam(\"boxes\", Math.floor(i)); }\nfunction range(i) { setParam(\"range\", Math.floor(i)); }\nfunction zoom(n) { setParam(\"zoom\", Math.max(1, n)); }\nfunction hue(deg) { setParam(\"hue\", deg); }\nfunction intensity(pct) { setParam(\"intensity\", pct); }\nfunction decay(pct) { state.decay = pct; }\nfunction glow(pct) { state.glow = pct; }\nfunction spin(v) { state.spin = v; }\nfunction drift(pct) { state.drift = pct; }\nfunction flash() { state.flash = 2; }\n\nfunction wl() { state.L = listOf(arguments); }\nfunction wr() { state.R = listOf(arguments); }\nfunction spec() { state.spec = listOf(arguments); }\nfunction feat() { state.feat = listOf(arguments); }\n\nfunction bang() {\n\tvar t = now();\n\tvar dt = state.lastFrame === null ? 0 : Math.min(0.1, (t - state.lastFrame) / 1000);\n\tstate.lastFrame = t;\n\tstate.angle = (state.angle + state.spin * 2 * Math.PI * dt) % (2 * Math.PI);\n\tif (state.dirty) {\n\t\trefresh();\n\t}\n\tvar mode = MAIN[state.main] || \"Off\";\n\tvar logScale = state.range === 1;\n\tvar m = master(state.feat);\n\tif (LINE_MODES[mode]) {\n\t\tvar level = clamp(m.rms * 4, 0, 1);\n\t\tvar g = segments(strands(mode, state.L, state.R, state.spec, state.zoom, logScale, state.angle, level));\n\t\tsend([\"geox\"].concat(g.x));\n\t\tsend([\"geoy\"].concat(g.y));\n\t\tsend([\"geo\"]);\n\t} else if (mode === \"Torus\") {\n\t\tvar peak = 0;\n\t\tfor (var i = 0; i < state.L.length; i++) {\n\t\t\tpeak = Math.max(peak, Math.abs(sample(state.L, i)));\n\t\t}\n\t\tstate.peak = Math.max(peak, state.peak * 0.9);\n\t\tvar s = 0.6 + 0.6 * Math.min(1, state.peak);\n\t\tsend([\"torus\", \"rotatexyz\", 20, state.angle * 180 / Math.PI * 4 % 360, 0]);\n\t\tsend([\"torus\", \"scale\", s, s, s]);\n\t}\n\tvar fx = post(m);\n\tfor (var k in fx) {\n\t\tsend([\"post\", k, fx[k]]);\n\t}\n\tif (state.background === 1) {\n\t\tsend([\"srow\"].concat(spectrogramRow(state.spec, logScale)));\n\t\tsend([\"sgram\"]);\n\t}\n\tvar active = activeSlots(state.feat, t);\n\tif (state.boxes === 1) {\n\t\tvar b = bars(state.feat, active);\n\t\tsend([\"barx\"].concat(b.x));\n\t\tsend([\"bary\"].concat(b.y));\n\t\tsend([\"bars\"]);\n\t}\n\tif (state.flash === 2) {\n\t\tsend([\"flash\", \"enable\", 1]);\n\t\tstate.flash = 1;\n\t} else if (state.flash === 1) {\n\t\tsend([\"flash\", \"enable\", 0]);\n\t\tstate.flash = 0;\n\t}\n}\n\nif (typeof module !== \"undefined\" && module.exports) {\n\tmodule.exports = {\n\t\tmain: main, background: background, boxes: boxes, range: range, zoom: zoom, hue: hue,\n\t\tintensity: intensity, decay: decay, glow: glow, spin: spin, drift: drift, flash: flash,\n\t\twl: wl, wr: wr, spec: spec, feat: feat, bang: bang,\n\t\thsv: hsv, specLevel: specLevel, specAt: specAt, strands: strands, segments: segments,\n\t\tspectrogramRow: spectrogramRow, bars: bars, activeSlots: activeSlots, post: post, master: master,\n\t\tstate: state, MAIN: MAIN, POINTS: POINTS, GEO_VERTS: GEO_VERTS, PARKED: PARKED, BINS: BINS,\n\t\tSLOTS: SLOTS, FEATURES: FEATURES, BAR_VERTS: BAR_VERTS, MASTER: MASTER,\n\t\t_setSend: function (fn) { send = fn; },\n\t\t_setNow: function (fn) { now = fn; }\n\t};\n}\n",
					"filename": "none",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Menlo",
					"fontsize": 10.0,
					"saved_object_attributes": {
						"parameter_enable": 0
					},
					"patching_rect": [
						1720.0,
						80.0,
						300.0,
						120.0
					]
				}
			},
			{
				"box": {
					"id": "obj-65",
					"maxclass": "newobj",
					"text": "t b b b b",
					"numinlets": 1,
					"numoutlets": 4,
					"outlettype": [
						"bang",
						"bang",
						"bang",
						"bang"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1720.0,
						20.0,
						73.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-66",
					"maxclass": "newobj",
					"text": "t l l",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						170.0,
						45.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-67",
					"maxclass": "newobj",
					"text": "jit.spill @plane 1 @listlength 1024",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						200.0,
						255.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-68",
					"maxclass": "newobj",
					"text": "prepend wr",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						230.0,
						80.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-69",
					"maxclass": "newobj",
					"text": "jit.spill @plane 0 @listlength 1024",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						870.0,
						200.0,
						255.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-70",
					"maxclass": "newobj",
					"text": "prepend wl",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						870.0,
						230.0,
						80.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-71",
					"maxclass": "newobj",
					"text": "jit.matrix av_spec",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"jit_matrix",
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1040.0,
						170.0,
						136.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-72",
					"maxclass": "newobj",
					"text": "jit.spill @offset 0 17 @listlength 512",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1040.0,
						200.0,
						276.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-73",
					"maxclass": "newobj",
					"text": "prepend spec",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1040.0,
						230.0,
						94.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-74",
					"maxclass": "newobj",
					"text": "jit.matrix av_feat",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"jit_matrix",
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1210.0,
						170.0,
						136.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-75",
					"maxclass": "newobj",
					"text": "jit.spill @listlength 288",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1210.0,
						200.0,
						185.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-76",
					"maxclass": "newobj",
					"text": "prepend feat",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1210.0,
						230.0,
						94.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-77",
					"maxclass": "newobj",
					"text": "route geox geoy geo barx bary bars srow sgram post mesh barmesh torus plane pix flash",
					"numinlets": 2,
					"numoutlets": 16,
					"outlettype": [
						"",
						"",
						"",
						"",
						"",
						"",
						"",
						"",
						"",
						"",
						"",
						"",
						"",
						"",
						"",
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1720.0,
						260.0,
						560.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-78",
					"maxclass": "newobj",
					"text": "jit.gl.node ---av @name ---scene @capture 1 @erase_color 0 0 0 1",
					"numinlets": 1,
					"numoutlets": 3,
					"outlettype": [
						"jit_gl_texture",
						"",
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						2230.0,
						650.0,
						360.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-79",
					"maxclass": "newobj",
					"text": "jit.gl.pix ---av",
					"numinlets": 2,
					"numoutlets": 2,
					"outlettype": [
						"jit_gl_texture",
						""
					],
					"patcher": {
						"fileversion": 1,
						"appversion": {
							"major": 9,
							"minor": 1,
							"revision": 5,
							"architecture": "x64",
							"modernui": 1
						},
						"classnamespace": "jit.gen",
						"rect": [
							100.0,
							100.0,
							600.0,
							342.0
						],
						"openinpresentation": 0,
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
						"description": "",
						"digest": "",
						"tags": "",
						"boxes": [
							{
								"box": {
									"id": "obj-1",
									"maxclass": "codebox",
									"code": "hue_rot(c, a) {\n\tk = vec(0.57735, 0.57735, 0.57735);\n\tca = cos(a);\n\tsa = sin(a);\n\treturn c * ca + cross(k, c) * sa + k * dot(k, c) * (1. - ca);\n}\n\n// in1: this frame's scene, in2: the previous output (trails)\nParam decay(0.9);\nParam zoom(1.003);\nParam rot(0.001);\nParam glow(0.5);\nParam shift(0.01);\nParam aberr(0.002);\nParam vignette(0.8);\n\nuv = norm - 0.5;\nca = cos(rot);\nsa = sin(rot);\nfuv = vec(uv.x * ca - uv.y * sa, uv.x * sa + uv.y * ca) / zoom + 0.5;\ntrail = hue_rot(sample(in2, fuv).xyz, shift) * decay;\noff = uv * aberr;\nfresh = vec(sample(in1, norm + off).x, sample(in1, norm).y, sample(in1, norm - off).z);\nhalo = vec(0., 0., 0.);\nfor (i = 0; i < 8; i += 1) {\n\ta = i * 0.7853982;\n\td = vec(cos(a), sin(a));\n\thalo += sample(in1, norm + d * 0.006).xyz + sample(in1, norm + d * 0.016).xyz * 0.6;\n}\ncol = max(fresh, trail) + halo * (glow / 12.8);\nv = clamp(1. - dot(uv, uv) * vignette * 2., 0., 1.);\nout1 = concat(col * v, 1.);\n",
									"numinlets": 2,
									"numoutlets": 1,
									"outlettype": [
										""
									],
									"fontname": "<Monospaced>",
									"fontsize": 12.0,
									"patching_rect": [
										20.0,
										60.0,
										400.0,
										200.0
									]
								}
							},
							{
								"box": {
									"id": "obj-2",
									"maxclass": "newobj",
									"text": "in 1",
									"numinlets": 0,
									"numoutlets": 1,
									"outlettype": [
										""
									],
									"fontname": "Arial",
									"fontsize": 12.0,
									"patching_rect": [
										20.0,
										20.0,
										40.0,
										22.0
									]
								}
							},
							{
								"box": {
									"id": "obj-3",
									"maxclass": "newobj",
									"text": "in 2",
									"numinlets": 0,
									"numoutlets": 1,
									"outlettype": [
										""
									],
									"fontname": "Arial",
									"fontsize": 12.0,
									"patching_rect": [
										80.0,
										20.0,
										40.0,
										22.0
									]
								}
							},
							{
								"box": {
									"id": "obj-4",
									"maxclass": "newobj",
									"text": "out 1",
									"numinlets": 1,
									"numoutlets": 0,
									"fontname": "Arial",
									"fontsize": 12.0,
									"patching_rect": [
										20.0,
										280.0,
										40.0,
										22.0
									]
								}
							}
						],
						"lines": [
							{
								"patchline": {
									"source": [
										"obj-2",
										0
									],
									"destination": [
										"obj-1",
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
										"obj-1",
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
										"obj-4",
										0
									]
								}
							}
						],
						"autosave": 0
					},
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						2230.0,
						740.0,
						122.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-80",
					"maxclass": "newobj",
					"text": "jit.gl.texture ---av",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"jit_gl_texture",
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						2570.0,
						740.0,
						150.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-81",
					"maxclass": "newobj",
					"text": "t l b",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						"bang"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						2230.0,
						680.0,
						45.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-82",
					"maxclass": "newobj",
					"text": "jit.gl.videoplane ---av @transform_reset 1 @layer 1 @depth_enable 0",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"jit_matrix",
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						2230.0,
						800.0,
						360.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-83",
					"maxclass": "newobj",
					"text": "jit.matrix ---geo 3 float32 4096",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"jit_matrix",
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1720.0,
						350.0,
						234.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-84",
					"maxclass": "newobj",
					"text": "jit.fill ---geo @plane 0",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1720.0,
						320.0,
						178.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-85",
					"maxclass": "newobj",
					"text": "jit.fill ---geo @plane 1",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1890.0,
						320.0,
						178.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-86",
					"maxclass": "newobj",
					"text": "jit.gl.mesh ---scene @draw_mode lines @transform_reset 2 @depth_enable 0 @layer 1 @color 0.2 0.8 1 1",
					"numinlets": 9,
					"numoutlets": 2,
					"outlettype": [
						"",
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1720.0,
						380.0,
						420.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-87",
					"maxclass": "newobj",
					"text": "jit.matrix ---bars 3 float32 96",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"jit_matrix",
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						2230.0,
						350.0,
						227.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-88",
					"maxclass": "newobj",
					"text": "jit.fill ---bars @plane 0",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						2230.0,
						320.0,
						185.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-89",
					"maxclass": "newobj",
					"text": "jit.fill ---bars @plane 1",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						2400.0,
						320.0,
						185.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-90",
					"maxclass": "newobj",
					"text": "jit.gl.mesh ---scene @draw_mode triangles @transform_reset 2 @depth_enable 0 @layer 2 @enable 0",
					"numinlets": 9,
					"numoutlets": 2,
					"outlettype": [
						"",
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						2230.0,
						380.0,
						420.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-91",
					"maxclass": "newobj",
					"text": "jit.gl.gridshape ---scene @shape torus @dim 96 96 @poly_mode 1 1 @layer 1 @enable 0",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"jit_matrix",
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						2740.0,
						320.0,
						420.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-92",
					"maxclass": "newobj",
					"text": "jit.gl.gridshape ---av @shape plane @transform_reset 1 @color 1 1 1 1 @enable 0 @layer 10 @depth_enable 0",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"jit_matrix",
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						2740.0,
						350.0,
						420.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-93",
					"maxclass": "newobj",
					"text": "jit.matrix ---srow 1 float32 512 1",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"jit_matrix",
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1720.0,
						470.0,
						248.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-94",
					"maxclass": "newobj",
					"text": "jit.fill ---srow",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1720.0,
						440.0,
						122.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-95",
					"maxclass": "newobj",
					"text": "jit.gl.pix ---av @adapt 0 @dim 512 256",
					"numinlets": 2,
					"numoutlets": 2,
					"outlettype": [
						"jit_gl_texture",
						""
					],
					"patcher": {
						"fileversion": 1,
						"appversion": {
							"major": 9,
							"minor": 1,
							"revision": 5,
							"architecture": "x64",
							"modernui": 1
						},
						"classnamespace": "jit.gen",
						"rect": [
							100.0,
							100.0,
							600.0,
							342.0
						],
						"openinpresentation": 0,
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
						"description": "",
						"digest": "",
						"tags": "",
						"boxes": [
							{
								"box": {
									"id": "obj-1",
									"maxclass": "codebox",
									"code": "// in1: newest spectrum row (512 x 1, levels 0..1), in2: the previous frame\nParam cr(0.2);\nParam cg(0.8);\nParam cb(1.);\nrows = 256.;\nfresh = sample(in1, vec(norm.x, 0.5)).x;\nprev = sample(in2, vec(norm.x, norm.y + 1. / rows));\ntop = step(1. - 1. / rows, norm.y);\nc = vec(fresh * cr, fresh * cg, fresh * cb, 1.);\nout1 = mix(prev, c, top);\n",
									"numinlets": 2,
									"numoutlets": 1,
									"outlettype": [
										""
									],
									"fontname": "<Monospaced>",
									"fontsize": 12.0,
									"patching_rect": [
										20.0,
										60.0,
										400.0,
										200.0
									]
								}
							},
							{
								"box": {
									"id": "obj-2",
									"maxclass": "newobj",
									"text": "in 1",
									"numinlets": 0,
									"numoutlets": 1,
									"outlettype": [
										""
									],
									"fontname": "Arial",
									"fontsize": 12.0,
									"patching_rect": [
										20.0,
										20.0,
										40.0,
										22.0
									]
								}
							},
							{
								"box": {
									"id": "obj-3",
									"maxclass": "newobj",
									"text": "in 2",
									"numinlets": 0,
									"numoutlets": 1,
									"outlettype": [
										""
									],
									"fontname": "Arial",
									"fontsize": 12.0,
									"patching_rect": [
										80.0,
										20.0,
										40.0,
										22.0
									]
								}
							},
							{
								"box": {
									"id": "obj-4",
									"maxclass": "newobj",
									"text": "out 1",
									"numinlets": 1,
									"numoutlets": 0,
									"fontname": "Arial",
									"fontsize": 12.0,
									"patching_rect": [
										20.0,
										280.0,
										40.0,
										22.0
									]
								}
							}
						],
						"lines": [
							{
								"patchline": {
									"source": [
										"obj-2",
										0
									],
									"destination": [
										"obj-1",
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
										"obj-1",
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
										"obj-4",
										0
									]
								}
							}
						],
						"autosave": 0
					},
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1720.0,
						530.0,
						276.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-96",
					"maxclass": "newobj",
					"text": "jit.gl.texture ---av @dim 512 256",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"jit_gl_texture",
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						2060.0,
						560.0,
						241.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-97",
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
						1890.0,
						470.0,
						45.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-98",
					"maxclass": "newobj",
					"text": "jit.gl.videoplane ---scene @transform_reset 1 @layer 0 @depth_enable 0 @enable 0",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"jit_matrix",
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						1720.0,
						590.0,
						420.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-99",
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
						2230.0,
						20.0,
						300.0,
						120.0
					]
				}
			},
			{
				"box": {
					"id": "obj-100",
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
						2570.0,
						140.0,
						94.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-101",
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
						2400.0,
						170.0,
						66.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-102",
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
						2400.0,
						200.0,
						136.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-103",
					"maxclass": "comment",
					"text": "AV Render",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 11.0,
					"patching_rect": [
						3080.0,
						20.0,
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
					"id": "obj-104",
					"maxclass": "comment",
					"text": "waiting for init",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						3080.0,
						50.0,
						200.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						464.0,
						24.0,
						148.0,
						36.0
					]
				}
			},
			{
				"box": {
					"id": "obj-105",
					"maxclass": "comment",
					"text": "fps -",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						3080.0,
						80.0,
						200.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						464.0,
						64.0,
						148.0,
						18.0
					]
				}
			},
			{
				"box": {
					"id": "obj-106",
					"maxclass": "comment",
					"text": "Display",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						3250.0,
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
					"id": "obj-107",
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
						3420.0,
						20.0,
						100.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						80.0,
						25.0,
						70.0,
						15.0
					]
				}
			},
			{
				"box": {
					"id": "obj-108",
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
						3590.0,
						20.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-109",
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
						3760.0,
						20.0,
						115.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-110",
					"maxclass": "comment",
					"text": "Fullscreen",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						3250.0,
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
					"id": "obj-111",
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
						3420.0,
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
					"id": "obj-112",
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
						3590.0,
						80.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-113",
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
						3760.0,
						80.0,
						136.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-114",
					"maxclass": "comment",
					"text": "Display Link",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						3250.0,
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
					"id": "obj-115",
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
						3420.0,
						140.0,
						15.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						80.0,
						65.0,
						15.0,
						15.0
					]
				}
			},
			{
				"box": {
					"id": "obj-116",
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
						3590.0,
						140.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-117",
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
						3760.0,
						140.0,
						143.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-118",
					"maxclass": "comment",
					"text": "Sync",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						3250.0,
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
					"id": "obj-119",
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
						3420.0,
						200.0,
						15.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						80.0,
						85.0,
						15.0,
						15.0
					]
				}
			},
			{
				"box": {
					"id": "obj-120",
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
						3590.0,
						200.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-121",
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
						3760.0,
						200.0,
						94.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-122",
					"maxclass": "comment",
					"text": "Target FPS",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						3250.0,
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
					"id": "obj-123",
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
						3420.0,
						260.0,
						44.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						80.0,
						105.0,
						50.0,
						15.0
					]
				}
			},
			{
				"box": {
					"id": "obj-124",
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
						3590.0,
						260.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-125",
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
						3760.0,
						260.0,
						87.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-126",
					"maxclass": "comment",
					"text": "Audio Delay",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						3250.0,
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
					"id": "obj-127",
					"maxclass": "live.numbox",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						"float"
					],
					"parameter_enable": 1,
					"varname": "audio_delay",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "Audio Delay",
							"parameter_shortname": "Audio Delay",
							"parameter_linknames": 0,
							"parameter_modmode": 0,
							"parameter_initial_enable": 1,
							"parameter_type": 0,
							"parameter_mmin": 0.0,
							"parameter_mmax": 120.0,
							"parameter_initial": [
								0.0
							],
							"parameter_unitstyle": 2
						}
					},
					"patching_rect": [
						3420.0,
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
					"id": "obj-128",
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
						3590.0,
						320.0,
						45.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-129",
					"maxclass": "comment",
					"text": "Test Pulse",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						3250.0,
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
					"id": "obj-130",
					"maxclass": "live.toggle",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"parameter_enable": 1,
					"varname": "test_pulse",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "Test Pulse",
							"parameter_shortname": "Test Pulse",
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
						3420.0,
						380.0,
						15.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						80.0,
						145.0,
						15.0,
						15.0
					]
				}
			},
			{
				"box": {
					"id": "obj-131",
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
						3590.0,
						380.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-132",
					"maxclass": "comment",
					"text": "Main",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						3250.0,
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
					"id": "obj-133",
					"maxclass": "live.menu",
					"numinlets": 1,
					"numoutlets": 3,
					"outlettype": [
						"",
						"",
						"float"
					],
					"parameter_enable": 1,
					"varname": "main",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "Main",
							"parameter_shortname": "Main",
							"parameter_linknames": 0,
							"parameter_modmode": 0,
							"parameter_initial_enable": 1,
							"parameter_type": 2,
							"parameter_enum": [
								"Off",
								"Waveform",
								"Spectrum",
								"Lissajous",
								"Radial",
								"Torus"
							],
							"parameter_mmax": 5,
							"parameter_initial": [
								4
							]
						}
					},
					"patching_rect": [
						3420.0,
						440.0,
						100.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						232.0,
						25.0,
						70.0,
						15.0
					]
				}
			},
			{
				"box": {
					"id": "obj-134",
					"maxclass": "newobj",
					"text": "i 4",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"int"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						3590.0,
						440.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-135",
					"maxclass": "newobj",
					"text": "prepend main",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						3760.0,
						440.0,
						94.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-136",
					"maxclass": "comment",
					"text": "Background",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						3250.0,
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
					"id": "obj-137",
					"maxclass": "live.menu",
					"numinlets": 1,
					"numoutlets": 3,
					"outlettype": [
						"",
						"",
						"float"
					],
					"parameter_enable": 1,
					"varname": "background",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "Background",
							"parameter_shortname": "Background",
							"parameter_linknames": 0,
							"parameter_modmode": 0,
							"parameter_initial_enable": 1,
							"parameter_type": 2,
							"parameter_enum": [
								"Black",
								"Spectrogram"
							],
							"parameter_mmax": 1,
							"parameter_initial": [
								0
							]
						}
					},
					"patching_rect": [
						3420.0,
						500.0,
						100.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						232.0,
						45.0,
						70.0,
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
						3590.0,
						500.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-139",
					"maxclass": "newobj",
					"text": "prepend background",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						3760.0,
						500.0,
						136.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-140",
					"maxclass": "comment",
					"text": "Boxes",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						3250.0,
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
					"id": "obj-141",
					"maxclass": "live.menu",
					"numinlets": 1,
					"numoutlets": 3,
					"outlettype": [
						"",
						"",
						"float"
					],
					"parameter_enable": 1,
					"varname": "boxes",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "Boxes",
							"parameter_shortname": "Boxes",
							"parameter_linknames": 0,
							"parameter_modmode": 0,
							"parameter_initial_enable": 1,
							"parameter_type": 2,
							"parameter_enum": [
								"Off",
								"Tracks"
							],
							"parameter_mmax": 1,
							"parameter_initial": [
								0
							]
						}
					},
					"patching_rect": [
						3420.0,
						560.0,
						100.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						232.0,
						65.0,
						70.0,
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
						3590.0,
						560.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-143",
					"maxclass": "newobj",
					"text": "prepend boxes",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						3760.0,
						560.0,
						101.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-144",
					"maxclass": "comment",
					"text": "Spectrum Range",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						3250.0,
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
					"id": "obj-145",
					"maxclass": "live.menu",
					"numinlets": 1,
					"numoutlets": 3,
					"outlettype": [
						"",
						"",
						"float"
					],
					"parameter_enable": 1,
					"varname": "spectrum_range",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "Spectrum Range",
							"parameter_shortname": "Spectrum Range",
							"parameter_linknames": 0,
							"parameter_modmode": 0,
							"parameter_initial_enable": 1,
							"parameter_type": 2,
							"parameter_enum": [
								"Linear",
								"Log"
							],
							"parameter_mmax": 1,
							"parameter_initial": [
								1
							]
						}
					},
					"patching_rect": [
						3420.0,
						620.0,
						100.0,
						15.0
					],
					"presentation": 1,
					"presentation_rect": [
						232.0,
						85.0,
						70.0,
						15.0
					]
				}
			},
			{
				"box": {
					"id": "obj-146",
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
						3590.0,
						620.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-147",
					"maxclass": "newobj",
					"text": "prepend range",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						3760.0,
						620.0,
						101.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-148",
					"maxclass": "comment",
					"text": "Scope Zoom",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						3250.0,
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
					"id": "obj-149",
					"maxclass": "live.numbox",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						"float"
					],
					"parameter_enable": 1,
					"varname": "scope_zoom",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "Scope Zoom",
							"parameter_shortname": "Scope Zoom",
							"parameter_linknames": 0,
							"parameter_modmode": 0,
							"parameter_initial_enable": 1,
							"parameter_type": 1,
							"parameter_mmin": 1,
							"parameter_mmax": 16,
							"parameter_initial": [
								1
							],
							"parameter_unitstyle": 0
						}
					},
					"patching_rect": [
						3420.0,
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
					"id": "obj-150",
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
						3590.0,
						680.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-151",
					"maxclass": "newobj",
					"text": "prepend zoom",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						3760.0,
						680.0,
						94.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-152",
					"maxclass": "comment",
					"text": "Hue",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						3250.0,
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
					"id": "obj-153",
					"maxclass": "live.numbox",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						"float"
					],
					"parameter_enable": 1,
					"varname": "hue",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "Hue",
							"parameter_shortname": "Hue",
							"parameter_linknames": 0,
							"parameter_modmode": 0,
							"parameter_initial_enable": 1,
							"parameter_type": 0,
							"parameter_mmin": 0.0,
							"parameter_mmax": 360.0,
							"parameter_initial": [
								200.0
							],
							"parameter_unitstyle": 1
						}
					},
					"patching_rect": [
						3420.0,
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
					"id": "obj-154",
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
						3590.0,
						740.0,
						59.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-155",
					"maxclass": "newobj",
					"text": "prepend hue",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						3760.0,
						740.0,
						87.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-156",
					"maxclass": "comment",
					"text": "Intensity",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						3250.0,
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
					"id": "obj-157",
					"maxclass": "live.numbox",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						"float"
					],
					"parameter_enable": 1,
					"varname": "intensity",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "Intensity",
							"parameter_shortname": "Intensity",
							"parameter_linknames": 0,
							"parameter_modmode": 0,
							"parameter_initial_enable": 1,
							"parameter_type": 0,
							"parameter_mmin": 0.0,
							"parameter_mmax": 100.0,
							"parameter_initial": [
								70.0
							],
							"parameter_unitstyle": 5
						}
					},
					"patching_rect": [
						3420.0,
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
					"id": "obj-158",
					"maxclass": "newobj",
					"text": "f 70.0",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"float"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						3590.0,
						800.0,
						52.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-159",
					"maxclass": "newobj",
					"text": "prepend intensity",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						3760.0,
						800.0,
						129.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-160",
					"maxclass": "comment",
					"text": "Decay",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						3250.0,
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
					"id": "obj-161",
					"maxclass": "live.numbox",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						"float"
					],
					"parameter_enable": 1,
					"varname": "decay",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "Decay",
							"parameter_shortname": "Decay",
							"parameter_linknames": 0,
							"parameter_modmode": 0,
							"parameter_initial_enable": 1,
							"parameter_type": 0,
							"parameter_mmin": 0.0,
							"parameter_mmax": 100.0,
							"parameter_initial": [
								70.0
							],
							"parameter_unitstyle": 5
						}
					},
					"patching_rect": [
						3420.0,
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
					"id": "obj-162",
					"maxclass": "newobj",
					"text": "f 70.0",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"float"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						3590.0,
						860.0,
						52.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-163",
					"maxclass": "newobj",
					"text": "prepend decay",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						3760.0,
						860.0,
						101.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-164",
					"maxclass": "comment",
					"text": "Glow",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						3250.0,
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
					"id": "obj-165",
					"maxclass": "live.numbox",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						"float"
					],
					"parameter_enable": 1,
					"varname": "glow",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "Glow",
							"parameter_shortname": "Glow",
							"parameter_linknames": 0,
							"parameter_modmode": 0,
							"parameter_initial_enable": 1,
							"parameter_type": 0,
							"parameter_mmin": 0.0,
							"parameter_mmax": 100.0,
							"parameter_initial": [
								50.0
							],
							"parameter_unitstyle": 5
						}
					},
					"patching_rect": [
						3420.0,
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
					"id": "obj-166",
					"maxclass": "newobj",
					"text": "f 50.0",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"float"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						3590.0,
						920.0,
						52.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-167",
					"maxclass": "newobj",
					"text": "prepend glow",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						3760.0,
						920.0,
						94.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-168",
					"maxclass": "comment",
					"text": "Spin",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						3250.0,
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
					"id": "obj-169",
					"maxclass": "live.numbox",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						"float"
					],
					"parameter_enable": 1,
					"varname": "spin",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "Spin",
							"parameter_shortname": "Spin",
							"parameter_linknames": 0,
							"parameter_modmode": 0,
							"parameter_initial_enable": 1,
							"parameter_type": 0,
							"parameter_mmin": -1.0,
							"parameter_mmax": 1.0,
							"parameter_initial": [
								0.1
							],
							"parameter_unitstyle": 1
						}
					},
					"patching_rect": [
						3420.0,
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
					"id": "obj-170",
					"maxclass": "newobj",
					"text": "f 0.1",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"float"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						3590.0,
						980.0,
						45.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-171",
					"maxclass": "newobj",
					"text": "prepend spin",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						3760.0,
						980.0,
						94.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-172",
					"maxclass": "comment",
					"text": "Color Drift",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						3250.0,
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
					"id": "obj-173",
					"maxclass": "live.numbox",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						"float"
					],
					"parameter_enable": 1,
					"varname": "color_drift",
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "Color Drift",
							"parameter_shortname": "Color Drift",
							"parameter_linknames": 0,
							"parameter_modmode": 0,
							"parameter_initial_enable": 1,
							"parameter_type": 0,
							"parameter_mmin": 0.0,
							"parameter_mmax": 100.0,
							"parameter_initial": [
								30.0
							],
							"parameter_unitstyle": 5
						}
					},
					"patching_rect": [
						3420.0,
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
					"id": "obj-174",
					"maxclass": "newobj",
					"text": "f 30.0",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"float"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						3590.0,
						1040.0,
						52.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-175",
					"maxclass": "newobj",
					"text": "prepend drift",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						3760.0,
						1040.0,
						101.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-176",
					"maxclass": "newobj",
					"text": "print AVRender-unrouted",
					"numinlets": 1,
					"numoutlets": 0,
					"outlettype": [],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						3080.0,
						260.0,
						171.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-177",
					"maxclass": "message",
					"text": "flash",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						530.0,
						140.0,
						45.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-178",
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
						3930.0,
						20.0,
						115.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-179",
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
						3930.0,
						50.0,
						80.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-180",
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
						3930.0,
						80.0,
						45.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-181",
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
						3930.0,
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
						"obj-2",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-7",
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
						"obj-7",
						1
					],
					"destination": [
						"obj-4",
						1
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
						"obj-9",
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
						"obj-12",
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
						"obj-12",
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
						"obj-1",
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
						"obj-1",
						1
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
						"obj-20",
						0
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
						"obj-22",
						0
					],
					"destination": [
						"obj-21",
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
						"obj-21",
						2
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
						"obj-16",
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
						"obj-15",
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
						"obj-16",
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
						"obj-15",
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
						"obj-35",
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
						"obj-16",
						0
					],
					"destination": [
						"obj-34",
						2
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
						"obj-36",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-36",
						1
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
						"obj-16",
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
						"obj-20",
						0
					],
					"destination": [
						"obj-40",
						0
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
						"obj-41",
						0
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
						"obj-42",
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
						"obj-44",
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
						"obj-44",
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
						"obj-44",
						2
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
						"obj-48",
						0
					],
					"destination": [
						"obj-47",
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
						"obj-47",
						2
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
						"obj-51",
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
						"obj-16",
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
						"obj-15",
						0
					],
					"destination": [
						"obj-53",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-52",
						0
					],
					"destination": [
						"obj-53",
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
						"obj-53",
						2
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-52",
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
						"obj-56",
						0
					],
					"destination": [
						"obj-55",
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
						"obj-55",
						2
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
						"obj-57",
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
						"obj-57",
						1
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
						"obj-57",
						2
					],
					"destination": [
						"obj-59",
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
						"obj-59",
						2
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
						"obj-60",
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
						"obj-60",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-61",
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
						"obj-61",
						1
					],
					"destination": [
						"obj-65",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-65",
						3
					],
					"destination": [
						"obj-60",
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
						"obj-66",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-66",
						1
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
						"obj-68",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-68",
						0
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
						"obj-66",
						0
					],
					"destination": [
						"obj-69",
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
						"obj-64",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-65",
						2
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
						0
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
						"obj-65",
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
						"obj-64",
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
						"obj-64",
						0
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
						"obj-77",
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
						"obj-81",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-81",
						1
					],
					"destination": [
						"obj-80",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-80",
						0
					],
					"destination": [
						"obj-79",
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
						"obj-82",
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
						"obj-80",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-77",
						8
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
						"obj-77",
						0
					],
					"destination": [
						"obj-84",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-77",
						1
					],
					"destination": [
						"obj-85",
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
						"obj-86",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-77",
						2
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
						"obj-77",
						9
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
						"obj-77",
						3
					],
					"destination": [
						"obj-88",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-77",
						4
					],
					"destination": [
						"obj-89",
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
						"obj-90",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-77",
						5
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
						"obj-77",
						10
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
						"obj-77",
						11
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
						"obj-77",
						14
					],
					"destination": [
						"obj-92",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-77",
						6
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
						"obj-77",
						7
					],
					"destination": [
						"obj-97",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-97",
						1
					],
					"destination": [
						"obj-96",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-96",
						0
					],
					"destination": [
						"obj-95",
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
						"obj-93",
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
						"obj-95",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-77",
						13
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
						"obj-98",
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
						"obj-96",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-77",
						12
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
						"obj-99",
						0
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
						"obj-99",
						1
					],
					"destination": [
						"obj-100",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-100",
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
						3
					],
					"destination": [
						"obj-101",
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
						"obj-61",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-99",
						2
					],
					"destination": [
						"obj-104",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-62",
						1
					],
					"destination": [
						"obj-105",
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
						"obj-109",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-108",
						0
					],
					"destination": [
						"obj-109",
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
						"obj-99",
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
						"obj-108",
						1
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
						"obj-113",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-112",
						0
					],
					"destination": [
						"obj-113",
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
						"obj-99",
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
						"obj-112",
						1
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
						"obj-117",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-116",
						0
					],
					"destination": [
						"obj-117",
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
						"obj-61",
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
						"obj-116",
						1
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
						"obj-121",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-120",
						0
					],
					"destination": [
						"obj-121",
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
						"obj-61",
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
						"obj-120",
						1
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
						"obj-125",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-124",
						0
					],
					"destination": [
						"obj-125",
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
						"obj-61",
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
						"obj-124",
						1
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
						"obj-7",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-128",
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
						"obj-127",
						0
					],
					"destination": [
						"obj-128",
						1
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
						"obj-8",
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
						"obj-8",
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
						"obj-64",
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
						"obj-64",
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
						"obj-64",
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
						"obj-64",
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
						"obj-64",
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
						"obj-64",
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
						"obj-64",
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
						"obj-64",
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
						"obj-64",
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
						"obj-64",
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
						"obj-173",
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
						"obj-64",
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
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-77",
						15
					],
					"destination": [
						"obj-176",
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
						"obj-177",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-177",
						0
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
						"obj-178",
						0
					],
					"destination": [
						"obj-179",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-179",
						0
					],
					"destination": [
						"obj-180",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-180",
						1
					],
					"destination": [
						"obj-108",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-180",
						1
					],
					"destination": [
						"obj-112",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-180",
						1
					],
					"destination": [
						"obj-116",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-180",
						1
					],
					"destination": [
						"obj-120",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-180",
						1
					],
					"destination": [
						"obj-124",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-180",
						1
					],
					"destination": [
						"obj-128",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-180",
						1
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
						"obj-180",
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
						"obj-180",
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
						"obj-180",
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
						"obj-180",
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
						"obj-180",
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
						"obj-180",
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
						"obj-180",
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
						"obj-180",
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
						"obj-180",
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
						"obj-180",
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
						"obj-180",
						1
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
						"obj-180",
						0
					],
					"destination": [
						"obj-181",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-181",
						0
					],
					"destination": [
						"obj-99",
						0
					]
				}
			}
		],
		"parameters": {
			"obj-107": [
				"Display",
				"Display",
				0
			],
			"obj-111": [
				"Fullscreen",
				"Fullscreen",
				0
			],
			"obj-115": [
				"Display Link",
				"Display Link",
				0
			],
			"obj-119": [
				"Sync",
				"Sync",
				0
			],
			"obj-123": [
				"Target FPS",
				"Target FPS",
				0
			],
			"obj-127": [
				"Audio Delay",
				"Audio Delay",
				0
			],
			"obj-130": [
				"Test Pulse",
				"Test Pulse",
				0
			],
			"obj-133": [
				"Main",
				"Main",
				0
			],
			"obj-137": [
				"Background",
				"Background",
				0
			],
			"obj-141": [
				"Boxes",
				"Boxes",
				0
			],
			"obj-145": [
				"Spectrum Range",
				"Spectrum Range",
				0
			],
			"obj-149": [
				"Scope Zoom",
				"Scope Zoom",
				0
			],
			"obj-153": [
				"Hue",
				"Hue",
				0
			],
			"obj-157": [
				"Intensity",
				"Intensity",
				0
			],
			"obj-161": [
				"Decay",
				"Decay",
				0
			],
			"obj-165": [
				"Glow",
				"Glow",
				0
			],
			"obj-169": [
				"Spin",
				"Spin",
				0
			],
			"obj-173": [
				"Color Drift",
				"Color Drift",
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
