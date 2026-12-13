#!/usr/bin/env python3
"""Deterministické dlaždicovatelné PBR textury (basecolor, normal, roughness) – originální, CC0."""
from pathlib import Path

import numpy as np
from PIL import Image

OUT = Path(__file__).resolve().parents[2] / "Assets/StranciceLife/Textures"
S = 512


def noise(rng, octaves=(4, 8, 16, 64), weights=(.4, .3, .2, .1)):
    """Periodický šum složený v kmitočtové oblasti, tedy bezešvý."""
    fx = np.fft.fftfreq(S) * S
    radius = np.hypot(*np.meshgrid(fx, fx))
    total = np.zeros((S, S))
    for freq, weight in zip(octaves, weights):
        spectrum = np.fft.fft2(rng.standard_normal((S, S))) * np.exp(-((radius - freq) / (freq * .5)) ** 2)
        layer = np.fft.ifft2(spectrum).real
        total += weight * layer / (layer.std() + 1e-9)
    return np.clip(.5 + total * .25, 0, 1)


def grid(cols, rows, gap, offset=0.0):
    """Maska spár a index dlaždice pro pravidelnou nebo vazbenou mřížku."""
    y, x = np.mgrid[0:S, 0:S] / S
    row = np.floor(y * rows)
    u = x * cols + offset * (row % 2)
    col = np.floor(u) % cols
    du, dv = u % 1, (y * rows) % 1
    joint = (du < gap * cols) | (dv < gap * rows)
    return joint, (row * cols + col).astype(int)


def normal_from_height(height, strength):
    dx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * strength
    dy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * strength
    n = np.dstack((-dx, dy, np.ones_like(height)))  # OpenGL konvence (+Y), jako v glTF
    return n / np.linalg.norm(n, axis=2, keepdims=True) * .5 + .5


def save(name, color, height, rough, strength):
    OUT.mkdir(parents=True, exist_ok=True)
    to8 = lambda a: (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)
    Image.fromarray(to8(color)).save(OUT / f"{name}_basecolor.jpg", quality=88)
    Image.fromarray(to8(normal_from_height(height, strength))).save(OUT / f"{name}_normal.jpg", quality=92)
    Image.fromarray(to8(rough)).save(OUT / f"{name}_roughness.jpg", quality=88)


def surface(name, seed, base, *, var=.06, rough=.8, strength=1.5, joints=None, joint_color=None, tile_var=0.0,
            grain=False, wear=0.0):
    rng = np.random.default_rng(seed)
    fine, broad = noise(rng), noise(rng, (2, 4, 8), (.5, .3, .2))
    if grain:  # dřevo: protažené vlákno
        strip = noise(rng, (8, 16, 48), (.4, .4, .2))
        fine = .6 * np.repeat(strip[:, ::8], 8, axis=1) + .4 * fine
    color = np.array(base)[None, None, :] / 255 + ((fine - .5) * var * 2 + (broad - .5) * var)[..., None]
    height = fine * .15
    r = np.full((S, S), rough) + (fine - .5) * .1
    if joints:
        joint, index = grid(*joints)
        shade = rng.uniform(-tile_var, tile_var, index.max() + 1)
        color = color + shade[index][..., None]
        color[joint] = np.array(joint_color) / 255
        height = np.where(joint, -.6, height + .2)
        r = np.where(joint, .95, r)
    if wear:  # skvrny a opotřebení
        dirt = np.clip(noise(rng, (3, 6, 12), (.5, .3, .2)) - .55, 0, 1) * 2
        color = color * (1 - wear * dirt[..., None])
        r = r + wear * dirt * .3
    save(name, color, height, r, strength)


SPECS = {
    "plaster_white": dict(seed=1, base=(226, 222, 212), var=.02, rough=.92, strength=1.0),
    "plaster_ochre": dict(seed=2, base=(202, 170, 118), var=.02, rough=.92, strength=1.4, wear=.05),
    "plaster_sage": dict(seed=3, base=(168, 178, 152), var=.018, rough=.92, strength=1.4, wear=.04),
    "plaster_rose": dict(seed=4, base=(192, 150, 134), var=.018, rough=.92, strength=1.4, wear=.04),
    "plinth_stone": dict(seed=5, base=(112, 106, 98), var=.09, rough=.85, strength=3.0, joints=(4, 6, .006, .5),
                         joint_color=(80, 76, 72), tile_var=.07, wear=.25),
    "roof_tile": dict(seed=6, base=(146, 68, 48), var=.07, rough=.75, strength=4.0, joints=(8, 12, .008, .5),
                      joint_color=(70, 34, 26), tile_var=.08, wear=.22),
    "brick": dict(seed=7, base=(150, 82, 62), var=.08, rough=.88, strength=3.0, joints=(5, 14, .008, .5),
                  joint_color=(186, 178, 164), tile_var=.08, wear=.15),
    "floor_tile": dict(seed=8, base=(188, 182, 170), var=.035, rough=.45, strength=2.0, joints=(4, 4, .005),
                       joint_color=(122, 118, 110), tile_var=.025, wear=.12),
    "floor_wood": dict(seed=9, base=(158, 112, 70), var=.09, rough=.55, strength=1.5, joints=(3, 10, .003, .5),
                       joint_color=(84, 58, 36), tile_var=.06, grain=True, wear=.1),
    "floor_concrete": dict(seed=10, base=(134, 132, 126), var=.07, rough=.8, strength=1.5, wear=.35),
    "wood_furniture": dict(seed=11, base=(178, 136, 90), var=.08, rough=.5, strength=.8, grain=True),
    "paving_cobble": dict(seed=13, base=(128, 120, 110), var=.08, rough=.82, strength=4.0, joints=(10, 10, .008, .5),
                          joint_color=(74, 68, 60), tile_var=.09, wear=.2),
    "fabric_blue": dict(seed=12, base=(72, 94, 128), var=.07, rough=.97, strength=2.0),
}


if __name__ == "__main__":
    for name, spec in SPECS.items():
        surface(name, **spec)
    print(len(SPECS), "materiálů,", len(SPECS) * 3, "souborů v", OUT)
