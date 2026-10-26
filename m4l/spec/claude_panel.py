"""Claude Panel: chat with Claude about the Live set from inside Live (docs/design/phase-5.md 3).

Audio effect for any track; audio passes straight through. node.script runs the bundled agent
(m4l/ClaudePanel/dist/agent.js, installed next to the .amxd). The agent serves the chat UI on a
127.0.0.1 port and sends only `url`, `status` and `cost` messages back to the patch; the chat
itself is a jweb in the [p claude_chat] window (or the default browser via the Browser button).
"""

DEVICE = {"name": "Claude Panel", "dir": "ClaudePanel", "type": "audio_effect", "width": 300}


def chat_window(Patcher):
    child = Patcher(width=520.0, device_width=520.0)
    inlet = child.ui("inlet", pos=(10, 700), size=(30.0, 30.0))
    web = child.ui("jweb", pos=(0, 0), size=(520.0, 680.0), presentation=(0, 0, 520, 680), rendermode=1)
    inlet.to(web)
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
    p.obj("live.thisdevice", pos=(200, 20)).to(p.obj("delay 500", pos=(200, 60))).to(
        p.msg("script start", pos=(200, 100))).to(node)
    node.to(p.obj("print ClaudePanel", pos=(420, 240)), 1, 0)

    # agent -> patch: url (chat window), status line, cost line
    route = node.to(p.obj("route url status cost", pos=(200, 240)))
    chat = p.subpatcher("claude_chat", chat_window(Patcher), pos=(200, 330))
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
