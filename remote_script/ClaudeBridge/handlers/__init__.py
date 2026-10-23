from . import automation, batch, browser, clips, core, devices, lom, mixer, notes, probe, scenes, session, tracks


def register(dispatcher, surface, logger):
    for module in (core, probe, lom, session, tracks, scenes, clips, notes, devices, browser, automation, mixer,
                   batch):
        module.register(dispatcher, surface, logger)
