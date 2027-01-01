# Ableton for Claude Code

**English** | [한국어](README.ko.md) | [日本語](README.ja.md)

A Claude Code plugin (`ableton-cc`) that lets Claude Code control Ableton Live 12. You describe what you want in plain language, and Claude builds clips, loads devices, sets levels and arranges the song in your Live set.

It uses the official Live API only. It does not automate the UI and it does not edit `.als` files.

This is a personal project. It is not affiliated with Ableton or Anthropic.

## Demo

https://github.com/user-attachments/assets/8f1f248d-1953-4478-8940-0c5f51e7a64c

The video has sound and runs 45 seconds. The music starts at about 0:19, when the loop plays. If no player shows above, download [assets/demo.mp4](assets/demo.mp4), which is the same video.

In the video, Claude Code makes a short house loop in a new Live set:

1. It sets the tempo to 124 BPM.
2. It writes MIDI clips for drums, bass and chords.
3. It loads a drum kit, a bass and an organ from Live's library.
4. It sets levels, a low cut on the chords, and reverb and delay sends.
5. It plays the loop, reads the meters, lowers the chords and measures again.

The waits between steps are cut. The sound is Live's own output, recorded together with the screen. The panel on the left of the video was added afterwards and covers Live's browser.

## What is in the plugin

| Part | What it does |
|---|---|
| Remote Script `ClaudeBridge` | Runs inside Live and receives requests. It accepts connections from 127.0.0.1 only and checks a token. |
| MCP server `ableton` | Connects Claude Code to `ClaudeBridge`. 56 tools. |
| 8 skills | Procedures and music knowledge: beat sketch, mix check, arrangement, composing, sound design, device guides, mixing, setup. |
| 1 agent | `session-auditor` reads the set and reports its state. It only has read tools. |
| 1 hook | Asks you before a tool deletes something or calls the Live API directly. |
| Max for Live devices | `AV Render` and `AV Send` (audio-reactive visuals) and `Claude Panel` (a chat panel inside Live, needs a build). Optional. |

## Requirements

- macOS. Windows is not supported.
- Ableton Live 12 Suite. Developed on 12.4.6 and checked on 12.4.7.
- The User Library in its default place, `~/Music/Ableton/User Library`.
- `uv`. The MCP server is started with it.
- Claude Code. Checked with 2.1.358. Blocking a tool call when the confirmation hook fails needs 2.1.295 or later.
- No Anthropic API key. The plugin runs inside Claude Code and uses your Claude Code login. Only the optional Claude Panel uses an API key of your own.
- `git`, for the recommended install.

## Install

There are four steps. Steps 1, 2 and 4 are done in a terminal or in Claude Code. Step 3 is done by hand in Live.

### Step 1. Add the plugin to Claude Code

Pick one of the two ways. Use only one at a time: both register a marketplace named `ableton-cc`.

**A. Clone the repository (recommended)**

```
git clone https://github.com/Ssojux2/Ableton_for_claude_code.git
claude plugin marketplace add ./Ableton_for_claude_code
claude plugin install ableton-cc@ableton-cc
```

Run the three commands in the same folder. Every command in this README that contains `./Ableton_for_claude_code` is written for that folder. From another folder, write the path to the cloned folder instead. The path must start with `/`, `./`, `../` or `~/`. A bare folder name is not read as a path.

Claude Code reads the plugin from the cloned folder. Do not move or delete the folder after installing.

**B. Install straight from GitHub (quick)**

```
claude plugin marketplace add Ssojux2/Ableton_for_claude_code
claude plugin install ableton-cc@ableton-cc
```

Claude Code copies the plugin into its own cache folder (`~/.claude/plugins/cache/`). If you keep Claude Code's settings somewhere else with `CLAUDE_CONFIG_DIR`, use way A.

How the two ways differ:

| | A. Clone | B. Straight from GitHub |
|---|---|---|
| Where Claude Code reads the plugin from | The folder you cloned | Claude Code's cache folder |
| Remote Script in Live | A symlink to the cloned folder | A copy |
| Getting a new version | `git pull` | Plugin update commands, then run setup again |
| Rebuilding the catalog for your own library | Yes | Not practical |
| Building the Claude Panel | Yes | No |

To try the plugin for one session without installing it, clone the repository and start Claude Code like this.

```
claude --plugin-dir ./Ableton_for_claude_code
```

### Step 2. Install the Remote Script into Live

Start Claude Code in any folder and run this command in the session.

```
/ableton-cc:setup
```

Claude asks for permission to run the install script. The script does the following.

- Puts `ClaudeBridge` in `~/Music/Ableton/User Library/Remote Scripts/`.
- Copies the Max for Live devices to `~/Music/Ableton/User Library/Presets/Audio Effects/Max Audio Effect/`. `Claude Panel` is copied only after you build its agent.
- Creates a token in `~/.config/ableton-cc/token`. The Remote Script and the MCP server both read it.
- Prepares the MCP server's Python environment with `uv`.

If you cloned the repository, you can also run the script yourself.

```
bash ./Ableton_for_claude_code/scripts/install.sh
```

### Step 3. Turn on ClaudeBridge in Live

Do this by hand. Claude cannot do it for you.

1. Restart Live. Live reads the list of Remote Scripts only when it starts.
2. Open Settings > Link, Tempo & MIDI. Under Control Surface choose `ClaudeBridge`. Leave Input and Output on None.
3. Open a set. Use an empty set the first time.

### Step 4. Check the connection

Ask Claude Code something like "Check the Ableton connection". Claude calls the `bridge_status` tool and tells you whether the bridge answers.

If it fails, see [Troubleshooting](#troubleshooting).

## Use

Say what you want in a sentence.

- "Sketch an 8-bar lo-fi beat at 90 BPM."
- "Check the mix."
- "Lay it out in Arrangement: 8 bars of verse, 8 bars of chorus."
- "Put a Rhodes on a new track and add a ii-V-I in C minor."
- "What is in this set?"

You can also call a skill by name.

| Skill | What it does |
|---|---|
| `/ableton-cc:beat-sketch` | Turns a one-line idea into a Session loop |
| `/ableton-cc:mix-check` | Reads the meters during playback and fixes the balance |
| `/ableton-cc:arrange-song` | Places Session clips in Arrangement as a song structure |
| `/ableton-cc:ableton-compose` | How to make chords, drums, bass and melody, with genre templates |
| `/ableton-cc:ableton-sound-design` | How to load instruments and effects and shape the sound |
| `/ableton-cc:ableton-instruments` | Guides for Live's built-in instruments, audio effects and MIDI effects: which parameter does what |
| `/ableton-cc:ableton-mix` | A guide to gain, EQ and compression |
| `/ableton-cc:setup` | Installs the Remote Script and creates the token |

`setup` runs only when you call it.

The agent `ableton-cc:session-auditor` reports the structure, levels and devices of the set. It uses read tools only.

The skills are written in Korean. Claude reads them and normally answers in the language you write in.

### Undo

One write request is one undo step in Live. A `batch` that groups several changes is also one step. `load_browser_item`, `duplicate_track` and `duplicate_scene` make their own step even inside a `batch`. Claude tells you how many times to press Cmd+Z to undo a job.

### What it cannot do

The Live API has no way to do these. Do them in Live yourself.

- Save the set, export audio, freeze tracks, group tracks
- Put a sample on a drum pad
- Record automation, or edit Arrangement clip envelopes. Automation is written to Session clip envelopes only.

## Permissions

A hook asks for confirmation before these 7 tools run.

- 5 tools that delete: `delete_track`, `delete_scene`, `delete_clip`, `delete_device`, `remove_notes`
- 2 tools that call the Live API directly: `lom_set`, `lom_call`

You can let the 16 read tools run without asking. Put this in `~/.claude/settings.json`. If the file already has `permissions`, add the names to its `allow` list.

```json
{
  "permissions": {
    "allow": [
      "mcp__plugin_ableton-cc_ableton__bridge_status",
      "mcp__plugin_ableton-cc_ableton__get_session_overview",
      "mcp__plugin_ableton-cc_ableton__get_session_state",
      "mcp__plugin_ableton-cc_ableton__get_track",
      "mcp__plugin_ableton-cc_ableton__get_clip",
      "mcp__plugin_ableton-cc_ableton__get_notes",
      "mcp__plugin_ableton-cc_ableton__get_device",
      "mcp__plugin_ableton-cc_ableton__get_mixer_snapshot",
      "mcp__plugin_ableton-cc_ableton__get_meters",
      "mcp__plugin_ableton-cc_ableton__get_track_routing",
      "mcp__plugin_ableton-cc_ableton__get_automation",
      "mcp__plugin_ableton-cc_ableton__device_catalog",
      "mcp__plugin_ableton-cc_ableton__browser_search",
      "mcp__plugin_ableton-cc_ableton__lom_get",
      "mcp__plugin_ableton-cc_ableton__lom_describe",
      "mcp__plugin_ableton-cc_ableton__lom_children"
    ]
  }
}
```

Do not allow the whole MCP server. That would let the write tools run without asking as well.

## Use your own library in searches

`browser_search` looks in an index of Live's browser. The one in the repository, `catalog/browser_index.json`, was made from a Live 12.4.17 Suite (8,547 items). It leaves out the User Library and plug-ins, so it does not know yours, and it can list factory content you have not installed.

To make an index of your own library, use install way A. Open Live with ClaudeBridge on, then run this.

```
cd ./Ableton_for_claude_code
uv run --python 3.11 scripts/build_browser_index.py
```

The script only reads Live's browser. It writes `~/.config/ableton-cc/browser_index.json`, outside the repository, and the MCP server uses that file first when it exists.

`catalog/devices.json` lists the parameters of Live's built-in devices. You do not need to rebuild it unless your Live version has different devices.

## Update

**A. Clone**

```
cd ./Ableton_for_claude_code
git pull
```

The change applies from the next Claude Code session. In an open session run `/reload-plugins`. If the Remote Script changed, open a new set in Live. If `remote_script/ClaudeBridge/config.py` changed, restart Live. If you use the Claude Panel, the `Update` button on the device does the same and also rebuilds and installs the panel. Details are in section 4 of `docs/panel-setup.md` (in Korean).

The history of `main` was rewritten on 2027-01-01. In a clone made before that date, `git pull` stops with "divergent branches". In that case run `git fetch origin` and then `git reset --hard origin/main`. Anything you committed or changed locally is lost.

**B. Straight from GitHub**

```
claude plugin marketplace update ableton-cc
claude plugin update ableton-cc@ableton-cc
```

Then run `/ableton-cc:setup` again so the copy of the Remote Script in Live is replaced. This way receives a new version only when the plugin's version number goes up.

## Optional devices

**AV Render and AV Send.** Setup copies them to User Library > Presets > Audio Effects > Max Audio Effect in Live's browser. Put `AV Render` on the Main track and `AV Send` on the tracks you want to see. The steps to check are in `docs/av-setup.md`.

**Claude Panel.** A chat panel inside Live. It is optional. Claude Code outside Live can use all the same tools. The panel needs a build with Node.js, so it works with install way A only. It runs on your own Anthropic API key, and usage is billed to that key. You enter the key with the `API 키` button in the panel's chat window. The key is stored in the macOS Keychain. The steps are in `docs/panel-setup.md`.

If you ran setup with install way B and now want the panel, move to way A in this order.

1. Run `claude plugin uninstall ableton-cc@ableton-cc` and `claude plugin marketplace remove ableton-cc`, then the three commands of way A.
2. Delete the line that starts with `ABLETON_CC_ROOT=` from `~/.config/ableton-cc/env`. Leave the other lines. The panel finds the repository through this line.
3. Delete the copied folder `~/Music/Ableton/User Library/Remote Scripts/ClaudeBridge`.
4. Run the install script from Step 2 (`scripts/install.sh` in the cloned folder).

## Troubleshooting

**The `ableton` tools do not appear in Claude Code.** Run `/mcp` and reconnect `plugin:ableton-cc:ableton`. The first start can be slow because `uv` downloads the dependencies. Check that `uv` is installed with `uv --version`.

**`bridge_status` reports a connection error.** Check these in order.

1. Live is running and a set is open.
2. `ClaudeBridge` is chosen under Control Surface (Step 3).
3. You restarted Live after running setup.
4. The Live log shows that the script started. With install way A:

```
grep -n ClaudeBridge "$(bash ./Ableton_for_claude_code/scripts/live_log.sh)" | tail -5
```

**`ClaudeBridge` is not in the Control Surface list.** Live did not find the Remote Script. Check that `~/Music/Ableton/User Library/Remote Scripts/ClaudeBridge` exists, then restart Live. If your User Library is somewhere else, the install script does not find it. Copying the `remote_script/ClaudeBridge` folder into `Remote Scripts` in your User Library by hand should work, but this was not tested.

**It stopped working after a Live update.** Live keeps its settings per version. Choose `ClaudeBridge` under Control Surface again.

**Setup prints `error: ... already exists and is not a symlink`.** A copy of `ClaudeBridge` from an earlier install is in the way. Remove that folder, or run the script with `--copy`.

**Every tool and skill shows up twice.** This can happen when you open the cloned repository itself as a project while the plugin is installed, because the project loads the same server and skills. Turn the plugin off for that folder.

```
claude plugin disable ableton-cc@ableton-cc --scope local
```

## Uninstall

With install way A, remove the files from Live first, then the plugin.

```
bash ./Ableton_for_claude_code/scripts/install.sh --uninstall
claude plugin uninstall ableton-cc@ableton-cc
claude plugin marketplace remove ableton-cc
```

With install way B, run the last two commands, then delete `~/Music/Ableton/User Library/Remote Scripts/ClaudeBridge` and the devices in `~/Music/Ableton/User Library/Presets/Audio Effects/Max Audio Effect/` by hand.

The token in `~/.config/ableton-cc/` stays. Delete that folder if you no longer need it.

## Not in the plugin

- The Claude Panel agent bundle `m4l/ClaudePanel/dist/agent.js`. You build it yourself.
- The development agents `fable-planner` and `fable-escalation`.
- The model and `permissions` of the project settings. The plugin does not choose a model.
- The rules in `CLAUDE.md`. The main rules reach Claude through the MCP server's instructions.

## What has been checked

- Both install ways were run from this repository in a separate Claude Code configuration (2.1.358): adding the marketplace, installing, starting the MCP server from the installed copy, listing its 56 tools, and running the install script against an empty home folder.
- The tools are covered by offline tests. The author uses them with Live 12.4.6 and 12.4.7, with the repository opened as a project.
- The latest changes to `AV Render` and `AV Send` have not been checked in Live yet.
- Not yet checked in a real session from a plugin install: the setup skill, the confirmation hook's prompt, and the agent. The list is in `docs/design/plugin.md`, section 11.

## Development

Run these in the repository root.

```
claude plugin validate .
(cd mcp_server && uv run pytest)
uv run --python 3.11 python -m unittest discover -s remote_script/tests -v
```

Do not add `--strict` to `claude plugin validate`. It fails on a warning about the root `CLAUDE.md`.

The design documents, setup guides and API notes in `docs/` are in Korean.

## Support

If this plugin is useful to you, you can support its development on [Buy Me a Coffee](https://www.buymeacoffee.com/ssojux2). Scan the QR code or follow the link.

![Buy Me a Coffee QR code](assets/donate-qr.png)

## License

MIT. See `LICENSE`.

## Undecided

- No icon.
- Not listed in a public plugin directory. Only this repository is public.
