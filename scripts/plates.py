"""Select the illustration set by episode number, never by user-supplied code."""
import importlib
from functools import lru_cache


def module_name(ep):
    number = int(ep)
    if number in (44, 45):
        return 'acts' + str(number)
    if number == 43:
        return 'acts43'
    if number == 34:
        return 'card34'
    if 35 <= number <= 40:
        return 'family' + str(35 + (number - 35) // 2 * 2)
    return 'acts' + str(1 + (number - 1) // 8 * 8).zfill(2)


@lru_cache(maxsize=8)
def illustrations(ep):
    return importlib.import_module(module_name(ep))


def paint(im, ep, shot, t, u):
    name = shot['opts']['cut']
    group = illustrations(ep)
    if name not in group.CUTS:
        raise ValueError('Unknown insert for episode ' + ep + ' ' + name)
    group.paint(im, shot, t, u)
