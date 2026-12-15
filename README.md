<div align="center">

# STRANČICE OPEN WORLD

**A real Czech town, reconstructed as an explorable 1:1-scale digital world.**

Game development · GIS · Procedural 3D environments · Life simulation

![Development status](https://img.shields.io/badge/status-in%20development-D97706?style=flat-square)
![World scale](https://img.shields.io/badge/world%20scale-1%3A1-2563EB?style=flat-square)
![Engine target](https://img.shields.io/badge/target-Unreal%20Engine%205-31363F?style=flat-square)
![Tools](https://img.shields.io/badge/tools-Blender%20%2F%20Python%20%2F%20C%2B%2B-64748B?style=flat-square)

[Explore development](https://github.com/Krystof570/strancice-open-world/tree/work/v075-realistic-digital-twin) · [Visual gallery](https://github.com/Krystof570/strancice-open-world/blob/work/v075-realistic-digital-twin/Geo/DigitalTwin/Previews/README.md) · [Technical documentation](https://github.com/Krystof570/strancice-open-world/blob/work/v075-realistic-digital-twin/DIGITAL_TWIN_HANDOFF.md) · [Roadmap](#development-roadmap)

<a href="https://github.com/Krystof570/strancice-open-world/blob/work/v075-realistic-digital-twin/Geo/Centre/Previews/Hodiny_After.jpg"><img src="https://raw.githubusercontent.com/Krystof570/strancice-open-world/work/v075-realistic-digital-twin/Geo/Centre/Previews/Hodiny_After.jpg" width="100%" alt="Blender development render of Emil Kolben Square in Strančice"></a>

*Emil Kolben Square — actual Blender development render, not in-game footage.*

</div>

## About the project

Strančice Open World is an independent game and digital twin project set in Strančice, Czech Republic. Rather than building a fictional town, the project aims to reconstruct a recognizable real-world environment using geospatial datasets, original 3D models and procedural tools.

The long-term vision is a living, explorable town where players can walk, drive, visit buildings and experience everyday life. Alongside the game, the project is developing a reproducible workflow for converting geographic data into interactive 3D environments.

| **2,016 × 2,016 m** | **959** | **59** | **17** |
| :---: | :---: | :---: | :---: |
| Map footprint (~4.06 km²) | Building identities in the source map | Street centerlines checked in GIS | V0.7.5 before/after render pairs |

*Figures describe development data and geometry, not a fully surveyed or playable finished town.*

## Selected development renders

<table>
<tr>
<td width="50%" align="center"><a href="https://github.com/Krystof570/strancice-open-world/blob/work/v075-realistic-digital-twin/Geo/Centre/Previews/Nadrazi_After.jpg"><img src="https://raw.githubusercontent.com/Krystof570/strancice-open-world/work/v075-realistic-digital-twin/Geo/Centre/Previews/Nadrazi_After.jpg" width="100%" alt="Strančice railway station exterior"></a><br><b>Railway station</b><br><sub>Architectural reconstruction</sub></td>
<td width="50%" align="center"><a href="https://github.com/Krystof570/strancice-open-world/blob/work/v075-realistic-digital-twin/Geo/DigitalTwin/Previews/Centrum_After.jpg"><img src="https://raw.githubusercontent.com/Krystof570/strancice-open-world/work/v075-realistic-digital-twin/Geo/DigitalTwin/Previews/Centrum_After.jpg" width="100%" alt="Aerial view of central Strančice"></a><br><b>Town from above</b><br><sub>GIS-based urban layout</sub></td>
</tr>
<tr>
<td align="center"><a href="https://github.com/Krystof570/strancice-open-world/blob/work/v075-realistic-digital-twin/Geo/DigitalTwin/Previews/Pivovarska_After.jpg"><img src="https://raw.githubusercontent.com/Krystof570/strancice-open-world/work/v075-realistic-digital-twin/Geo/DigitalTwin/Previews/Pivovarska_After.jpg" width="100%" alt="Pivovarský pond with vegetation and reflections"></a><br><b>Pivovarský pond</b><br><sub>Water, terrain and vegetation</sub></td>
<td align="center"><a href="https://github.com/Krystof570/strancice-open-world/blob/claude/v07-interiors/Assets/StranciceLife/Previews/eye/adult_flat_obyvak.jpg"><img src="https://raw.githubusercontent.com/Krystof570/strancice-open-world/claude/v07-interiors/Assets/StranciceLife/Previews/eye/adult_flat_obyvak.jpg" width="100%" alt="Prototype apartment interior with kitchen and living room"></a><br><b>Apartment interior</b><br><sub>Separate interior development branch</sub></td>
</tr>
</table>

All five images are existing project renders, not concept art or screenshots from a running Unreal build. The interior is a prototype, not a surveyed private home. Some architectural and landscape details are approximations.

[View the complete before/after gallery →](https://github.com/Krystof570/strancice-open-world/blob/work/v075-realistic-digital-twin/Geo/DigitalTwin/Previews/README.md)

## What is being built

| Area | Current development scope |
| --- | --- |
| Real-world geography | Terrain, building footprints, roads, railway, waterways and GIS-based placement |
| Environment art | Detailed landmark models, facades, vegetation, fences, street furniture and PBR materials |
| Living world | Pedestrian and vehicle routing, traffic rules, daily schedules and life-simulation prototypes |
| Vehicles and transport | Vehicle assets, damage prototypes, bicycles, bus and train assets |
| Interiors | Modular rooms, homes, classroom and other prototype locations |
| Developer tools | Repeatable GIS processing, Blender scene assembly, asset export and Unreal import preparation |

## Technical approach

```text
Geospatial source data
        |
        v
GIS processing and validation (Python)
        |
        v
Terrain, footprints and road networks
        |
        v
Procedural + handcrafted assets (Blender)
        |
        v
FBX / GLB export and validation
        |
        v
Unreal Engine integration (C++ / Python)
        |
        v
Interactive world and simulation [in development]
```

The V0.7.5 pipeline has been exercised in Blender 4.3.2 and Python. Its documented checks include geometry consistency, elevation and surface sampling, export round trips and reproducible scene assembly. Standalone simulation tests also exist. These checks do **not** substitute for running and testing the game in Unreal Engine.

[Source accuracy](https://github.com/Krystof570/strancice-open-world/blob/work/v075-realistic-digital-twin/REFERENCE_AUDIT.md) · [Street coverage](https://github.com/Krystof570/strancice-open-world/blob/work/v075-realistic-digital-twin/STREET_COVERAGE.md) · [Test report](https://github.com/Krystof570/strancice-open-world/blob/work/v075-realistic-digital-twin/TEST_REPORT.md)

## Current status

> **Pre-release development project.** V0.7.5 is the latest digital-twin development branch reviewed here. The default branch is the project landing page; working source files and documentation are on the branches below. A verified playable Windows build is not yet available.

| Development branch | Purpose |
| --- | --- |
| [`work/v075-realistic-digital-twin`](https://github.com/Krystof570/strancice-open-world/tree/work/v075-realistic-digital-twin) | Latest visual world reconstruction and Blender validation |
| [`codex/v061-complete-integration`](https://github.com/Krystof570/strancice-open-world/tree/codex/v061-complete-integration) | Integrated world, assets and life-simulation preparation |
| [`codex/v07-advanced-living-world`](https://github.com/Krystof570/strancice-open-world/tree/codex/v07-advanced-living-world) | Further simulation and transport development |
| [`claude/v07-interiors`](https://github.com/Krystof570/strancice-open-world/tree/claude/v07-interiors) | Separate interior models and previews |

## Getting started

To inspect or reproduce the latest digital-twin scene, use the working branch rather than cloning only the default branch. The repository includes large binary assets and uses Git LFS.

```bash
git lfs install
git clone --branch work/v075-realistic-digital-twin https://github.com/Krystof570/strancice-open-world.git
cd strancice-open-world
git lfs pull
```

For Blender setup and the reproducible assembly workflow, follow the [V0.7.5 technical handoff](https://github.com/Krystof570/strancice-open-world/blob/work/v075-realistic-digital-twin/DIGITAL_TWIN_HANDOFF.md). An appropriate local Blender installation and Python dependencies are required. The [Windows build guide](https://github.com/Krystof570/strancice-open-world/blob/codex/v061-complete-integration/BUILD_WINDOWS.md) describes the separate Unreal integration workflow; compilation, editor import, runtime validation and packaged Win64 testing remain outstanding.

## Development roadmap

- [x] Establish a GIS-based map and editable Blender world
- [x] Build landmark assets and a first living-world simulation pilot
- [x] Prepare V0.7.5 visual improvements, export checks and a comparison gallery
- [ ] Unify and validate the latest work in Unreal Engine
- [ ] Verify collisions, driving, pedestrian movement and interior access in-game
- [ ] Produce a tested Windows build and benchmark graphics profiles
- [ ] Improve geographic accuracy and expand reusable tools and documentation

[Detailed development roadmap](https://github.com/Krystof570/strancice-open-world/blob/work/v075-realistic-digital-twin/ROADMAP.md)

## Community and contributions

Feedback on GIS accuracy, Blender workflows, simulation design, documentation and reproducibility is welcome through [GitHub Issues](https://github.com/Krystof570/strancice-open-world/issues). Please distinguish confirmed observations from estimates, and include the relevant branch, file or test when reporting a problem.

A longer-term goal is to make the project's geographic reconstruction tools useful to other independent developers. This repository is publicly visible, but a repository-wide open-source license has not yet been established. Please do not assume public visibility grants permission to redistribute or reuse the project's original code or assets.

## Data sources and attribution

- **ČÚZK / Zeměměřický úřad** — RÚIAN, DMR 5G, DMP 1G and Czech orthophoto data; [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- **© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)** — geographic data under ODbL 1.0.
- **[ambientCG](https://ambientcg.com/)** — selected PBR textures under CC0.
- **Unreal Engine** and other external tools/assets retain their own applicable terms.

See [data sources](https://github.com/Krystof570/strancice-open-world/blob/work/v075-realistic-digital-twin/DATA_SOURCES.md), [asset inventory](https://github.com/Krystof570/strancice-open-world/blob/work/v075-realistic-digital-twin/ASSET_MANIFEST.md) and [third-party licenses](https://github.com/Krystof570/strancice-open-world/blob/work/v075-realistic-digital-twin/THIRD_PARTY_LICENSES.md) for details. Street-level references and measured GIS data are distinguished in the [reference audit](https://github.com/Krystof570/strancice-open-world/blob/work/v075-realistic-digital-twin/REFERENCE_AUDIT.md).

---

### Česky

Strančice Open World je nezávislý projekt hry a digitální repliky skutečných Strančic v měřítku 1:1. Cílem je propojit reálná geografická data, detailní 3D prostředí a simulaci běžného života. Projekt je ve vývoji; ukázky jsou rendery z Blenderu, nikoli záběry z hotové hry.

[Česká dokumentace V0.7.5](https://github.com/Krystof570/strancice-open-world/blob/work/v075-realistic-digital-twin/README.md) · [Galerie](https://github.com/Krystof570/strancice-open-world/blob/work/v075-realistic-digital-twin/Geo/DigitalTwin/Previews/README.md) · [Stav vývoje](https://github.com/Krystof570/strancice-open-world/blob/work/v075-realistic-digital-twin/PROJECT_STATE.md)

<div align="center"><sub>Strančice Open World · Independent game and digital twin development</sub></div>
