#include "PoliceSystem.h"

#include <cassert>
#include <iostream>

using namespace Strancice::Life;

namespace
{
PatrolUnit MakePatrol(int Id, Position2D Pos)
{
    PatrolUnit Unit;
    Unit.Id = Id;
    Unit.Position = Pos;
    Unit.HomePosition = Pos;
    Unit.Route = {Pos, {Pos.X + 40.0, Pos.Y}};
    return Unit;
}
}

int main()
{
    // 1. Visibility degrades in fog / darkness without headlights
    const double ClearDay = EffectiveSightRangeMetres({0.006, 1.0, 0.0, true, 42.0});
    const double MistDay = EffectiveSightRangeMetres({0.051, 0.64, 0.0, true, 42.0});
    const double NightNoLights = EffectiveSightRangeMetres({0.006, 0.0, 0.0, false, 42.0});
    assert(ClearDay > 40.0 && MistDay < ClearDay * 0.65 && NightNoLights < MistDay);

    // 2. Unseen offense: police must NOT magically detect speeding out of sight
    {
        PoliceSystem Police;
        Police.ConfigurePatrols({MakePatrol(1, {500.0, 500.0})});
        DriverTelemetry Tel{480.0, 1.0, {0.0, 0.0}, true, true, 75.0, 50.0, false, false, 100};
        for (int Step = 0; Step < 10; ++Step)
        {
            Tel.NowMinute += 1.0 / 60.0;
            const auto Res = Police.Step(Tel, {0.006, 1.0, 0.0, true, 42.0}, {{1, {500.0, 500.0}, true, false}});
            assert(!Res.bDetectionChanged && !Res.bStopInitiated && !Res.bStopResolved);
        }
        assert(Police.Record().Tickets == 0 && Police.Record().Warnings == 0);
    }

    // 3. Direct police sight on first minor speeding -> pull over -> warning (no fine)
    {
        PoliceSystem Police;
        Police.ConfigurePatrols({MakePatrol(1, {10.0, 0.0})});
        VisibilityContext Vis{0.006, 1.0, 0.0, true, 42.0};
        std::vector<WitnessSource> Witnesses{{1, {10.0, 0.0}, true, true}};

        bool bStopStarted = false;
        DriverTelemetry Tel{480.0, 1.0, {0.0, 0.0}, true, true, 62.0, 50.0, false, false, 100};
        for (int S = 0; S < 4; ++S)
        {
            Tel.NowMinute += 1.0 / 60.0;
            const auto Res = Police.Step(Tel, Vis, Witnesses);
            bStopStarted |= Res.bStopInitiated;
        }
        assert(bStopStarted && Police.IsStopOrPursuitActive());

        // Player pulls over and stops -> resolved with warning because first minor speeding
        Tel.SpeedKmh = 0.0;
        bool bResolved = false;
        for (int S = 0; S < 4; ++S)
        {
            Tel.NowMinute += 1.0 / 60.0;
            const auto Res = Police.Step(Tel, Vis, Witnesses);
            if (Res.bStopResolved)
            {
                bResolved = true;
                assert(Res.Escalation == EscalationLevel::Warning);
                assert(Res.FineCzk == 0);
                assert(Res.EventId == "police_warning");
            }
        }
        assert(bResolved && Police.Record().Warnings == 1 && Police.Record().TotalFinesCzk == 0);
    }

    // 4. Serious speeding + defective vehicle -> fine 2200 + 500 = 2700 Kč
    {
        PoliceSystem Police;
        Police.ConfigurePatrols({MakePatrol(1, {12.0, 0.0})});
        VisibilityContext Vis{0.006, 1.0, 0.0, true, 42.0};
        std::vector<WitnessSource> Witnesses{{1, {12.0, 0.0}, true, true}};
        DriverTelemetry Tel{500.0, 1.0, {0.0, 0.0}, true, true, 88.0, 50.0, false, false, 25};
        for (int S = 0; S < 3; ++S)
        {
            Tel.NowMinute += 1.0 / 60.0;
            Police.Step(Tel, Vis, Witnesses);
        }
        assert(Police.IsStopOrPursuitActive());
        Tel.SpeedKmh = 0.0;
        PoliceEventResult Final;
        for (int S = 0; S < 4; ++S)
        {
            Tel.NowMinute += 1.0 / 60.0;
            const auto Res = Police.Step(Tel, Vis, Witnesses);
            if (Res.bStopResolved) Final = Res;
        }
        assert(Final.bStopResolved && Final.FineCzk == 2700 && Final.PointsDelta == 3);
        assert(Police.Record().PenaltyPoints == 3);
    }

    // 5. Fleeing a traffic stop -> pursuit -> escape out of sight
    {
        PoliceSystem Police;
        Police.ConfigurePatrols({MakePatrol(1, {15.0, 0.0})});
        VisibilityContext Vis{0.006, 1.0, 0.0, true, 42.0};
        std::vector<WitnessSource> Witnesses{{1, {15.0, 0.0}, true, true}};
        DriverTelemetry Tel{600.0, 1.0, {0.0, 0.0}, true, false, 35.0, 50.0, false, false, 100};
        for (int S = 0; S < 3; ++S)
        {
            Tel.NowMinute += 1.0 / 60.0;
            Police.Step(Tel, Vis, Witnesses);
        }
        assert(Police.IsStopOrPursuitActive());

        // Speed away out of range -> pursuit
        bool bPursuit = false;
        Tel.PlayerPosition = {60.0, 0.0};
        Tel.SpeedKmh = 55.0;
        Witnesses[0].bHasLineOfSight = false;
        for (int S = 0; S < 5; ++S)
        {
            Tel.NowMinute += 1.0 / 60.0;
            const auto Res = Police.Step(Tel, Vis, Witnesses);
            bPursuit |= Res.bEscalatedToPursuit;
        }
        assert(bPursuit && Police.Record().Escalation == EscalationLevel::Pursuit);

        // Stay far away & out of sight until patrol loses contact
        Tel.PlayerPosition = {350.0, 350.0};
        bool bEscaped = false;
        for (int S = 0; S < 25; ++S)
        {
            Tel.NowMinute += 1.0 / 60.0;
            const auto Res = Police.Step(Tel, Vis, Witnesses);
            bEscaped |= Res.bEscaped;
        }
        assert(bEscaped && !Police.IsStopOrPursuitActive());
    }

    // 6. Accident unwitnessed -> ignored; witnessed -> patrol dispatched -> hit-and-run if fled
    {
        PoliceSystem Police;
        Police.ConfigurePatrols({MakePatrol(1, {120.0, 0.0})});
        VisibilityContext Vis{0.006, 1.0, 0.0, true, 42.0};
        const auto Unseen = Police.ReportAccident({700.0, {0.0, 0.0}, 40.0, false, true}, Vis, {});
        assert(!Unseen.bDetectionChanged && !Police.IsStopOrPursuitActive());

        std::vector<WitnessSource> Civ{{101, {10.0, 5.0}, false, true}};
        const auto Seen = Police.ReportAccident({701.0, {0.0, 0.0}, 40.0, false, true}, Vis, Civ);
        assert(Seen.bDetectionChanged && Police.Patrols()[0].State == PatrolState::Investigating);

        // Player leaves scene before patrol arrives -> patrol reaches scene and escalates to HitAndRun
        DriverTelemetry Tel{701.0, 1.0, {120.0, 120.0}, true, true, 45.0, 50.0, false, false, 100};
        bool bHitAndRun = false;
        for (int S = 0; S < 15; ++S)
        {
            Tel.NowMinute += 1.0 / 60.0;
            const auto Res = Police.Step(Tel, Vis, {});
            if (Res.PrimaryOffense == OffenseType::HitAndRun) bHitAndRun = true;
        }
        assert(bHitAndRun);
    }

    // 7. Static checkpoint witness fallback (no mobile patrols)
    {
        PoliceSystem Police;
        VisibilityContext Vis{0.006, 1.0, 0.0, true, 42.0};
        std::vector<WitnessSource> Checkpoint{{-1, {5.0, 0.0}, true, true}};
        DriverTelemetry Tel{800.0, 1.0, {0.0, 0.0}, true, false, 20.0, 50.0, false, false, 100};
        bool bNoticed = false;
        for (int S = 0; S < 3; ++S)
        {
            Tel.NowMinute += 1.0 / 60.0;
            bNoticed |= Police.Step(Tel, Vis, Checkpoint).bStopInitiated;
        }
        assert(bNoticed);
        Tel.SpeedKmh = 0.0;
        bool bStopped = false;
        for (int S = 0; S < 4; ++S)
        {
            Tel.NowMinute += 1.0 / 60.0;
            const auto Res = Police.Step(Tel, Vis, Checkpoint);
            if (Res.bStopResolved)
            {
                bStopped = true;
                assert(Res.EventId == "driving_without_licence_detected" && Res.FineCzk == 5000);
            }
        }
        assert(bStopped);
    }

    std::cout << "PASS PoliceSystem: visibility, witnesses, speeding, defects, pursuit/escape, hit-and-run, checkpoint\n";
    return 0;
}
