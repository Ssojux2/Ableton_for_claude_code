from . import batch, clips, core, lom, notes, probe, scenes, session, tracks


def register(dispatcher, surface, logger):
    for module in (core, probe, lom, session, tracks, scenes, clips, notes, batch):
        module.register(dispatcher, surface, logger)
