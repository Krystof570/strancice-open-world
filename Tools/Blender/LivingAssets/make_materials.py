"""Generate original tileable PBR maps for the V0.5 asset library."""
from pathlib import Path
import json

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "Assets/Source/LivingWorld/Materials"
N = 512
Y, X = np.mgrid[0:N, 0:N]
T = 2*np.pi/N


def png(path, pixels):
    Image.fromarray(np.uint8(np.clip(pixels, 0, 1)*255+.5)).save(path, optimize=True)


def main():
    OUT.mkdir(exist_ok=True, parents=True)
    rng = np.random.default_rng(1905)
    noise = rng.normal(0, 1, (N, N))
    field = gaussian_filter(noise, .55, mode="wrap")
    fine = field / field.std()
    coarse = gaussian_filter(noise, 7, mode="wrap")
    coarse /= coarse.std()
    threads = .36*np.cos(T*128*X)*np.sin(T*128*Y) + .21*np.cos(T*128*Y)
    weave = threads + .07*fine
    grain = .25*fine + .16*np.cos(T*92*X)*np.cos(T*86*Y)
    configs = {
        "Clearcoat": (.985, .275, .010*fine + .010*coarse, .065),
        "Polymer": (.89, .515, grain, .16),
        "Textile": (.85, .72, weave, .24),
        "Tire": (.88, .75, .21*fine + .08*coarse, .10),
    }
    out = {}
    for kind, (base, rough, relief, gain) in configs.items():
        rgb = np.repeat((base + relief*.03)[..., None], 3, 2)
        h = relief * gain
        du = (np.roll(h, -1, 1)-np.roll(h, 1, 1))*.5
        dv = (np.roll(h, -1, 0)-np.roll(h, 1, 0))*.5
        n = np.stack((-du, dv, np.ones_like(du)), axis=2)
        n /= np.linalg.norm(n, axis=2, keepdims=True)
        for channel, pixels in (("Color", rgb), ("Roughness", rough + relief * .07), ("NormalGL", .5+.5*n)):
            png(OUT / f"{kind}_{channel}.png", pixels)
        out[kind] = dict(source="original mathematical surface", resolution=[N,N], normal_format="OpenGL +Y",
                         colorspace={"Color":"sRGB", "Roughness":"linear", "NormalGL":"linear"})
    (OUT / "materials.json").write_text(json.dumps(out, indent=2)+"\n", encoding="utf-8")


if __name__ == "__main__":
    main()
