#include "PoliceSystem.h"

#include <cassert>
#include <iostream>
#include <limits>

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

// QA: independent deterministic regressions, runnable individually by name.
int RunRegressions(const std::string& Selected)
{
    const VisibilityContext Vis{};
    int Ran = 0;
    const auto Run = [&](const char* Name, const auto& Test)
    {
        if (!Selected.empty() && Selected != Name) return;
        Test();
        ++Ran;
        std::cout << "PASS regression: " << Name << '\n';
    };
    const auto FixedPatrol = [](int Id, Position2D Pos)
    {
        auto P = MakePatrol(Id, Pos);
        P.Route.clear();
        return P;
    };
    const auto Tick = [&](PoliceSystem& P, DriverTelemetry& T, const std::vector<WitnessSource>& W)
    {
        T.NowMinute += 1.0 / 60.0;
        return P.Step(T, Vis, W);
    };
    const std::vector<WitnessSource> Seen{{1, {10., 0.}, true, true}};
    const std::vector<WitnessSource> Hidden{{1, {10., 0.}, true, false}};
    const std::vector<WitnessSource> Checkpoint{{-1, {5., 0.}, true, true}};

    Run("missing_witness", [&] {
        PoliceSystem P;
        P.ConfigurePatrols({FixedPatrol(1, {10., 0.})});
        DriverTelemetry T{480., 1., {0., 0.}, true, true, 80., 50., false, false, 100};
        for (int I = 0; I < 5; ++I) assert(!Tick(P, T, {}).bDetectionChanged);
        assert(!P.IsStopOrPursuitActive());
    });
    Run("interrupted_detection", [&] {
        PoliceSystem P;
        P.ConfigurePatrols({FixedPatrol(1, {10., 0.})});
        DriverTelemetry T{480., 1., {0., 0.}, true, true, 80., 50., false, false, 100};
        assert(!Tick(P, T, Seen).bStopInitiated);
        assert(!Tick(P, T, Hidden).bStopInitiated);
        assert(!Tick(P, T, Seen).bStopInitiated);
        assert(Tick(P, T, Seen).bStopInitiated);
    });
    Run("unseen_speed_evidence", [&] {
        PoliceSystem P;
        P.ConfigurePatrols({FixedPatrol(1, {10., 0.})});
        DriverTelemetry T{480., 1., {0., 0.}, true, true, 90., 50., false, false, 100};
        Tick(P, T, Hidden);
        T.SpeedKmh = 62.;
        Tick(P, T, Seen);
        assert(Tick(P, T, Seen).bStopInitiated);
        T.SpeedKmh = 0.;
        Tick(P, T, Seen);
        const auto R = Tick(P, T, Seen);
        assert(R.bStopResolved && R.EventId == "police_warning" && R.FineCzk == 0);
    });
    Run("checkpoint_hold", [&] {
        PoliceSystem P;
        DriverTelemetry T{480., 1., {0., 0.}, true, false, 20., 50., false, false, 100};
        Tick(P, T, Checkpoint);
        assert(Tick(P, T, Checkpoint).bStopInitiated);
        T.SpeedKmh = 0.;
        assert(!Tick(P, T, Checkpoint).bStopResolved);
        assert(!Tick(P, T, {}).bStopResolved);
        assert(!Tick(P, T, Checkpoint).bStopResolved);
        assert(Tick(P, T, Checkpoint).bStopResolved);
        assert(P.Record().Tickets == 1);
    });
    Run("invalid_time", [&] {
        PoliceSystem P;
        DriverTelemetry T{480., 0., {0., 0.}, true, false, 20., 50., false, false, 100};
        for (int I = 0; I < 50; ++I) assert(!P.Step(T, Vis, Checkpoint).bDetectionChanged);
        T.DtSeconds = -1.;
        for (int I = 0; I < 50; ++I) assert(!P.Step(T, Vis, Checkpoint).bDetectionChanged);
        T.DtSeconds = std::numeric_limits<double>::quiet_NaN();
        assert(!P.Step(T, Vis, Checkpoint).bDetectionChanged);
        T.DtSeconds = 1.;
        T.NowMinute = std::numeric_limits<double>::quiet_NaN();
        assert(!P.Step(T, Vis, Checkpoint).bDetectionChanged);
        T.NowMinute = 480.;
        assert(!Tick(P, T, Checkpoint).bStopInitiated);
        assert(Tick(P, T, Checkpoint).bStopInitiated);
    });
    Run("nonplayer_crash", [&] {
        PoliceSystem P;
        P.ConfigurePatrols({FixedPatrol(1, {10., 0.})});
        const auto R = P.ReportAccident({480., {0., 0.}, 40., true, false}, Vis, Seen);
        assert(!R.bDetectionChanged && !P.IsStopOrPursuitActive());
        assert(P.Record().ActiveOffense == OffenseType::None);
    });
    Run("active_crash", [&] {
        PoliceSystem P;
        P.ConfigurePatrols({FixedPatrol(1, {10., 0.}), FixedPatrol(2, {100., 0.})});
        DriverTelemetry T{480., 1., {0., 0.}, true, true, 80., 50., false, false, 100};
        Tick(P, T, Seen);
        assert(Tick(P, T, Seen).bStopInitiated && P.ActivePatrolIndex() == 0);
        const std::vector<WitnessSource> Second{{2, {100., 0.}, true, true}};
        P.ReportAccident({481., {100., 0.}, 40., true, true}, Vis, Second);
        assert(P.ActivePatrolIndex() == 0 && P.Patrols()[1].State == PatrolState::Patrolling);
        assert(P.Record().ActiveOffense == OffenseType::TrafficAccident);
    });
    Run("queued_crash", [&] {
        PoliceSystem P;
        auto U = FixedPatrol(1, {120., 0.});
        U.AvailableAtMinute = 701.;
        P.ConfigurePatrols({U});
        const std::vector<WitnessSource> Civilian{{101, {10., 0.}, false, true}};
        P.ReportAccident({700., {0., 0.}, 40., true, true}, Vis, Civilian);
        P.ReportAccident({700.1, {0., 0.}, 41., true, true}, Vis, Civilian);
        assert(P.ActivePatrolIndex() == -1 && P.Record().ActiveOffense == OffenseType::None);
        DriverTelemetry T{702., 1., {0., 0.}, true, true, 0., 50., false, false, 100};
        assert(Tick(P, T, {}).bDetectionChanged);
        assert(P.ActivePatrolIndex() == 0 && P.Patrols()[0].State == PatrolState::Investigating);
    });
    Run("blocked_investigation", [&] {
        PoliceSystem P;
        P.ConfigurePatrols({FixedPatrol(1, {35., 0.})});
        const std::vector<WitnessSource> C{{101, {1., 0.}, false, true}, {1, {35., 0.}, true, false}};
        DriverTelemetry T{480., 1., {0., 0.}, true, true, 80., 50., false, false, 100};
        for (int I = 0; I < 4; ++I) Tick(P, T, C);
        assert(P.Patrols()[0].State == PatrolState::Investigating);
        assert(!Tick(P, T, {}).bStopInitiated);
        assert(P.Patrols()[0].State == PatrolState::Investigating);
    });
    Run("restore_record", [&] {
        PoliceSystem P;
        P.ConfigurePatrols({FixedPatrol(1, {10., 0.})});
        DriverTelemetry T{480., 1., {0., 0.}, true, true, 80., 50., false, false, 100};
        Tick(P, T, Seen);
        assert(Tick(P, T, Seen).bStopInitiated);
        PoliceRecord Saved;
        Saved.Warnings = 2;
        Saved.Tickets = 3;
        Saved.PenaltyPoints = 99;
        Saved.TotalFinesCzk = -5;
        Saved.WantedUntilMinute = 500.;
        Saved.ActiveOffense = OffenseType::Speeding;
        Saved.Escalation = EscalationLevel::TrafficStop;
        P.RestoreRecord(Saved);
        assert(!P.IsStopOrPursuitActive() && P.ActivePatrolIndex() == -1);
        assert(P.Record().Warnings == 2 && P.Record().Tickets == 3 && P.Record().PenaltyPoints == 12);
        assert(P.Record().TotalFinesCzk == 0 && P.Record().WantedUntilMinute == -1.);
        T.SpeedKmh = 0.;
        for (int I = 0; I < 5; ++I) assert(!Tick(P, T, Seen).bStopResolved);
    });
    Run("single_fine", [&] {
        PoliceSystem P;
        DriverTelemetry T{480., 1., {0., 0.}, true, true, 80., 50., false, false, 100};
        Tick(P, T, Checkpoint);
        assert(Tick(P, T, Checkpoint).bStopInitiated);
        T.SpeedKmh = 0.;
        Tick(P, T, Checkpoint);
        const auto R = Tick(P, T, Checkpoint);
        assert(R.bStopResolved && R.FineCzk == 2200);
        for (int I = 0; I < 60; ++I) assert(!Tick(P, T, Checkpoint).bStopResolved);
        assert(P.Record().Tickets == 1 && P.Record().TotalFinesCzk == 2200);
    });
    Run("occluded_pursuit", [&] {
        PoliceSystem P;
        P.ConfigurePatrols({FixedPatrol(1, {10., 0.})});
        DriverTelemetry T{480., 1., {0., 0.}, true, false, 35., 50., false, false, 100};
        Tick(P, T, Seen);
        assert(Tick(P, T, Seen).bStopInitiated);
        for (int I = 0; I < 4; ++I) Tick(P, T, Seen);
        assert(P.Patrols()[0].State == PatrolState::Pursuing);
        const auto Before = P.Patrols()[0].Position;
        T.PlayerPosition = {45., 45.};
        Tick(P, T, Hidden);
        const auto After = P.Patrols()[0].Position;
        assert(Distance2D(After, {0., 0.}) <= Distance2D(Before, {0., 0.}));
        assert(Distance2D(P.Patrols()[0].TargetPosition, {0., 0.}) < 0.01);
    });
    Run("offense_priority", [&] {
        PoliceSystem P;
        P.ConfigurePatrols({FixedPatrol(1, {10., 0.})});
        DriverTelemetry T{480., 1., {0., 0.}, true, false, 35., 50., false, false, 100};
        Tick(P, T, Seen);
        assert(Tick(P, T, Seen).bStopInitiated);
        for (int I = 0; I < 4; ++I) Tick(P, T, Seen);
        assert(P.Record().ActiveOffense == OffenseType::FleeingStop);
        T.SpeedKmh = 0.;
        Tick(P, T, Seen);
        const auto R = Tick(P, T, Seen);
        assert(R.bStopResolved && R.EventId == "police_fleeing_penalty" && R.FineCzk == 3500);
    });
    Run("bounded_counters", [&] {
        PoliceSystem P;
        PoliceRecord Saved;
        Saved.Tickets = std::numeric_limits<int>::max();
        Saved.TotalFinesCzk = std::numeric_limits<int>::max();
        Saved.PenaltyPoints = 11;
        P.RestoreRecord(Saved);
        DriverTelemetry T{480., 1., {0., 0.}, true, true, 80., 50., false, false, 100};
        Tick(P, T, Checkpoint);
        assert(Tick(P, T, Checkpoint).bStopInitiated);
        T.SpeedKmh = 0.;
        Tick(P, T, Checkpoint);
        const auto R = Tick(P, T, Checkpoint);
        assert(R.bStopResolved && R.PointsDelta == 1 && P.Record().PenaltyPoints == 12);
        assert(P.Record().Tickets == std::numeric_limits<int>::max());
        assert(P.Record().TotalFinesCzk == std::numeric_limits<int>::max());
    });
    if (Ran == 0)
    {
        std::cerr << "Unknown regression: " << Selected << '\n';
        return 2;
    }
    std::cout << "PASS QA regressions: " << Ran << '\n';
    return 0;
}

int main(int argc, char** argv)
{
    if (argc > 1) return RunRegressions(argv[1]);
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
    return RunRegressions("");
}
