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


@_live_class
class DeviceParameter(LiveObject):
    def __init__(self, parent, name, value, low, high, kind="volume"):
        self.canonical_parent = parent
        self.name = name
        self.original_name = name
        self.value = value
        self.min = low
        self.max = high
        self.default_value = value
        self.is_quantized = False
        self.is_enabled = True
        self.kind = kind

    def str_for_value(self, value):
        if self.kind == "volume":
            return "%.1f dB" % round((value - 0.85) * 70.0, 1)
        if self.kind == "pan":
            if abs(value) < 1e-9:
                return "C"
            return "%d%s" % (round(abs(value) * 50), "L" if value < 0 else "R")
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


@_live_class
class Device(LiveObject):
    def __init__(self, track, name, class_name):
        self.canonical_parent = track
        self.name = name
        self.class_name = class_name
        self.class_display_name = name
        self.type = 1
        self.is_active = True
        self.can_have_chains = False
        self.can_have_drum_pads = False
        self.parameters = [DeviceParameter(self, "Device On", 1.0, 0.0, 1.0, "plain")]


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

    def stop(self):
        self.is_triggered = False


@_live_class
class Track(LiveObject):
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
        self.devices = []
        self.clip_slots = [ClipSlot(self) for _ in range(n_slots)]
        self.arrangement_clips = []
        self.take_lanes = []
        self.mixer_device = MixerDevice(self)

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

    def insert_device(self, name, index):
        device = Device(self, name, name.replace(" ", ""))
        self.devices.insert(index, device)
        return device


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


@_live_class
class View(LiveObject):
    def __init__(self, song):
        self.canonical_parent = song
        self.selected_track = None
        self.selected_scene = None
        self.detail_clip = None
        self.highlighted_clip_slot = None
        self.selected_parameter = None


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
        self.scenes = [Scene(self, str(i + 1)) for i in range(n_scenes)]
        self.tracks = [Track(self, "%d-MIDI" % (i + 1), True, n_scenes) for i in range(n_tracks)]
        self.return_tracks = [Track(self, "A-Reverb", False, 0)]
        self.master_track = Track(self, "Master", False, 0)
        self.master_track.can_be_armed = False
        self.view = View(self)
        self.view.selected_track = self.tracks[0] if self.tracks else None
        self.view.selected_scene = self.scenes[0]

    tempo = property(lambda self: self._tempo, lambda self, v: setattr(self, "_tempo", v))
    is_playing = property(lambda self: self._is_playing)

    @property
    def can_undo(self):
        return True

    def _new_track(self, index, midi):
        track = Track(self, "%d-%s" % (len(self.tracks) + 1, "MIDI" if midi else "Audio"), midi, len(self.scenes))
        self.tracks.insert(len(self.tracks) if index == -1 else index, track)
        return track

    def create_midi_track(self, index):
        return self._new_track(index, True)

    def create_audio_track(self, index):
        return self._new_track(index, False)

    def create_return_track(self):
        track = Track(self, "R", False, 0)
        self.return_tracks.append(track)
        return track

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
        source = self.tracks[index]
        copy = Track(self, source.name, source.has_midi_input, len(self.scenes))
        self.tracks.insert(index + 1, copy)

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


@_live_class
class Application(LiveObject):
    def get_major_version(self):
        return 12

    def get_minor_version(self):
        return 4

    def get_bugfix_version(self):
        return 6


def install_stubs():
    live = types.ModuleType("Live")
    app = Application()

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
