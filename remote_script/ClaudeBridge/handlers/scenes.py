"""scenes.create / set / delete / duplicate / fire"""

from . import common
from .common import has, in_range, invalid, opt, require


def create(song, params):
    index = opt(params, "index", "int", -1)
    count = len(song.scenes)
    if index < -1 or index > count:
        raise invalid("index %d out of range (-1..%d)" % (index, count))
    name = opt(params, "name", "str")  # checked before the scene exists
    song.create_scene(index)
    scene = song.scenes[count if index == -1 else index]
    if name is not None:
        scene.name = name
    return common.scene_summary(scene, song)


def set_scene(song, params):
    scene = common.resolve_scene(song, require(params, "scene", "ref"))
    writes = []
    if has(params, "name"):
        writes.append((scene, "name", require(params, "name", "str")))
    if has(params, "color_index"):
        writes.append((scene, "color_index", in_range("color_index", require(params, "color_index", "int"), 0, 69)))
    if has(params, "tempo"):
        writes.append((scene, "tempo", in_range("tempo", require(params, "tempo", "float"), 20.0, 999.0)))
    if has(params, "tempo_enabled"):
        writes.append((scene, "tempo_enabled", require(params, "tempo_enabled", "bool")))
    common.apply_writes(writes)
    return common.scene_summary(scene, song)


def delete(song, params):
    scene = common.resolve_scene(song, require(params, "scene", "ref"))
    index = common.index_in(song.scenes, scene)
    if len(song.scenes) <= 1:
        raise invalid("the last scene cannot be deleted")
    name = scene.name
    song.delete_scene(index)
    return {"deleted": name, "scenes": len(song.scenes)}


def duplicate(song, params):
    scene = common.resolve_scene(song, require(params, "scene", "ref"))
    index = common.index_in(song.scenes, scene)
    count = len(song.scenes)
    song.duplicate_scene(index)
    if len(song.scenes) != count + 1:
        raise invalid("duplicate_scene did not add a scene")
    return common.scene_summary(song.scenes[index + 1], song)


def fire(song, params):
    scene = common.resolve_scene(song, require(params, "scene", "ref"))
    scene.fire()
    return {"fired": True, "is_playing": bool(song.is_playing)}


def register(dispatcher, surface, logger):
    dispatcher.register("scenes.create", lambda p: create(surface.song(), p))
    dispatcher.register("scenes.set", lambda p: set_scene(surface.song(), p))
    dispatcher.register("scenes.delete", lambda p: delete(surface.song(), p), batchable=False)
    dispatcher.register("scenes.duplicate", lambda p: duplicate(surface.song(), p))
    dispatcher.register("scenes.fire", lambda p: fire(surface.song(), p))
