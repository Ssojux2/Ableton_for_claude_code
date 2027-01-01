"""Stub `Live` and `_Framework` modules plus a small fake Live set for offline tests.

Class names match Live's (Song, Track, ClipSlot, Clip, ...) because the bridge dispatches on
type(obj).__name__. Like Live's own classes, each reports its class name as module ("Track.Track").
"""

import os
import sys
import types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)


class LiveObject:
    canonical_parent = None


def _live_class(cls):
    cls.__module__ = cls.__name__
    return cls


class MidiNoteSpecification:
    def __init__(self, pitch, start_time, duration, velocity=100.0, mute=False, probability=1.0,
                 velocity_deviation=0.0, release_velocity=64.0):
        self.pitch = pitch
        self.start_time = start_time
        self.duration = duration
        self.velocity = velocity
        self.mute = mute
        self.probability = probability
        self.velocity_deviation = velocity_deviation
        self.release_velocity = release_velocity


@_live_class
class MidiNote:
    FIELDS = ("note_id", "pitch", "start_time", "duration", "velocity", "mute", "probability",
              "velocity_deviation", "release_velocity")

    def __init__(self, **kwargs):
        for field in self.FIELDS:
            setattr(self, field, kwargs[field])

    def copy(self):
        return MidiNote(**{f: getattr(self, f) for f in self.FIELDS})


class LiveEnum(int):
    """Like Boost.Python enums: an int subclass with a `name`."""

    def __new__(cls, value, name):
        obj = int.__new__(cls, value)
        obj.name = name
        return obj


DEVICE_TYPES = {"instrument": LiveEnum(1, "instrument"), "audio_effect": LiveEnum(2, "audio_effect"),
                "midi_effect": LiveEnum(4, "midi_effect")}
INSTRUMENTS = ("Operator", "Electric", "Simpler", "Drum Rack", "Instrument Rack", "Wavetable", "Drift",
               "Analog", "Sampler")
MIDI_EFFECTS = ("Arpeggiator", "Chord", "MIDI Effect Rack", "Scale", "Velocity")
RACK_CLASSES = {"Drum Rack": "DrumGroupDevice", "Instrument Rack": "InstrumentGroupDevice",
                "MIDI Effect Rack": "MidiEffectGroupDevice"}


SYNC_RATES = ["8", "6", "4", "3", "2", "1.5", "1", "3/4", "1/2", "3/8", "1/3", "5/16", "1/4", "3/16",
              "1/6", "1/8", "1/12", "1/16", "1/24", "1/32", "1/48", "1/64"]


@_live_class
class DeviceParameter(LiveObject):
    def __init__(self, parent, name, value, low, high, kind="volume", items=None):
        self.canonical_parent = parent
        self.name = name
        self.original_name = name
        self.value = value
        self.min = low
        self.max = high
        self.default_value = value
        self.is_quantized = items is not None
        self.value_items = list(items or [])
        self.is_enabled = True
        self.kind = kind
        self.state = LiveEnum(0, "enabled")
        self.automation_state = LiveEnum(0, "none")

    def str_for_value(self, value):
        if self.is_quantized and self.value_items:
            return self.value_items[int(round(value - self.min))]
        if self.kind == "volume":
            return "%.1f dB" % (round((value - 0.85) * 70.0, 1) + 0.0)
        if self.kind == "pan":
            if abs(value) < 1e-9:
                return "C"
            return "%d%s" % (round(abs(value) * 50), "L" if value < 0 else "R")
        if self.kind == "hz":
            return "%.0f Hz" % (20 + value * 980)
        if self.kind == "percent":
            return "%.0f %%" % (value * 100)
        if self.kind == "label":
            return "Off" if value < 0.5 else "Fast"
        if self.kind == "rate":  # quantized with no value_items, like Auto Filter's LFO Rate
            return SYNC_RATES[int(round(value - self.min))]
        return "%.2f" % value

    @property
    def display_value(self):
        return float(self.str_for_value(self.value).split()[0]) if self.kind == "volume" else self.value


@_live_class
class MixerDevice(LiveObject):
    def __init__(self, track):
        self.canonical_parent = track
        self.volume = DeviceParameter(self, "Track Volume", 0.85, 0.0, 1.0, "volume")
        self.panning = DeviceParameter(self, "Track Panning", 0.0, -1.0, 1.0, "pan")
        self.sends = []
        self.crossfade_assign = 1


def device_type(name):
    base = name
    if base in INSTRUMENTS:
        return DEVICE_TYPES["instrument"]
    if base in MIDI_EFFECTS:
        return DEVICE_TYPES["midi_effect"]
    return DEVICE_TYPES["audio_effect"]


@_live_class
class Device(LiveObject):
    def __init__(self, track, name, class_name, rich=False, kind=None):
        self.canonical_parent = track
        self.name = name
        self.class_name = class_name
        self.class_display_name = name
        self.type = device_type(kind or name)
        self.is_active = True
        self.can_have_chains = False
        self.can_have_drum_pads = False
        self.parameters = [DeviceParameter(self, "Device On", 1.0, 0.0, 1.0, "plain")]
        if rich:
            gain = DeviceParameter(self, "Volume", 0.85, 0.0, 1.0, "volume")
            gain.original_name = "Gain"
            self.parameters += [
                DeviceParameter(self, "Frequency", 0.5, 0.0, 1.0, "hz"),
                DeviceParameter(self, "Filter Type", 0.0, 0.0, 2.0, items=["Lowpass", "Highpass", "Bandpass"]),
                gain,
                DeviceParameter(self, "Dry/Wet", 1.0, 0.0, 1.0, "percent"),
            ]


@_live_class
class ChainMixerDevice(LiveObject):
    def __init__(self, chain):
        self.canonical_parent = chain
        self.volume = DeviceParameter(self, "Chain Volume", 0.85, 0.0, 1.0, "volume")
        self.panning = DeviceParameter(self, "Chain Pan", 0.0, -1.0, 1.0, "pan")
        self.sends = []
        self.chain_activator = DeviceParameter(self, "Chain Activator", 1.0, 0.0, 1.0, "plain")


class _DeviceContainer:
    def insert_device(self, name, index):
        if name.startswith("No Such"):
            raise RuntimeError("Unknown device: '%s'" % name)
        device = make_device(self, name)
        self.devices.insert(index, device)
        return device

    def delete_device(self, index):
        del self.devices[index]


@_live_class
class Chain(LiveObject, _DeviceContainer):
    def __init__(self, rack, name="Chain"):
        self.canonical_parent = rack
        self.name = name
        self.mute = False
        self.solo = False
        self.color_index = 0
        self.is_auto_colored = True
        self.devices = []
        self.mixer_device = ChainMixerDevice(self)


@_live_class
class DrumChain(Chain):
    def __init__(self, rack, name="Chain", note=36):
        Chain.__init__(self, rack, name)
        self.in_note = note
        self.out_note = 60
        self.choke_group = 0


@_live_class
class DrumPad(LiveObject):
    def __init__(self, rack, note):
        self.canonical_parent = rack
        self.note = note
        self.name = "Empty"
        self.mute = False
        self.solo = False
        self.chains = []


@_live_class
class RackDevice(Device):
    def __init__(self, parent, name, class_name, drums=False):
        Device.__init__(self, parent, name, class_name, kind=name)
        self.can_have_chains = True
        self.can_have_drum_pads = drums
        self.chains = []
        self.return_chains = []
        self.drum_pads = [DrumPad(self, note) for note in range(128)] if drums else []
        self.parameters += [DeviceParameter(self, "Macro %d" % (i + 1), 0.0, 0.0, 127.0, "plain")
                            for i in range(8)]

    def insert_chain(self, index):
        chain = (DrumChain if self.can_have_drum_pads else Chain)(self)
        self.chains.insert(index, chain)
        return chain

    def add_pad_chain(self, note, name):
        """Test helper: what loading a kit does to one pad."""
        pad = self.drum_pads[note]
        pad.name = name
        chain = DrumChain(pad, name, note)
        pad.chains.append(chain)
        return pad


class Sample:
    def __init__(self, path):
        self.file_path = path
        self.length = 44100


@_live_class
class SimplerDevice(Device):
    def __init__(self, parent, name="Simpler"):
        Device.__init__(self, parent, name, "OriginalSimpler", rich=True, kind="Simpler")
        self.sample = None
        self.playback_mode = LiveEnum(0, "classic")

    def replace_sample(self, path):
        self.sample = Sample(path)


@_live_class
class PluginDevice(Device):
    def __init__(self, parent, name):
        Device.__init__(self, parent, name, "PluginDevice", kind="Operator")


def make_device(parent, name, display_name=None):
    """What Track/Chain.insert_device builds for `name` (also used by Browser.load_item)."""
    label = display_name or name
    if "Rack" in name:
        rack_class = RACK_CLASSES.get(name, "AudioEffectGroupDevice")
        return RackDevice(parent, label, rack_class, drums=(name == "Drum Rack"))
    if name == "Simpler":
        return SimplerDevice(parent, label)
    if name.startswith("Plugin"):
        return PluginDevice(parent, label)
    device = Device(parent, label, name.replace(" ", ""), rich=True, kind=name)
    return device


@_live_class
class Clip(LiveObject):
    def __init__(self, parent, length, arrangement=False, start_time=0.0):
        self.canonical_parent = parent
        self.name = ""
        self.length = length
        self.is_midi_clip = True
        self.is_audio_clip = False
        self.is_arrangement_clip = arrangement
        self.start_time = start_time
        self.looping = True
        self._loop = [0.0, length]
        self._markers = [0.0, length]
        self.muted = False
        self.color_index = 0
        self.is_playing = False
        self.is_triggered = False
        self.signature_numerator = 4
        self.signature_denominator = 4
        self._notes = {}
        self._next_id = 1
        self.envelopes = {}
        self.envelope_log = []

    @property
    def end_time(self):
        return self.start_time + self.length

    def _set_pair(self, pair, index, value):
        new = list(pair)
        new[index] = value
        if new[1] <= new[0]:
            raise RuntimeError("Invalid loop/marker: end must be after start")
        pair[index] = value

    loop_start = property(lambda self: self._loop[0], lambda self, v: self._set_pair(self._loop, 0, v))
    loop_end = property(lambda self: self._loop[1], lambda self, v: self._set_pair(self._loop, 1, v))
    start_marker = property(lambda self: self._markers[0], lambda self, v: self._set_pair(self._markers, 0, v))
    end_marker = property(lambda self: self._markers[1], lambda self, v: self._set_pair(self._markers, 1, v))

    def add_new_notes(self, specs):
        ids = []
        for spec in specs:
            note_id = self._next_id
            self._next_id += 1
            self._notes[note_id] = MidiNote(
                note_id=note_id, pitch=spec.pitch, start_time=spec.start_time, duration=spec.duration,
                velocity=spec.velocity, mute=spec.mute, probability=spec.probability,
                velocity_deviation=spec.velocity_deviation, release_velocity=spec.release_velocity)
            ids.append(note_id)
        return ids

    def get_all_notes_extended(self):
        return [n.copy() for n in self._notes.values()]

    def get_notes_extended(self, pitch_from, pitch_span, start, length):
        return [n.copy() for n in self._notes.values()
                if pitch_from <= n.pitch < pitch_from + pitch_span and start <= n.start_time < start + length]

    def get_notes_by_id(self, ids):
        return [self._notes[i].copy() for i in ids if i in self._notes]

    def apply_note_modifications(self, notes):
        for note in notes:
            self._notes[note.note_id] = note.copy()

    def remove_notes_by_id(self, ids):
        for i in ids:
            self._notes.pop(i, None)

    def remove_notes_extended(self, pitch_from, pitch_span, start, length):
        for note in self.get_notes_extended(pitch_from, pitch_span, start, length):
            self._notes.pop(note.note_id, None)

    def fire(self):
        self.is_triggered = True

    def stop(self):
        self.is_triggered = False

    # ---- envelopes: keyed by parameter identity; params must belong to the clip's track ----

    def _track(self):
        parent = self.canonical_parent
        return parent.canonical_parent if type(parent).__name__ == "ClipSlot" else parent

    def _check_param(self, param):
        node = param
        for _ in range(12):
            node = getattr(node, "canonical_parent", None)
            if node is None or type(node).__name__ == "Track":
                break
        if node is not self._track():
            raise RuntimeError("Invalid parameter")

    def automation_envelope(self, param):
        self._check_param(param)
        return self.envelopes.get(id(param))

    def create_automation_envelope(self, param):
        self._check_param(param)
        if id(param) in self.envelopes:
            raise RuntimeError("Envelope already exists")
        env = AutomationEnvelope(param)
        self.envelopes[id(param)] = env
        return env

    def clear_envelope(self, param):
        self.envelope_log.append("clear")
        self.envelopes.pop(id(param), None)

    def clear_all_envelopes(self):
        self.envelope_log.append("clear_all")
        self.envelopes.clear()


@_live_class
class AutomationEnvelope:
    def __init__(self, param):
        self.param = param
        self.initial = param.value  # Live reads t=0 as the value at creation time
        self.steps = []  # (start, duration, value), later steps cover earlier ones

    def insert_step(self, time, duration, value):
        self.steps.append((time, duration, value))

    def value_at_time(self, time):
        if time <= 1e-9:
            return self.initial
        for start, duration, value in reversed(self.steps):
            if start - 1e-9 <= time < start + duration - 1e-9:
                return value
        return self.param.value


@_live_class
class ClipSlot(LiveObject):
    def __init__(self, track):
        self.canonical_parent = track
        self.clip = None
        self.is_playing = False
        self.is_triggered = False
        self.is_group_slot = False
        self.has_stop_button = True

    @property
    def has_clip(self):
        return self.clip is not None

    def create_clip(self, length):
        if self.clip is not None:
            raise RuntimeError("slot not empty")
        self.clip = Clip(self, length)
        return self.clip

    def delete_clip(self):
        self.clip = None

    def fire(self):
        self.is_triggered = True
        self.canonical_parent.back_to_arranger = True

    def stop(self):
        self.is_triggered = False


@_live_class
class RoutingType:
    def __init__(self, display_name, identifier, channels=()):
        self.display_name = display_name
        self.identifier = identifier
        self.channels = [RoutingChannel(c, "%s/%s" % (identifier, i)) for i, c in enumerate(channels)]


@_live_class
class RoutingChannel:
    def __init__(self, display_name, identifier):
        self.display_name = display_name
        self.identifier = identifier


def _routing_types(kind, midi):
    if kind == "input":
        if midi:
            return [RoutingType("All Ins", 1, ["All Channels", "Ch. 1", "Ch. 2"]),
                    RoutingType("Computer Keyboard", 2, ["All Channels"]), RoutingType("No Input", 3)]
        return [RoutingType("Ext. In", 11, ["1", "2", "1/2"]), RoutingType("Resampling", 12, ["Post Mixer"]),
                RoutingType("No Input", 13)]
    return [RoutingType("Master", 21, ["Track In"]), RoutingType("Sends Only", 22)]


def _track_prop(name):
    """Track property that raises RuntimeError (not AttributeError) on tracks that lack it, like Live."""
    key = "_" + name

    def read(self):
        if name in self.unsupported:
            raise RuntimeError("this track has no '%s' state" % name)
        return getattr(self, key)

    def write(self, value):
        if name in self.unsupported:
            raise RuntimeError("this track has no '%s' state" % name)
        setattr(self, key, value)

    return property(read, write)


# Which properties raise on which track is taken from a report of Live's behaviour, not measured here.
RETURN_UNSUPPORTED = ("arm", "playing_slot_index", "fired_slot_index")
MASTER_UNSUPPORTED = RETURN_UNSUPPORTED + ("mute", "solo")


@_live_class
class Track(LiveObject, _DeviceContainer):
    unsupported = ()
    mute = _track_prop("mute")
    solo = _track_prop("solo")
    arm = _track_prop("arm")
    playing_slot_index = _track_prop("playing_slot_index")
    fired_slot_index = _track_prop("fired_slot_index")

    def __init__(self, song, name, midi=True, n_slots=8):
        self.canonical_parent = song
        self.name = name
        self.color_index = 0
        self.color = 0x1E90FF
        self.mute = False
        self.solo = False
        self.arm = False
        self.can_be_armed = True
        self.is_foldable = False
        self.is_grouped = False
        self.group_track = None
        self.has_midi_input = midi
        self.has_audio_input = not midi
        self.playing_slot_index = -1
        self.fired_slot_index = -1
        self.back_to_arranger = False
        self.view = TrackView(self)
        self.devices = []
        self.clip_slots = [ClipSlot(self) for _ in range(n_slots)]
        self.arrangement_clips = []
        self.take_lanes = []
        self.mixer_device = MixerDevice(self)
        self.has_audio_output = True
        self.output_meter_left = 0.0
        self.output_meter_right = 0.0
        self.output_meter_level = 0.0
        self.no_input = False       # master: input routing raises
        self.no_monitoring = False  # return/master: monitoring raises
        self._monitoring = 1
        self._routing = {}
        for side in ("input", "output"):
            types = _routing_types(side, midi)
            self._routing[side] = {"types": types, "type": types[0], "channel": (types[0].channels or [None])[0]}

    def _side(self, side):
        if side == "input" and self.no_input:
            raise RuntimeError("Master track has no input routing")
        return self._routing[side]

    def _set_type(self, side, value):
        state = self._side(side)
        state["type"] = value
        state["channel"] = (value.channels or [None])[0]

    def _set_channel(self, side, value):
        self._side(side)["channel"] = value

    input_routing_type = property(lambda self: self._side("input")["type"],
                                  lambda self, v: self._set_type("input", v))
    output_routing_type = property(lambda self: self._side("output")["type"],
                                   lambda self, v: self._set_type("output", v))
    input_routing_channel = property(lambda self: self._side("input")["channel"],
                                     lambda self, v: self._set_channel("input", v))
    output_routing_channel = property(lambda self: self._side("output")["channel"],
                                      lambda self, v: self._set_channel("output", v))
    available_input_routing_types = property(lambda self: list(self._side("input")["types"]))
    available_output_routing_types = property(lambda self: list(self._side("output")["types"]))
    available_input_routing_channels = property(lambda self: list(self._side("input")["type"].channels))
    available_output_routing_channels = property(lambda self: list(self._side("output")["type"].channels))

    def _get_monitoring(self):
        if self.no_monitoring:
            raise RuntimeError("no monitoring on this track")
        return self._monitoring

    def _set_monitoring(self, value):
        self._get_monitoring()
        self._monitoring = value

    current_monitoring_state = property(_get_monitoring, _set_monitoring)

    def create_midi_clip(self, start, length):
        clip = Clip(self, length, arrangement=True, start_time=start)
        self.arrangement_clips.append(clip)
        return clip

    def delete_clip(self, clip):
        self.arrangement_clips.remove(clip)

    def duplicate_clip_to_arrangement(self, clip, start):
        copy = Clip(self, clip.length, arrangement=True, start_time=start)
        copy.name = clip.name
        self.arrangement_clips.append(copy)
        return copy



@_live_class
class Scene(LiveObject):
    def __init__(self, song, name):
        self.canonical_parent = song
        self.name = name
        self.color_index = 0
        self.tempo = 120.0
        self.tempo_enabled = False
        self.time_signature_numerator = 4
        self.time_signature_denominator = 4
        self.time_signature_enabled = False
        self.is_triggered = False
        self.fired = False

    @property
    def is_empty(self):
        song = self.canonical_parent
        index = song.scenes.index(self)
        return not any(t.clip_slots[index].has_clip for t in song.tracks if index < len(t.clip_slots))

    def fire(self):
        self.fired = True
        for track in self.canonical_parent.tracks:  # also tracks whose slot is empty
            track.back_to_arranger = True


@_live_class
class View(LiveObject):
    def __init__(self, song):
        self.canonical_parent = song
        self.selected_track = None
        self.selected_scene = None
        self.detail_clip = None
        self.highlighted_clip_slot = None
        self.selected_parameter = None

    def select_device(self, device):
        device.canonical_parent.view.selected_device = device


def _view_class(cls):
    """Live has several classes named "View" (Application.View, Track.View, ...)."""
    cls.__name__ = cls.__qualname__ = "View"
    return _live_class(cls)


@_view_class
class ApplicationView(LiveObject):
    def __init__(self, app):
        self.canonical_parent = app
        self.focused_document_view = "Session"
        self.browse_mode = False

    def focus_view(self, name):
        if name not in ("Session", "Arranger"):
            raise RuntimeError("Unknown view name: %s" % name)
        self.focused_document_view = name

    def show_view(self, name):
        pass

    def hide_view(self, name):
        pass

    def is_view_visible(self, name, main_window_only=True):
        return name == self.focused_document_view

    def available_main_views(self):
        return ["Browser", "Arranger", "Session", "Detail", "Detail/Clip", "Detail/DeviceChain"]

    def scroll_view(self, direction, name, modifier):
        pass

    def zoom_view(self, direction, name, modifier):
        pass

    def toggle_browse(self):
        pass


@_view_class
class TrackView(LiveObject):
    def __init__(self, track):
        self.canonical_parent = track
        self.is_collapsed = False
        self.selected_device = None


@_live_class
class Song(LiveObject):
    def __init__(self, n_tracks=2, n_scenes=8):
        self._tempo = 120.0
        self.signature_numerator = 4
        self.signature_denominator = 4
        self._is_playing = False
        self.current_song_time = 0.0
        self.loop = False
        self.loop_start = 0.0
        self.loop_length = 16.0
        self.metronome = False
        self.record_mode = False
        self.session_record = False
        self.root_note = 0
        self.scale_name = "Major"
        self.scale_mode = True
        self.can_redo = False
        self.undo_calls = 0
        self.undo_log = []  # "begin" / "end" calls, for undo bracketing tests
        self.move_log = []
        self.scenes = [Scene(self, str(i + 1)) for i in range(n_scenes)]
        self.tracks = [Track(self, "%d-MIDI" % (i + 1), True, n_scenes) for i in range(n_tracks)]
        self.return_tracks = []
        self.master_track = Track(self, "Master", False, 0)
        self.master_track.can_be_armed = False
        self.master_track.no_input = True
        self.master_track.no_monitoring = True
        self.master_track.unsupported = MASTER_UNSUPPORTED
        self.create_return_track().name = "A-Reverb"
        self.view = View(self)
        self.view.selected_track = self.tracks[0] if self.tracks else None
        self.view.selected_scene = self.scenes[0]

    tempo = property(lambda self: self._tempo, lambda self, v: setattr(self, "_tempo", v))
    is_playing = property(lambda self: self._is_playing)

    @property
    def back_to_arranger(self):
        return any(t.back_to_arranger for t in self.tracks)

    @back_to_arranger.setter
    def back_to_arranger(self, value):
        if not value:  # like Live: writing True does nothing
            for track in self.tracks:
                track.back_to_arranger = False

    @property
    def can_undo(self):
        return True

    def _new_track(self, index, midi):
        track = Track(self, "%d-%s" % (len(self.tracks) + 1, "MIDI" if midi else "Audio"), midi, len(self.scenes))
        for n in range(len(self.return_tracks)):
            track.mixer_device.sends.append(DeviceParameter(track.mixer_device, "%s-Send" % chr(65 + n), 0.0, 0.0, 1.0))
        self.tracks.insert(len(self.tracks) if index == -1 else index, track)
        return track

    def create_midi_track(self, index):
        return self._new_track(index, True)

    def create_audio_track(self, index):
        return self._new_track(index, False)

    def create_return_track(self):
        track = Track(self, "R", False, 0)
        track.no_monitoring = True
        track.can_be_armed = False
        track.unsupported = RETURN_UNSUPPORTED
        self.return_tracks.append(track)
        for t in self.tracks + self.return_tracks:  # like Live: every track gets a send per return
            while len(t.mixer_device.sends) < len(self.return_tracks):
                n = len(t.mixer_device.sends)
                t.mixer_device.sends.append(DeviceParameter(t.mixer_device, "%s-Send" % chr(65 + n), 0.0, 0.0, 1.0))
        return track

    def move_device(self, device, target, index):
        self.move_log.append((device.name, index))
        device.canonical_parent.devices.remove(device)
        target.devices.insert(min(index, len(target.devices)), device)
        device.canonical_parent = target
        return index

    def create_scene(self, index):
        scene = Scene(self, "")
        self.scenes.insert(len(self.scenes) if index == -1 else index, scene)
        for track in self.tracks:
            track.clip_slots.insert(len(track.clip_slots) if index == -1 else index, ClipSlot(track))
        return scene

    def delete_track(self, index):
        del self.tracks[index]

    def delete_return_track(self, index):
        del self.return_tracks[index]

    def delete_scene(self, index):
        del self.scenes[index]
        for track in self.tracks:
            del track.clip_slots[index]

    def duplicate_track(self, index):
        """A group is copied with its children, and the copy goes after the original's last child."""
        source = self.tracks[index]
        originals = [source] + [t for t in self.tracks if t.group_track is source]
        copies = []
        for original in originals:
            copy = Track(self, original.name, original.has_midi_input, len(self.scenes))
            copy.is_foldable = original.is_foldable
            if original is not source:
                copy.is_grouped, copy.group_track = True, copies[0]
            copies.append(copy)
        self.tracks[index + len(originals):index + len(originals)] = copies

    def duplicate_scene(self, index):
        copy = Scene(self, self.scenes[index].name)
        self.scenes.insert(index + 1, copy)
        for track in self.tracks:
            track.clip_slots.insert(index + 1, ClipSlot(track))

    def start_playing(self):
        self._is_playing = True

    def stop_playing(self):
        self._is_playing = False

    def continue_playing(self):
        self._is_playing = True

    def stop_all_clips(self):
        pass

    def tap_tempo(self):
        pass

    def begin_undo_step(self):
        self.undo_log.append("begin")

    def end_undo_step(self):
        self.undo_log.append("end")

    def undo(self):
        self.undo_calls += 1

    def redo(self):
        pass


class ControlSurfaceProxy:
    """Stands in for the Python control surfaces Live lists under live_app control_surfaces."""

    def __init__(self):
        self.canonical_parent = None
        self.tick_count = 0


@_live_class
class Application(LiveObject):
    def __init__(self):
        self.control_surfaces = [ControlSurfaceProxy()]
        self.view = ApplicationView(self)

    def get_major_version(self):
        return 12

    def get_minor_version(self):
        return 4

    def get_bugfix_version(self):
        return 6


@_live_class
class BrowserItem:
    def __init__(self, name, uri, children=(), is_device=False, is_folder=False, is_loadable=True, makes=None):
        self.name = name
        self.uri = uri
        self._children = list(children)
        self.is_device = is_device
        self.is_folder = is_folder
        self.is_loadable = is_loadable
        self.makes = makes  # device name load_item builds
        self.children_reads = 0

    @property
    def children(self):
        self.children_reads += 1
        return list(self._children)


def _folder(name, children=()):
    return BrowserItem(name, "folder:" + name, children, is_folder=True, is_loadable=False)


@_live_class
class Browser:
    """Tree used by the browser tests; load_item puts a device on song.view.selected_track.

    replace_instrument=True mimics Live replacing a track's instrument; False appends (both are
    tested because which one Live does is unverified, docs/design/phase-3.md 4 (a)).
    """

    def __init__(self, song, replace_instrument=False):
        self.song = song
        self.replace_instrument = replace_instrument
        self.loads = []          # (item name, selected track name at load time)
        self.fail_next = False   # raise from load_item once
        self.ignore_loads = False
        self.audio_effects = _folder("Audio Effects", [
            BrowserItem("Utility", "query:AudioFx#Utility", is_device=True, makes="Utility"),
            BrowserItem("Reverb", "query:AudioFx#Reverb", is_device=True, makes="Reverb", children=[
                BrowserItem("Hall.adv", "query:AudioFx#Reverb:FileId_1", makes="Reverb")]),
        ])
        self.instruments = _folder("Instruments", [
            BrowserItem("Electric", "query:Synths#Electric", is_device=True, makes="Electric"),
            BrowserItem("Operator", "query:Synths#Operator", is_device=True, makes="Operator"),
        ])
        self.drums = _folder("Drums", [
            BrowserItem("Drum Rack", "query:Drums#Drum%20Rack", is_device=True, makes="Drum Rack", children=[
                BrowserItem("Kit-Core 808.adg", "query:Drums#FileId_808", makes="Drum Rack")]),
        ])
        for root in ("midi_effects", "max_for_live", "plugins", "sounds", "samples", "packs", "user_library"):
            setattr(self, root, _folder(root))
        self.user_folders = []

    def load_item(self, item):
        track = self.song.view.selected_track
        self.loads.append((item.name, track.name))
        if self.fail_next:
            self.fail_next = False
            raise RuntimeError("load failed")
        if self.ignore_loads:
            return
        label = item.name.rsplit(".", 1)[0] if "." in item.name else item.name
        device = make_device(track, item.makes, label)
        if item.name.endswith(".adg"):
            device.add_pad_chain(36, "Kick 808")
        if self.replace_instrument and device.type == DEVICE_TYPES["instrument"]:
            for index, old in enumerate(track.devices):
                if old.type == DEVICE_TYPES["instrument"]:
                    track.devices[index] = device
                    return
        track.devices.append(device)


def install_browser(song, replace_instrument=False):
    """Give the fake Application a fresh browser bound to `song`."""
    APP.browser = Browser(song, replace_instrument)
    return APP.browser


APP = Application()
APP.browser = None


def install_stubs():
    live = types.ModuleType("Live")
    app = APP

    class CapSong:  # what probe.capabilities introspects
        def begin_undo_step(self):
            pass

        def end_undo_step(self):
            pass

        root_note = property(lambda self: 0)

    live.Application = types.SimpleNamespace(
        get_application=lambda: app,
        Application=type("Application", (), {"browser": property(lambda self: None)}),
    )
    live.Song = types.SimpleNamespace(Song=CapSong)
    live.Track = types.SimpleNamespace(Track=type("Track", (), {"insert_device": lambda self, n, i: None}))
    live.Clip = types.SimpleNamespace(MidiNoteSpecification=MidiNoteSpecification)
    sys.modules["Live"] = live

    framework = types.ModuleType("_Framework")
    cs_module = types.ModuleType("_Framework.ControlSurface")

    class ControlSurface:
        def __init__(self, c_instance):
            self._c_instance = c_instance
            self._song = Song()

        def log_message(self, *message):
            self._c_instance.log_message(" ".join(str(m) for m in message))

        def song(self):
            return self._song

        def update_display(self):
            pass

        def disconnect(self):
            pass

    cs_module.ControlSurface = ControlSurface
    framework.ControlSurface = cs_module
    sys.modules["_Framework"] = framework
    sys.modules["_Framework.ControlSurface"] = cs_module


class FakeCInstance:
    def __init__(self):
        self.lines = []

    def log_message(self, line):
        self.lines.append(line)


install_stubs()
