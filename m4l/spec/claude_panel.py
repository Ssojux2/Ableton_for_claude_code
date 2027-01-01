"""Claude Panel: chat with Claude about the Live set from inside Live (docs/design/phase-5.md 3).

Audio effect for any track; audio passes straight through. node.script runs the bundled agent
(m4l/ClaudePanel/dist/agent.js, installed next to the .amxd). The agent serves the chat UI on a
127.0.0.1 port and sends only `url`, `state`, `label`, `status`, `cost`, `update` and `restart`
messages back to the patch; the chat itself is a jweb in the [p claude_chat] window (or the default
browser via the Browser button).
js/fit.js keeps the jweb as large as that window, so the page reflows when the window is resized.

The Update button (docs/design/panel-update.md) is the only way an update of the checkout starts. It must
stay out of the model's reach: no live.* parameter and no receive object in this patch.

Device view (300 x 169): a display with the state dot, state label, cost and detail line, two rows of actions,
and a footer with the update line and the Update button. Colours follow Live's theme (maxpat.themed).
"""

from maxpat import themed

DEVICE = {"name": "Claude Panel", "dir": "ClaudePanel", "type": "audio_effect", "width": 300}


CHAT_W, CHAT_H = 520.0, 680.0

ROUTE = "route url status cost update restart state label"

# state id (state.ts) -> colour of the dot. Static: the dot sits on the display, which is dark in every theme.
GREY = (0.55, 0.55, 0.55)
DOT = {"ready": (0.35, 0.78, 0.42), "busy": (1.0, 0.68, 0.2), "wait": GREY, "error": (0.92, 0.33, 0.30)}

BOLD = {"fontname": "Ableton Sans Bold", "fontsize": 11.0}
RIGHT = 2  # textjustification


# button style -> fill, text, fill while pressed, text while pressed (names in maxpat.THEME)
PRIMARY = ("live_control_selection", "live_control_text_selection", "live_control_bg", "live_control_selection")
SECONDARY = ("live_control_bg", "live_control_fg", "live_control_fg", "live_control_text_selection")
STOP = ("live_control_bg", "live_alert", "live_alert", "live_control_text_selection")


def add_button(p, text, message, dst, rect, style, pos, **font):
    """A flat button: textbutton -> message -> dst.

    textbutton always shades an opaque `bgcolor` from a lighter top, and has no attribute against it. Its own fill
    is transparent here and a `panel` of the same size behind it draws the colour. The text colour is the same on
    mouseover, as on Live's own buttons. The fill while pressed is still the textbutton's, so it is shaded."""
    fill, color, pressed_fill, pressed_text = style
    p.panel(fill, pos=(pos[0], pos[1] + 80), presentation=rect, rounded=4, background=1)
    # legacytextcolor: the mode in which the refpage says `textcolor` is the text colour when not pressed
    button = p.ui("textbutton", pos=pos, size=(100.0, 20.0), presentation=rect, text=text, rounded=4.0,
                  bgcolor=[0.0, 0.0, 0.0, 0.0], legacytextcolor=1, usebgoncolor=1, usetextovercolor=1, **font,
                  **themed(textcolor=color, textovercolor=color, bgoncolor=pressed_fill, textoncolor=pressed_text))
    button.to(p.msg(message, pos=(pos[0], pos[1] + 30))).to(dst)


def chat_window(Patcher, js):
    child = Patcher(width=CHAT_W, device_width=CHAT_W)
    inlet = child.ui("inlet", pos=(10, 700), size=(30.0, 30.0))
    web = child.ui("jweb", pos=(0, 0), size=(CHAT_W, CHAT_H), presentation=(0, 0, CHAT_W, CHAT_H), rendermode=1,
                   varname="chat")
    inlet.to(web)
    child.codebox(js["fit.js"], pos=(60, 700), size=(260.0, 60.0))
    return child


def build(p, params, js):
    from maxpat import Patcher

    # audio: straight through
    plugin = p.obj("plugin~", pos=(20, 20))
    plugout = p.obj("plugout~", pos=(20, 80))
    plugin.to(plugout, 0, 0)
    plugin.to(plugout, 1, 1)

    # agent: started once, 500 ms after the device is ready
    node = p.obj("node.script agent.js @watch 0", pos=(200, 200), width=200.0)
    start = p.msg("script start", pos=(200, 100))
    p.obj("live.thisdevice", pos=(200, 20)).to(p.obj("delay 500", pos=(200, 60))).to(start).to(node)
    node.to(p.obj("print ClaudePanel", pos=(420, 240)), 1, 0)

    # agent -> patch: url (chat window), detail line, cost, update line, restart, state dot, state label
    route = node.to(p.obj(ROUTE, pos=(200, 240)))
    chat = p.subpatcher("claude_chat", chat_window(Patcher, js), pos=(200, 330))
    # the window opens at the jweb size, without toolbars, so its whole content area is the page
    chat.data["patcher"].update(rect=[100.0, 100.0, CHAT_W, CHAT_H], toolbarvisible=0)
    route.to(p.obj("prepend url", pos=(200, 280)), 0, 0).to(chat)

    # display. Widths come from the font: "MCP server down" is 88 px, "turn 12.34 · session 123.45 USD" 145 px
    p.panel("live_lcd_bg", pos=(20, 650), presentation=(8, 8, 284, 56), rounded=4, background=1)
    dot = p.panel(GREY, pos=(880, 400), presentation=(16, 17, 8, 8), shape=1)
    select = route.to(p.obj("sel " + " ".join(DOT), pos=(880, 280)), 5, 0)
    for i, rgb in enumerate(DOT.values()):
        select.to(p.msg("bgfillcolor {} {} {} 1.".format(*rgb), pos=(880, 310 + 22 * i)), i, 0).to(dot)
    label = p.comment("Starting…", pos=(20, 375), presentation=(30, 12, 98, 18), width=98.0,
                      **{**BOLD, **themed(textcolor="live_lcd_title")})
    route.to(p.obj("prepend set", pos=(790, 280)), 6, 0).to(label)
    cost = p.comment("turn 0.00 · session 0.00 USD", pos=(20, 430), presentation=(128, 12, 156, 18), width=156.0,
                     textjustification=RIGHT, **themed(textcolor="live_lcd_title"))
    # symout: one symbol. Without it sprintf sends the amounts as numbers, which may drop trailing zeros
    route.to(p.obj("sprintf symout turn %.2f · session %.2f USD", pos=(400, 280)), 2, 0).to(
        p.obj("prepend set", pos=(400, 310))).to(cost)
    detail = p.comment("", pos=(20, 400), presentation=(16, 36, 268, 18), width=268.0,
                       **themed(textcolor="live_lcd_control_fg_zombie"))
    route.to(p.obj("prepend set", pos=(310, 280)), 1, 0).to(detail)

    # actions
    pcontrol = p.obj("pcontrol", pos=(20, 330))
    pcontrol.to(chat)
    add_button(p, "Open chat", "open", pcontrol, (8, 72, 200, 26), PRIMARY, pos=(20, 480), **BOLD)
    add_button(p, "Stop", "abort", node, (212, 72, 80, 26), STOP, pos=(240, 480))
    add_button(p, "Browser", "browser", node, (8, 102, 140, 22), SECONDARY, pos=(350, 480))
    add_button(p, "New chat", "new", node, (152, 102, 140, 22), SECONDARY, pos=(460, 480))

    # footer: the update, below a line and away from the buttons pressed all the time. live.line draws one pixel in
    # the middle of its box (y 132) and is no Live parameter; a 1 px panel is drawn about 4 px tall
    p.ui("live.line", pos=(20, 630), size=(284.0, 5.0), presentation=(8, 130, 284, 5), border=1.0, justification=1,
         orientation=1, **themed(linecolor="live_control_fg_zombie"))
    version = p.comment("Version …", pos=(20, 455), presentation=(8, 141, 214, 18), width=214.0,
                        **themed(textcolor="live_control_fg"))
    route.to(p.obj("prepend set", pos=(700, 280)), 3, 0).to(version)
    add_button(p, "Update", "update", node, (226, 140, 66, 20), SECONDARY, pos=(570, 480))

    # restart after an update: stop the agent, then start it from the new agent.js. The old process has to be
    # gone by then (its shutdown() waits up to 2 s), or `script start` may be ignored.
    again = route.to(p.obj("t b b", pos=(560, 100)), 4, 0)
    again.to(p.msg("script stop", pos=(620, 140)), 1, 0).to(node)
    again.to(p.obj("delay 3000", pos=(560, 60)), 0, 0).to(start)
