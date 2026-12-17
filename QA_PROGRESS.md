# V0.8 Police QA – 2026-12-17

Base: antigravity/v08-gameplay at 4dfc187fd46afbdb6bf1e826ed0dfd21bdce9ab3.
Independent branch: chatgpt/v08-police-qa. No merge or asset changes.

## Reproduced defects and fixes

- Missing or interrupted line-of-sight evidence no longer counts as continuous observation. Unseen speeding does not inflate the recorded severity. An investigating or pursuing mobile patrol uses its own explicit witness sample.
- Checkpoint stop time resets on interruption, and checkpoint engagement is represented explicitly.
- Non-player collisions and invalid time/position/speed inputs are rejected. Zero delta time no longer advances police timers.
- A witnessed collision during an existing incident cannot silently replace the assigned patrol. The higher-priority offence is retained. One pending accident report is coalesced and dispatched when a patrol is free, unless expired.
- Occluded pursuit searches the last known target rather than following the hidden player's current location. After the configured lost-contact window (or an extended nearby search) the active engagement clears.
- Resolution uses the recorded offence rather than replacing it with the current licence flag. Historical counters saturate and points are bounded at 12.
- V1 save does not serialize full incident/patrol state. Restore therefore retains historical counters and cooldown, clamps invalid counters, and clears incomplete transient engagements; this is a deliberate compatibility choice, not full pursuit persistence.
- Removed an unused private member identified by strict Clang warnings. Two small UE call-site changes sync the police save/HUD snapshot after restore and each assessment; these are statically reviewed only.

## Actual local execution (Linux, C++17)

The original PoliceSystem.h, PoliceSystem.cpp and police_system_test.cpp were copied from the exact base commit and verified against Git blob SHA-1 hashes before compilation.

- Original source + original test file: 7/7 original scenarios passed with GCC 14.2.0 and -Wall -Wextra -Wpedantic -Werror.
- Original core + extended test file: 1/14 new regression scenarios passed; 13 assertion failures were reproduced individually. The single_fine regression already passed before the changes.
- Fixed core + extended test file: 7/7 original scenarios and 14/14 new regressions passed with GCC 14.2.0 and Clang 17.0.0, both using -std=c++17 -Wall -Wextra -Wpedantic -Werror.
- GCC AddressSanitizer + UndefinedBehaviorSanitizer, leak detection enabled: all 21 scenarios passed, no sanitizer findings in these tests.
- Exact tested blobs: PoliceSystem.cpp 4d4f1e6bf4e24b043447a5ef3e30262729142c06; PoliceSystem.h 19cacd9a49f921c44215c817d791ce8dcfddaf76; police_system_test.cpp 0697cc2386c3072e97996f92fd282c1c571bba22.

## Reproduce from repository root (Linux with g++)

    g++ -std=c++17 -Wall -Wextra -Wpedantic -Werror -IUnreal/Source/StranciceOpenWorld/Private/Life Unreal/Source/StranciceOpenWorld/Private/Life/PoliceSystem.cpp Tools/Tests/police_system_test.cpp -o /tmp/police_qa
    /tmp/police_qa
    /tmp/police_qa missing_witness

No Unreal build, Windows/MSVC build, UHT/UBT, PIE, in-engine raycast, money/save-file integration or performance measurement has been executed. Police locations still use simplified 2D movement and need road routing, collision, presentation, and gameplay tuning in UE. Actual physics collision callbacks after an incident closes still require integration-level deduplication testing. Legal fines and escalation remain gameplay abstractions. This branch is ready for source review and later integration, not a verified playable build.
