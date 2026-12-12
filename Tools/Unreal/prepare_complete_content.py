"""Stage the V0.4.3 PCM loops and humanoid retarget chain definition."""
import argparse
import json
from pathlib import Path

from prepare_visual import read, stage_pcm

BASE = Path(__file__).resolve().parents[2] / "Geo/CompleteWorld"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    audio = read(BASE / "LipaAudio/audio.json")
    clips = audio["clips"]
    if len(clips) != 8 or [row["rpm"] for row in clips[:4]] != [825, 1700, 3025, 4925]:
        raise ValueError("Unexpected Lipa loop inventory")
    for clip in clips:
        filename = clip["file"]
        stage_pcm(BASE / "LipaAudio" / filename, args.out / "Audio" / filename, 1, 48000, audio["duration_s"])

    rig = read(BASE / "Player/rig.json")
    parents = rig["bone_parents"]
    chains = {"Spine": ["spine_01", "spine_03"], "Head": ["neck_01", "head"]}
    for suffix in ("l", "r"):
        side = "Left" if suffix == "l" else "Right"
        for name, first, last in (("Clavicle", "clavicle", "clavicle"), ("Arm", "upperarm", "hand"),
                                  ("Leg", "thigh", "foot"), ("Toe", "ball", "ball")):
            chains[side + name] = [f"{first}_{suffix}", f"{last}_{suffix}"]
    for first, last in chains.values():
        descendant = last
        while descendant and descendant != first:
            descendant = parents[descendant]
        if not descendant:
            raise ValueError(f"{last} is not in the {first} chain")
    if len(parents) != 23 or [name for name, parent in parents.items() if parent is None] != ["root"]:
        raise ValueError("Unexpected player hierarchy")
    (args.out / "content.json").write_text(json.dumps(dict(audio=clips, rig=rig, retarget_root="pelvis",
                                                          chains=chains), indent=2) + "\n", encoding="utf-8")
    print(f"PASS {len(parents)} bones, {len(chains)} retarget chains and {len(clips)} mono PCM16 loops")


if __name__ == "__main__":
    main()
