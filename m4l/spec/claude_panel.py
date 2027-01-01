"""Claude Panel: chat with Claude about the Live set from inside Live (docs/design/phase-5.md 3).

Audio effect for any track; audio passes straight through. node.script runs the bundled agent
(m4l/ClaudePanel/dist/agent.js, installed next to the .amxd). The agent serves the chat UI on a
127.0.0.1 port and sends only `url`, `status`, `cost`, `update` and `restart` messages back to the
patch; the chat itself is a jweb in the [p claude_chat] window (or the default browser via the
Browser button).
js/fit.js keeps the jweb as large as that window, so the page reflows when the window is resized.

The Update button (docs/design/panel-update.md) is the only way an update of the checkout starts. It must
stay out of the model's reach: no live.* parameter and no receive object in this patch.
"""

DEVICE = {"name": "Claude Panel", "dir": "ClaudePanel", "type": "audio_effect", "width": 300}


CHAT_W, CHAT_H = 520.0, 680.0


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

    # agent -> patch: url (chat window), status line, cost line, update line, restart
    route = node.to(p.obj("route url status cost update restart", pos=(200, 240)))
    chat = p.subpatcher("claude_chat", chat_window(Patcher, js), pos=(200, 330))
    # the window opens at the jweb size, without toolbars, so its whole content area is the page
    chat.data["patcher"].update(rect=[100.0, 100.0, CHAT_W, CHAT_H], toolbarvisible=0)
    route.to(p.obj("prepend url", pos=(200, 280)), 0, 0).to(chat)
    status = p.comment("starting…", pos=(20, 400), presentation=(8, 4, 284, 18), width=284.0)
    route.to(p.obj("prepend set", pos=(320, 280)), 1, 0).to(status)
    cost = p.comment("turn 0.00  session 0.00 USD", pos=(20, 430), presentation=(8, 24, 284, 18), width=284.0)
    route.to(p.obj("sprintf turn %.2f  session %.2f USD", pos=(440, 280)), 2, 0).to(
        p.obj("prepend set", pos=(440, 310))).to(cost)

    # device view buttons
    pcontrol = p.obj("pcontrol", pos=(20, 330))
    pcontrol.to(chat)
    buttons = [("Open chat", "open", pcontrol), ("Browser", "browser", node), ("New chat", "new", node),
               ("Stop", "abort", node)]
    for i, (label, message, dst) in enumerate(buttons):
        x = 8 + 72 * i
        button = p.ui("textbutton", pos=(20 + 110 * i, 480), size=(66.0, 20.0),
                      presentation=(x, 50, 66, 20), text=label)
        button.to(p.msg(message, pos=(20 + 110 * i, 510))).to(dst)

    # update: its own row, away from the buttons pressed all the time
    update = p.ui("textbutton", pos=(460, 480), size=(66.0, 20.0), presentation=(8, 76, 66, 20), text="Update")
    update.to(p.msg("update", pos=(460, 510))).to(node)
    version = p.comment("version …", pos=(20, 455), presentation=(80, 77, 212, 18), width=212.0)
    route.to(p.obj("prepend set", pos=(680, 280)), 3, 0).to(version)

    # restart after an update: stop the agent, then start it from the new agent.js. The old process has to be
    # gone by then (its shutdown() waits up to 2 s), or `script start` may be ignored.
    again = route.to(p.obj("t b b", pos=(560, 100)), 4, 0)
    again.to(p.msg("script stop", pos=(620, 140)), 1, 0).to(node)
    again.to(p.obj("delay 3000", pos=(560, 60)), 0, 0).to(start)
