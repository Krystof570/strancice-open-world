#!/bin/bash
set -euo pipefail
export WIDTH=1344 HEIGHT=780
python Tools/Blender/Playable/v084/capture.py Saved/Review/Strancice_V084.html docs/v084/atmosfera \
    namesti-22-clear-4 prejezd-18-rain-3 rybnik-17-clear-4 spoj-6.5-clear-3 \
    skola-8-fog-2 spoj-8-fog-2 domy-14-cloud-1 asfalt-16-wet-3 podloubi-20-clear-3
