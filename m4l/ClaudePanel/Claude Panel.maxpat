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
			746.0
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
						80.0,
						66.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-3",
					"maxclass": "newobj",
					"text": "node.script agent.js @watch 0",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": [
						"",
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						200.0,
						200.0,
						200.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-4",
					"maxclass": "message",
					"text": "script start",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						200.0,
						100.0,
						94.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-5",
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
						200.0,
						20.0,
						115.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-6",
					"maxclass": "newobj",
					"text": "delay 500",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"bang"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						200.0,
						60.0,
						73.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-7",
					"maxclass": "newobj",
					"text": "print ClaudePanel",
					"numinlets": 1,
					"numoutlets": 0,
					"outlettype": [],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						420.0,
						240.0,
						129.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-8",
					"maxclass": "newobj",
					"text": "route url status cost update restart state label",
					"numinlets": 2,
					"numoutlets": 8,
					"outlettype": [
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
						200.0,
						240.0,
						346.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-9",
					"maxclass": "newobj",
					"text": "p claude_chat",
					"numinlets": 1,
					"numoutlets": 0,
					"outlettype": [],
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
							520.0,
							680.0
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
						"toolbarvisible": 0,
						"description": "",
						"digest": "",
						"tags": "",
						"boxes": [
							{
								"box": {
									"id": "obj-1",
									"maxclass": "inlet",
									"numinlets": 0,
									"numoutlets": 1,
									"outlettype": [
										""
									],
									"fontname": "Ableton Sans Medium",
									"fontsize": 10.0,
									"patching_rect": [
										10.0,
										700.0,
										30.0,
										30.0
									]
								}
							},
							{
								"box": {
									"id": "obj-2",
									"maxclass": "jweb",
									"numinlets": 1,
									"numoutlets": 1,
									"outlettype": [
										""
									],
									"fontname": "Ableton Sans Medium",
									"fontsize": 10.0,
									"rendermode": 1,
									"varname": "chat",
									"patching_rect": [
										0.0,
										0.0,
										520.0,
										680.0
									],
									"presentation": 1,
									"presentation_rect": [
										0.0,
										0.0,
										520.0,
										680.0
									]
								}
							},
							{
								"box": {
									"id": "obj-3",
									"maxclass": "v8.codebox",
									"code": "// Claude Panel chat window: keep the jweb as large as the [p claude_chat] window (docs/design/phase-5.md 3).\n// ES5 on purpose: the same file runs in Max (v8.codebox) and in node tests.\n//\n// Max sends no message when a patcher window is resized, so a Task polls the window size every\n// POLL_MS and resizes the box named \"chat\" (the jweb) to fill it. The page (ui/index.html) then\n// reflows to the jweb size with CSS.\n//\n// Inlet 0: bang re-fits now, even when the size has not changed.\ninlets = 1;\noutlets = 0;\n\nvar POLL_MS = 200;\nvar MIN_W = 240;\nvar MIN_H = 200;\n\nvar self = this;  // Max binds patcher to the script object, which is the top-level this\nvar last = null;\n\n// -> [width, height] of the open window, or null while it is closed.\nvar windowSize = function () {\n\tvar wind = self.patcher && self.patcher.wind;\n\tif (!wind || !wind.visible) {\n\t\treturn null;\n\t}\n\treturn wind.size;\n};\n\n// -> true once the jweb has the new size (false while the box does not exist yet).\nvar resize = function (w, h) {\n\tvar box = self.patcher.getnamed(\"chat\");\n\tif (!box) {\n\t\treturn false;\n\t}\n\tbox.setboxattr(\"patching_rect\", 0, 0, w, h);\n\tbox.setboxattr(\"presentation_rect\", 0, 0, w, h);\n\treturn true;\n};\n\n// -> [w, h] for the jweb, or null when it already has that size.\nfunction target(size) {\n\tif (!size || size.length < 2 || !(size[0] > 0) || !(size[1] > 0)) {\n\t\treturn null;\n\t}\n\tvar w = Math.max(MIN_W, Math.round(size[0]));\n\tvar h = Math.max(MIN_H, Math.round(size[1]));\n\tif (last && last[0] === w && last[1] === h) {\n\t\treturn null;\n\t}\n\treturn [w, h];\n}\ntarget.local = 1;\n\nfunction tick() {\n\tvar next = target(windowSize());\n\tif (next && resize(next[0], next[1])) {\n\t\tlast = next;\n\t}\n}\ntick.local = 1;\n\nfunction bang() {\n\tlast = null;\n\ttick();\n}\n\nvar poll = null;\nif (typeof Task !== \"undefined\") {\n\tpoll = new Task(tick, this);\n\tpoll.interval = POLL_MS;\n\tpoll.repeat();\n}\n\nfunction notifydeleted() {\n\tif (poll) {\n\t\tpoll.cancel();\n\t}\n}\n\nif (typeof module !== \"undefined\" && module.exports) {\n\tmodule.exports = {\n\t\tbang: bang, tick: tick, target: target, MIN_W: MIN_W, MIN_H: MIN_H,\n\t\t_setWindow: function (fn) { windowSize = fn; },\n\t\t_setResize: function (fn) { resize = fn; }\n\t};\n}\n",
									"filename": "none",
									"numinlets": 1,
									"numoutlets": 0,
									"outlettype": [],
									"fontname": "Menlo",
									"fontsize": 10.0,
									"saved_object_attributes": {
										"parameter_enable": 0
									},
									"patching_rect": [
										60.0,
										700.0,
										260.0,
										60.0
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
							}
						],
						"parameters": {},
						"dependency_cache": [],
						"latency": 0,
						"autosave": 0
					},
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						200.0,
						330.0,
						101.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-10",
					"maxclass": "newobj",
					"text": "prepend url",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						200.0,
						280.0,
						87.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-11",
					"maxclass": "panel",
					"numinlets": 1,
					"numoutlets": 0,
					"mode": 0,
					"border": 0,
					"ignoreclick": 1,
					"saved_attribute_attributes": {
						"bgfillcolor": {
							"expression": "themecolor.live_lcd_bg"
						}
					},
					"bgcolor": [
						0.094,
						0.094,
						0.094,
						1.0
					],
					"rounded": 4,
					"background": 1,
					"patching_rect": [
						20.0,
						650.0,
						284.0,
						56.0
					],
					"presentation": 1,
					"presentation_rect": [
						8.0,
						8.0,
						284.0,
						56.0
					]
				}
			},
			{
				"box": {
					"id": "obj-12",
					"maxclass": "panel",
					"numinlets": 1,
					"numoutlets": 0,
					"mode": 0,
					"border": 0,
					"ignoreclick": 1,
					"bgcolor": [
						0.55,
						0.55,
						0.55,
						1.0
					],
					"shape": 1,
					"patching_rect": [
						880.0,
						400.0,
						8.0,
						8.0
					],
					"presentation": 1,
					"presentation_rect": [
						16.0,
						17.0,
						8.0,
						8.0
					]
				}
			},
			{
				"box": {
					"id": "obj-13",
					"maxclass": "newobj",
					"text": "sel ready busy wait error",
					"numinlets": 5,
					"numoutlets": 5,
					"outlettype": [
						"bang",
						"bang",
						"bang",
						"bang",
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						880.0,
						280.0,
						185.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-14",
					"maxclass": "message",
					"text": "bgfillcolor 0.35 0.78 0.42 1.",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						880.0,
						310.0,
						213.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-15",
					"maxclass": "message",
					"text": "bgfillcolor 1.0 0.68 0.2 1.",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						880.0,
						332.0,
						199.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-16",
					"maxclass": "message",
					"text": "bgfillcolor 0.55 0.55 0.55 1.",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						880.0,
						354.0,
						213.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-17",
					"maxclass": "message",
					"text": "bgfillcolor 0.92 0.33 0.3 1.",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						880.0,
						376.0,
						206.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-18",
					"maxclass": "comment",
					"text": "Starting\u2026",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Bold",
					"fontsize": 11.0,
					"textcolor": [
						0.71,
						0.71,
						0.71,
						1.0
					],
					"saved_attribute_attributes": {
						"textcolor": {
							"expression": "themecolor.live_lcd_title"
						}
					},
					"patching_rect": [
						20.0,
						375.0,
						98.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						30.0,
						12.0,
						98.0,
						18.0
					]
				}
			},
			{
				"box": {
					"id": "obj-19",
					"maxclass": "newobj",
					"text": "prepend set",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						790.0,
						280.0,
						87.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-20",
					"maxclass": "comment",
					"text": "turn 0.00 \u00b7 session 0.00 USD",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"textjustification": 2,
					"textcolor": [
						0.71,
						0.71,
						0.71,
						1.0
					],
					"saved_attribute_attributes": {
						"textcolor": {
							"expression": "themecolor.live_lcd_title"
						}
					},
					"patching_rect": [
						20.0,
						430.0,
						156.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						128.0,
						12.0,
						156.0,
						18.0
					]
				}
			},
			{
				"box": {
					"id": "obj-21",
					"maxclass": "newobj",
					"text": "sprintf symout turn %.2f \u00b7 session %.2f USD",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						400.0,
						280.0,
						311.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-22",
					"maxclass": "newobj",
					"text": "prepend set",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						400.0,
						310.0,
						87.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-23",
					"maxclass": "comment",
					"text": "",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"textcolor": [
						0.525,
						0.525,
						0.525,
						1.0
					],
					"saved_attribute_attributes": {
						"textcolor": {
							"expression": "themecolor.live_lcd_control_fg_zombie"
						}
					},
					"patching_rect": [
						20.0,
						400.0,
						268.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						16.0,
						36.0,
						268.0,
						18.0
					]
				}
			},
			{
				"box": {
					"id": "obj-24",
					"maxclass": "newobj",
					"text": "prepend set",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						310.0,
						280.0,
						87.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-25",
					"maxclass": "newobj",
					"text": "pcontrol",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						20.0,
						330.0,
						66.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-26",
					"maxclass": "panel",
					"numinlets": 1,
					"numoutlets": 0,
					"mode": 0,
					"border": 0,
					"ignoreclick": 1,
					"saved_attribute_attributes": {
						"bgfillcolor": {
							"expression": "themecolor.live_control_selection"
						}
					},
					"bgcolor": [
						1.0,
						0.678,
						0.337,
						1.0
					],
					"rounded": 4,
					"background": 1,
					"patching_rect": [
						20.0,
						560.0,
						200.0,
						26.0
					],
					"presentation": 1,
					"presentation_rect": [
						8.0,
						72.0,
						200.0,
						26.0
					]
				}
			},
			{
				"box": {
					"id": "obj-27",
					"maxclass": "textbutton",
					"numinlets": 1,
					"numoutlets": 3,
					"outlettype": [
						"",
						"",
						"int"
					],
					"fontname": "Ableton Sans Bold",
					"fontsize": 11.0,
					"text": "Open chat",
					"rounded": 4.0,
					"bgcolor": [
						0.0,
						0.0,
						0.0,
						0.0
					],
					"legacytextcolor": 1,
					"usebgoncolor": 1,
					"usetextovercolor": 1,
					"textcolor": [
						0.027,
						0.027,
						0.027,
						1.0
					],
					"textovercolor": [
						0.027,
						0.027,
						0.027,
						1.0
					],
					"bgoncolor": [
						0.118,
						0.118,
						0.118,
						1.0
					],
					"textoncolor": [
						1.0,
						0.678,
						0.337,
						1.0
					],
					"saved_attribute_attributes": {
						"textcolor": {
							"expression": "themecolor.live_control_text_selection"
						},
						"textovercolor": {
							"expression": "themecolor.live_control_text_selection"
						},
						"bgoncolor": {
							"expression": "themecolor.live_control_bg"
						},
						"textoncolor": {
							"expression": "themecolor.live_control_selection"
						}
					},
					"patching_rect": [
						20.0,
						480.0,
						100.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						8.0,
						72.0,
						200.0,
						26.0
					]
				}
			},
			{
				"box": {
					"id": "obj-28",
					"maxclass": "message",
					"text": "open",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						20.0,
						510.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-29",
					"maxclass": "panel",
					"numinlets": 1,
					"numoutlets": 0,
					"mode": 0,
					"border": 0,
					"ignoreclick": 1,
					"saved_attribute_attributes": {
						"bgfillcolor": {
							"expression": "themecolor.live_control_bg"
						}
					},
					"bgcolor": [
						0.118,
						0.118,
						0.118,
						1.0
					],
					"rounded": 4,
					"background": 1,
					"patching_rect": [
						240.0,
						560.0,
						80.0,
						26.0
					],
					"presentation": 1,
					"presentation_rect": [
						212.0,
						72.0,
						80.0,
						26.0
					]
				}
			},
			{
				"box": {
					"id": "obj-30",
					"maxclass": "textbutton",
					"numinlets": 1,
					"numoutlets": 3,
					"outlettype": [
						"",
						"",
						"int"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"text": "Stop",
					"rounded": 4.0,
					"bgcolor": [
						0.0,
						0.0,
						0.0,
						0.0
					],
					"legacytextcolor": 1,
					"usebgoncolor": 1,
					"usetextovercolor": 1,
					"textcolor": [
						0.906,
						0.412,
						0.259,
						1.0
					],
					"textovercolor": [
						0.906,
						0.412,
						0.259,
						1.0
					],
					"bgoncolor": [
						0.906,
						0.412,
						0.259,
						1.0
					],
					"textoncolor": [
						0.027,
						0.027,
						0.027,
						1.0
					],
					"saved_attribute_attributes": {
						"textcolor": {
							"expression": "themecolor.live_alert"
						},
						"textovercolor": {
							"expression": "themecolor.live_alert"
						},
						"bgoncolor": {
							"expression": "themecolor.live_alert"
						},
						"textoncolor": {
							"expression": "themecolor.live_control_text_selection"
						}
					},
					"patching_rect": [
						240.0,
						480.0,
						100.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						212.0,
						72.0,
						80.0,
						26.0
					]
				}
			},
			{
				"box": {
					"id": "obj-31",
					"maxclass": "message",
					"text": "abort",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						240.0,
						510.0,
						45.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-32",
					"maxclass": "panel",
					"numinlets": 1,
					"numoutlets": 0,
					"mode": 0,
					"border": 0,
					"ignoreclick": 1,
					"saved_attribute_attributes": {
						"bgfillcolor": {
							"expression": "themecolor.live_control_bg"
						}
					},
					"bgcolor": [
						0.118,
						0.118,
						0.118,
						1.0
					],
					"rounded": 4,
					"background": 1,
					"patching_rect": [
						350.0,
						560.0,
						140.0,
						22.0
					],
					"presentation": 1,
					"presentation_rect": [
						8.0,
						102.0,
						140.0,
						22.0
					]
				}
			},
			{
				"box": {
					"id": "obj-33",
					"maxclass": "textbutton",
					"numinlets": 1,
					"numoutlets": 3,
					"outlettype": [
						"",
						"",
						"int"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"text": "Browser",
					"rounded": 4.0,
					"bgcolor": [
						0.0,
						0.0,
						0.0,
						0.0
					],
					"legacytextcolor": 1,
					"usebgoncolor": 1,
					"usetextovercolor": 1,
					"textcolor": [
						0.71,
						0.71,
						0.71,
						1.0
					],
					"textovercolor": [
						0.71,
						0.71,
						0.71,
						1.0
					],
					"bgoncolor": [
						0.71,
						0.71,
						0.71,
						1.0
					],
					"textoncolor": [
						0.027,
						0.027,
						0.027,
						1.0
					],
					"saved_attribute_attributes": {
						"textcolor": {
							"expression": "themecolor.live_control_fg"
						},
						"textovercolor": {
							"expression": "themecolor.live_control_fg"
						},
						"bgoncolor": {
							"expression": "themecolor.live_control_fg"
						},
						"textoncolor": {
							"expression": "themecolor.live_control_text_selection"
						}
					},
					"patching_rect": [
						350.0,
						480.0,
						100.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						8.0,
						102.0,
						140.0,
						22.0
					]
				}
			},
			{
				"box": {
					"id": "obj-34",
					"maxclass": "message",
					"text": "browser",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						350.0,
						510.0,
						59.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-35",
					"maxclass": "panel",
					"numinlets": 1,
					"numoutlets": 0,
					"mode": 0,
					"border": 0,
					"ignoreclick": 1,
					"saved_attribute_attributes": {
						"bgfillcolor": {
							"expression": "themecolor.live_control_bg"
						}
					},
					"bgcolor": [
						0.118,
						0.118,
						0.118,
						1.0
					],
					"rounded": 4,
					"background": 1,
					"patching_rect": [
						460.0,
						560.0,
						140.0,
						22.0
					],
					"presentation": 1,
					"presentation_rect": [
						152.0,
						102.0,
						140.0,
						22.0
					]
				}
			},
			{
				"box": {
					"id": "obj-36",
					"maxclass": "textbutton",
					"numinlets": 1,
					"numoutlets": 3,
					"outlettype": [
						"",
						"",
						"int"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"text": "New chat",
					"rounded": 4.0,
					"bgcolor": [
						0.0,
						0.0,
						0.0,
						0.0
					],
					"legacytextcolor": 1,
					"usebgoncolor": 1,
					"usetextovercolor": 1,
					"textcolor": [
						0.71,
						0.71,
						0.71,
						1.0
					],
					"textovercolor": [
						0.71,
						0.71,
						0.71,
						1.0
					],
					"bgoncolor": [
						0.71,
						0.71,
						0.71,
						1.0
					],
					"textoncolor": [
						0.027,
						0.027,
						0.027,
						1.0
					],
					"saved_attribute_attributes": {
						"textcolor": {
							"expression": "themecolor.live_control_fg"
						},
						"textovercolor": {
							"expression": "themecolor.live_control_fg"
						},
						"bgoncolor": {
							"expression": "themecolor.live_control_fg"
						},
						"textoncolor": {
							"expression": "themecolor.live_control_text_selection"
						}
					},
					"patching_rect": [
						460.0,
						480.0,
						100.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						152.0,
						102.0,
						140.0,
						22.0
					]
				}
			},
			{
				"box": {
					"id": "obj-37",
					"maxclass": "message",
					"text": "new",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						460.0,
						510.0,
						40.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-38",
					"maxclass": "live.line",
					"numinlets": 1,
					"numoutlets": 0,
					"outlettype": [],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"border": 1.0,
					"justification": 1,
					"orientation": 1,
					"linecolor": [
						0.388,
						0.388,
						0.388,
						1.0
					],
					"saved_attribute_attributes": {
						"linecolor": {
							"expression": "themecolor.live_control_fg_zombie"
						}
					},
					"patching_rect": [
						20.0,
						630.0,
						284.0,
						5.0
					],
					"presentation": 1,
					"presentation_rect": [
						8.0,
						130.0,
						284.0,
						5.0
					]
				}
			},
			{
				"box": {
					"id": "obj-39",
					"maxclass": "comment",
					"text": "Version \u2026",
					"numinlets": 1,
					"numoutlets": 0,
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"textcolor": [
						0.71,
						0.71,
						0.71,
						1.0
					],
					"saved_attribute_attributes": {
						"textcolor": {
							"expression": "themecolor.live_control_fg"
						}
					},
					"patching_rect": [
						20.0,
						455.0,
						214.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						8.0,
						141.0,
						214.0,
						18.0
					]
				}
			},
			{
				"box": {
					"id": "obj-40",
					"maxclass": "newobj",
					"text": "prepend set",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						700.0,
						280.0,
						87.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-41",
					"maxclass": "panel",
					"numinlets": 1,
					"numoutlets": 0,
					"mode": 0,
					"border": 0,
					"ignoreclick": 1,
					"saved_attribute_attributes": {
						"bgfillcolor": {
							"expression": "themecolor.live_control_bg"
						}
					},
					"bgcolor": [
						0.118,
						0.118,
						0.118,
						1.0
					],
					"rounded": 4,
					"background": 1,
					"patching_rect": [
						570.0,
						560.0,
						66.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						226.0,
						140.0,
						66.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-42",
					"maxclass": "textbutton",
					"numinlets": 1,
					"numoutlets": 3,
					"outlettype": [
						"",
						"",
						"int"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"text": "Update",
					"rounded": 4.0,
					"bgcolor": [
						0.0,
						0.0,
						0.0,
						0.0
					],
					"legacytextcolor": 1,
					"usebgoncolor": 1,
					"usetextovercolor": 1,
					"textcolor": [
						0.71,
						0.71,
						0.71,
						1.0
					],
					"textovercolor": [
						0.71,
						0.71,
						0.71,
						1.0
					],
					"bgoncolor": [
						0.71,
						0.71,
						0.71,
						1.0
					],
					"textoncolor": [
						0.027,
						0.027,
						0.027,
						1.0
					],
					"saved_attribute_attributes": {
						"textcolor": {
							"expression": "themecolor.live_control_fg"
						},
						"textovercolor": {
							"expression": "themecolor.live_control_fg"
						},
						"bgoncolor": {
							"expression": "themecolor.live_control_fg"
						},
						"textoncolor": {
							"expression": "themecolor.live_control_text_selection"
						}
					},
					"patching_rect": [
						570.0,
						480.0,
						100.0,
						20.0
					],
					"presentation": 1,
					"presentation_rect": [
						226.0,
						140.0,
						66.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-43",
					"maxclass": "message",
					"text": "update",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						570.0,
						510.0,
						52.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-44",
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
						560.0,
						100.0,
						45.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-45",
					"maxclass": "message",
					"text": "script stop",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						""
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						620.0,
						140.0,
						87.0,
						20.0
					]
				}
			},
			{
				"box": {
					"id": "obj-46",
					"maxclass": "newobj",
					"text": "delay 3000",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [
						"bang"
					],
					"fontname": "Ableton Sans Medium",
					"fontsize": 10.0,
					"patching_rect": [
						560.0,
						60.0,
						80.0,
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
						"obj-3",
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
						"obj-7",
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
						"obj-8",
						5
					],
					"destination": [
						"obj-13",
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
						"obj-12",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-13",
						1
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
						"obj-12",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-13",
						2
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
						"obj-16",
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
						3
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
						"obj-12",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-8",
						6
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
						"obj-18",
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
						"obj-22",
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
						"obj-20",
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
						"obj-23",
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
						"obj-9",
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
						"obj-25",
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
						"obj-3",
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
						"obj-3",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-8",
						3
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
						"obj-40",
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
						"obj-8",
						4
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
						"obj-44",
						1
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
						"obj-3",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-44",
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
						"obj-46",
						0
					],
					"destination": [
						"obj-4",
						0
					]
				}
			}
		],
		"parameters": {},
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
