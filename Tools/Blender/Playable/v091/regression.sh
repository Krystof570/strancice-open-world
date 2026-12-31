#!/usr/bin/env bash
# Run from the repository root in an empty work directory per candidate.
set -euo pipefail
version=${1:-091}
P=Tools/Blender/Playable
R=Saved/Review
out=docs/v$version
work=${2:-$R/qa$version}
game=$R/Strancice_V$version.html
mkdir -p "$work" "$out"
sha256sum "$game" > "$out/SHA256.txt"
case "${3:-logic}" in
logic)
 node "$P/v084/train.cjs" "$game" > "$out/train.txt"
 node "$P/v086/regress.cjs" "$out/jizdy.json" V09_RC V$version > "$out/auta.txt"
 python -u "$P/v086/validate.py" --before "$R/Strancice_V09_RC.html" --after "$game" --work "$work" --out "$out" > "$out/geometrie.txt";;
browser)
 python -u "$P/v084/smoke.py" "$game" > "$out/profily.txt"
 python -u "$P/v086/check_play.py" "$game" "$work/play" > "$out/hrani.txt"
 python -u "$P/v085/ride.py" "$game" "$work/play" > "$out/vlak.txt";;
shots)
 python "$P/v091/shots.py" "$game" "$out/obrazy" "$version";;
*) exit 2;;
esac
sha256sum -c "$out/SHA256.txt"
