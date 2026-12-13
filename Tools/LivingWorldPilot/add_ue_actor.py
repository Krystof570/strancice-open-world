"""Install one opt-in actor into an already generated Strančice map."""
import os

import unreal

CLASS = "/Script/StranciceLivingPilot.StranciceLivingPilotActor"
LABEL = "Strancice Living Pilot"
LEVEL = os.environ.get("STRANCICE_PILOT_LEVEL", "/Game/Strancice/Maps/L_Strancice_CompleteWorld")


def main():
    if not LEVEL.startswith("/Game/Strancice/Maps/"):
        raise ValueError(f"Expected a generated Strančice level, got {LEVEL}")
    pilot = unreal.load_class(None, CLASS)
    if pilot is None:
        raise RuntimeError("Compile the StranciceLivingPilot project plugin first")
    levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    if not levels.load_level(LEVEL):
        raise RuntimeError(f"Generate {LEVEL} before adding the pilot")
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    existing = [actor for actor in actors.get_all_level_actors() if actor.get_class() == pilot]
    if len(existing) > 1:
        raise RuntimeError("More than one Living Pilot actor already exists")
    if existing:
        unreal.log(f"Living Pilot already installed in {LEVEL}")
        return
    with unreal.ScopedEditorTransaction("Add Strancice Living Pilot"):
        actor = actors.spawn_actor_from_class(pilot, unreal.Vector())
        if actor is None:
            raise RuntimeError("Could not place the Living Pilot")
        actor.set_actor_label(LABEL)
        actor.set_editor_property("is_spatially_loaded", False)
        if not levels.save_current_level():
            raise RuntimeError(f"Could not save {LEVEL}")
    unreal.log(f"Living Pilot installed in {LEVEL}")


if __name__ == "__main__":
    main()
