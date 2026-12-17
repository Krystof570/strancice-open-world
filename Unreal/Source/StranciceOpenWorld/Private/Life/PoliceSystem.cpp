#include "PoliceSystem.h"

#include <algorithm>
#include <cmath>
#include <limits>

namespace Strancice::Life
{
namespace
{
bool FinitePosition(Position2D P)
{
    return std::isfinite(P.X) && std::isfinite(P.Y);
}

bool PatrolHasSight(const PatrolUnit& Unit, Position2D Target, double Range,
                    const std::vector<WitnessSource>& Witnesses)
{
    return std::any_of(Witnesses.begin(), Witnesses.end(), [&](const WitnessSource& W) {
        return W.bIsPolice && W.Id == Unit.Id && W.bHasLineOfSight
            && Distance2D(W.Position, Target) <= Range;
    });
}

int SaturatingAdd(int Value, int Delta)
{
    return static_cast<int>(std::clamp(static_cast<long long>(Value) + Delta, 0LL,
                                       static_cast<long long>(std::numeric_limits<int>::max())));
}

int OffenseSeverity(OffenseType Offense, const DriverTelemetry& Telemetry, const PoliceConfig& Config)
{
    switch (Offense)
    {
        case OffenseType::None: return 0;
        case OffenseType::Speeding:
            return (Telemetry.SpeedKmh - Telemetry.SpeedLimitKmh) >= Config.SeriousSpeedingOverKmh ? 3 : 1;
        case OffenseType::RecklessDriving: return 3;
        case OffenseType::TrafficAccident: return 3;
        case OffenseType::UnlicensedDriving: return 4;
        case OffenseType::HitAndRun: return 5;
        case OffenseType::FleeingStop: return 5;
    }
    return 0;
}

int PriorityRank(OffenseType Offense)
{
    switch (Offense)
    {
        case OffenseType::None: return 0;
        case OffenseType::Speeding: return 1;
        case OffenseType::RecklessDriving: return 2;
        case OffenseType::TrafficAccident: return 3;
        case OffenseType::UnlicensedDriving: return 4;
        case OffenseType::HitAndRun: return 5;
        case OffenseType::FleeingStop: return 6;
    }
    return 0;
}
}

double Distance2D(Position2D A, Position2D B)
{
    return std::hypot(A.X - B.X, A.Y - B.Y);
}

double EffectiveSightRangeMetres(const VisibilityContext& Context)
{
    if (!std::isfinite(Context.BaseSightMetres) || !std::isfinite(Context.FogDensity)
        || !std::isfinite(Context.Rain) || !std::isfinite(Context.Sunlight))
        return 0.0;
    const double Base = std::max(8.0, Context.BaseSightMetres);
    const double FogFactor = std::clamp(1.0 - (Context.FogDensity - 0.006) * 10.5, 0.38, 1.0);
    const double RainFactor = std::clamp(1.0 - Context.Rain * 0.45, 0.55, 1.0);
    double LightFactor = 1.0;
    if (Context.Sunlight < 0.35)
    {
        LightFactor = Context.bHeadlightsOn ? 0.68 : 0.38;
    }
    else if (Context.Sunlight < 0.70)
    {
        LightFactor = 0.85;
    }
    return std::max(8.0, Base * FogFactor * RainFactor * LightFactor);
}

bool PatrolUnit::IsAvailable(double NowMinute) const
{
    return State == PatrolState::Patrolling && NowMinute >= AvailableAtMinute;
}

PoliceSystem::PoliceSystem(PoliceConfig InConfig)
    : Config(InConfig)
{
}

void PoliceSystem::ConfigurePatrols(std::vector<PatrolUnit> InPatrols)
{
    ReleaseEngagingPatrol(0.0, 0.0);
    Reports.clear();
    State.ActiveOffense = OffenseType::None;
    State.Escalation = EscalationLevel::None;
    State.WantedUntilMinute = -1.0;
    Units = std::move(InPatrols);
}

void PoliceSystem::RestoreRecord(const PoliceRecord& Saved)
{
    ReleaseEngagingPatrol(0.0, 0.0);
    Reports.clear();
    State = Saved;
    State.Warnings = std::max(0, State.Warnings);
    State.Tickets = std::max(0, State.Tickets);
    State.TotalFinesCzk = std::max(0, State.TotalFinesCzk);
    State.PenaltyPoints = std::clamp(State.PenaltyPoints, 0, 12);
    if (!std::isfinite(State.LastStopMinute)) State.LastStopMinute = -1000.0;
    State.ActiveOffense = OffenseType::None;
    State.Escalation = EscalationLevel::None;
    State.WantedUntilMinute = -1.0;
}

bool PoliceSystem::IsStopOrPursuitActive() const
{
    return bCheckpointStop || (EngagingPatrol >= 0 && EngagingPatrol < static_cast<int>(Units.size())
        && (Units[EngagingPatrol].State == PatrolState::PullingOver
            || Units[EngagingPatrol].State == PatrolState::Pursuing));
}

OffenseType PoliceSystem::EvaluateDrivingOffense(const DriverTelemetry& Telemetry, int& OutSeverity) const
{
    OutSeverity = 0;
    if (!Telemetry.bInVehicle) return OffenseType::None;

    OffenseType Best = OffenseType::None;
    const auto Consider = [&](OffenseType Candidate)
    {
        const int Severity = OffenseSeverity(Candidate, Telemetry, Config);
        if (PriorityRank(Candidate) > PriorityRank(Best))
        {
            Best = Candidate;
            OutSeverity = Severity;
        }
    };

    if (!Telemetry.bHasLicence && Telemetry.SpeedKmh >= 3.0)
        Consider(OffenseType::UnlicensedDriving);

    const double Over = Telemetry.SpeedKmh - Telemetry.SpeedLimitKmh;
    if (Over >= Config.SpeedToleranceKmh)
        Consider(OffenseType::Speeding);

    if ((Telemetry.bNearPedestriansOrCrossing && Telemetry.SpeedKmh >= Config.RecklessNearPeopleKmh)
        || (Telemetry.bLightsDamagedOrOffAtNight && Telemetry.SpeedKmh >= 15.0))
        Consider(OffenseType::RecklessDriving);

    return Best;
}

bool PoliceSystem::AnyDirectPoliceSight(Position2D Target, const VisibilityContext& Visibility,
                                        const std::vector<WitnessSource>& Witnesses, int& OutPatrolIdx) const
{
    OutPatrolIdx = -1;
    const double Range = EffectiveSightRangeMetres(Visibility);
    for (std::size_t I = 0; I < Units.size(); ++I)
    {
        if (PatrolHasSight(Units[I], Target, Range, Witnesses))
        {
            OutPatrolIdx = static_cast<int>(I);
            return true;
        }
    }
    for (const auto& W : Witnesses)
    {
        const bool bMobile = std::any_of(Units.begin(), Units.end(), [&](const PatrolUnit& U) { return U.Id == W.Id; });
        if (W.bIsPolice && !bMobile && W.bHasLineOfSight && Distance2D(W.Position, Target) <= Range)
            return true;
    }
    return false;
}

bool PoliceSystem::AnyCivilianWitness(Position2D Target, const VisibilityContext& Visibility,
                                      const std::vector<WitnessSource>& Witnesses, Position2D& OutPos) const
{
    const double Range = EffectiveSightRangeMetres(Visibility) * Config.CivilianWitnessRangeScale;
    for (const auto& W : Witnesses)
    {
        if (!W.bIsPolice && W.bHasLineOfSight && Distance2D(W.Position, Target) <= Range)
        {
            OutPos = W.Position;
            return true;
        }
    }
    return false;
}

int PoliceSystem::NearestAvailablePatrol(Position2D Target, double NowMinute) const
{
    int Best = -1;
    double BestDist = std::numeric_limits<double>::infinity();
    for (std::size_t I = 0; I < Units.size(); ++I)
    {
        if (!Units[I].IsAvailable(NowMinute)) continue;
        const double Dist = Distance2D(Units[I].Position, Target);
        if (Dist < BestDist)
        {
            BestDist = Dist;
            Best = static_cast<int>(I);
        }
    }
    return Best;
}

void PoliceSystem::MovePatrolTowards(PatrolUnit& Unit, Position2D Target, double SpeedMps, double DtSeconds) const
{
    const double Dist = Distance2D(Unit.Position, Target);
    if (Dist <= 0.5 || SpeedMps <= 0. || DtSeconds <= 0.)
    {
        Unit.SpeedMps = 0.;
        return;
    }
    const double Step = std::min(Dist, SpeedMps * DtSeconds);
    const double Ratio = Step / Dist;
    Unit.Position.X += (Target.X - Unit.Position.X) * Ratio;
    Unit.Position.Y += (Target.Y - Unit.Position.Y) * Ratio;
    Unit.SpeedMps = SpeedMps;
}

void PoliceSystem::AdvancePatrolRoute(PatrolUnit& Unit, double DtSeconds) const
{
    if (Unit.Route.size() < 2)
    {
        MovePatrolTowards(Unit, Unit.HomePosition, Config.PatrolCruiseSpeedMps, DtSeconds);
        return;
    }
    const Position2D Goal = Unit.Route[Unit.RouteIndex % Unit.Route.size()];
    if (Distance2D(Unit.Position, Goal) <= 1.5)
        Unit.RouteIndex = (Unit.RouteIndex + 1) % Unit.Route.size();
    MovePatrolTowards(Unit, Unit.Route[Unit.RouteIndex % Unit.Route.size()], Config.PatrolCruiseSpeedMps, DtSeconds);
}

void PoliceSystem::ReleaseEngagingPatrol(double NowMinute, double CooldownMinutes)
{
    if (EngagingPatrol >= 0 && EngagingPatrol < static_cast<int>(Units.size()))
    {
        auto& Unit = Units[EngagingPatrol];
        Unit.State = PatrolState::Patrolling;
        Unit.bSirenActive = false;
        Unit.AvailableAtMinute = NowMinute + CooldownMinutes;
        Unit.StateTimerSeconds = 0.;
    }
    EngagingPatrol = -1;
    bCheckpointStop = false;
    ObservedOffense = OffenseType::None;
    DirectNoticeSeconds = 0.;
    CivilianNoticeSeconds = 0.;
    StopProgressSeconds = 0.;
    FleeSeconds = 0.;
    OutOfSightSeconds = 0.;
    bPendingAccidentAtScene = false;
    RecordedSpeedOverKmh = 0.;
}

PoliceEventResult PoliceSystem::ResolveTrafficStop(const DriverTelemetry& Telemetry)
{
    PoliceEventResult Result;
    if (State.ActiveOffense == OffenseType::None) return Result;
    Result.bStopResolved = true;
    Result.PrimaryOffense = State.ActiveOffense;

    const bool bFirstMinorSpeed = State.ActiveOffense == OffenseType::Speeding
        && RecordedSpeedOverKmh < Config.SeriousSpeedingOverKmh
        && State.Warnings == 0 && State.Tickets == 0;

    if (bFirstMinorSpeed)
    {
        State.Warnings = SaturatingAdd(State.Warnings, 1);
        State.Escalation = EscalationLevel::Warning;
        Result.Escalation = EscalationLevel::Warning;
        Result.EventId = "police_warning";
        Result.NoticeCs = "Hlídka PČR: Napomenutí za rychlost. Příště bude pokuta.";
    }
    else if (State.ActiveOffense == OffenseType::UnlicensedDriving)
    {
        State.Tickets = SaturatingAdd(State.Tickets, 1);
        State.Escalation = EscalationLevel::TrafficStop;
        Result.PrimaryOffense = OffenseType::UnlicensedDriving;
        Result.Escalation = EscalationLevel::TrafficStop;
        Result.FineCzk = Config.UnlicensedFineCzk;
        Result.PointsDelta = 4;
        Result.EventId = "driving_without_licence_detected";
        Result.NoticeCs = "Kontrola PČR: Řízení bez oprávnění. Pokuta 5 000 Kč, voláme rodičům.";
    }
    else if (State.ActiveOffense == OffenseType::FleeingStop)
    {
        State.Tickets = SaturatingAdd(State.Tickets, 1);
        State.Escalation = EscalationLevel::Pursuit;
        Result.Escalation = EscalationLevel::Pursuit;
        Result.FineCzk = Config.FleeingFineCzk;
        Result.PointsDelta = 6;
        Result.EventId = "police_fleeing_penalty";
        Result.NoticeCs = "Zásah PČR: Neuposlechnutí výzvy k zastavení. Pokuta 3 500 Kč.";
    }
    else if (State.ActiveOffense == OffenseType::HitAndRun)
    {
        State.Tickets = SaturatingAdd(State.Tickets, 1);
        State.Escalation = EscalationLevel::Pursuit;
        Result.Escalation = EscalationLevel::Pursuit;
        Result.FineCzk = Config.HitAndRunFineCzk;
        Result.PointsDelta = 6;
        Result.EventId = "police_hit_and_run";
        Result.NoticeCs = "Zásah PČR: Ujetí od dopravní nehody. Pokuta 4 500 Kč.";
    }
    else if (State.ActiveOffense == OffenseType::TrafficAccident)
    {
        State.Tickets = SaturatingAdd(State.Tickets, 1);
        State.Escalation = EscalationLevel::Ticket;
        Result.Escalation = EscalationLevel::Ticket;
        Result.FineCzk = Config.AccidentFineCzk;
        Result.PointsDelta = 3;
        Result.EventId = "police_accident_fine";
        Result.NoticeCs = "Kontrola PČR: Vyřešení dopravní nehody. Pokuta 2 000 Kč.";
    }
    else if (State.ActiveOffense == OffenseType::RecklessDriving)
    {
        State.Tickets = SaturatingAdd(State.Tickets, 1);
        State.Escalation = EscalationLevel::Ticket;
        Result.Escalation = EscalationLevel::Ticket;
        Result.FineCzk = Config.RecklessFineCzk;
        Result.PointsDelta = 4;
        Result.EventId = "police_reckless_fine";
        Result.NoticeCs = "Kontrola PČR: Nebezpečná jízda v obci. Pokuta 2 500 Kč.";
    }
    else
    {
        const bool bSerious = RecordedSpeedOverKmh >= Config.SeriousSpeedingOverKmh;
        State.Tickets = SaturatingAdd(State.Tickets, 1);
        State.Escalation = EscalationLevel::Ticket;
        Result.Escalation = EscalationLevel::Ticket;
        Result.FineCzk = bSerious ? Config.SeriousSpeedFineCzk : Config.MinorSpeedFineCzk;
        Result.PointsDelta = bSerious ? 3 : 2;
        Result.EventId = "police_speeding_ticket";
        Result.NoticeCs = bSerious
            ? "Kontrola PČR: Výrazné překročení rychlosti. Pokuta 2 200 Kč."
            : "Kontrola PČR: Překročení rychlosti v obci. Pokuta 800 Kč.";
    }

    if (Result.Escalation >= EscalationLevel::Ticket && Telemetry.VehicleAvgCondition < 35)
    {
        Result.FineCzk += Config.DefectFineCzk;
        Result.NoticeCs += " (+ 500 Kč za nevyhovující stav vozu)";
    }

    State.TotalFinesCzk = SaturatingAdd(State.TotalFinesCzk, Result.FineCzk);
    Result.PointsDelta = std::min(Result.PointsDelta, 12 - State.PenaltyPoints);
    State.PenaltyPoints += Result.PointsDelta;
    if (State.PenaltyPoints >= 12 && Result.PointsDelta > 0)
        Result.NoticeCs += " Dosaženo 12 bodů · ztráta oprávnění.";
    State.LastStopMinute = Telemetry.NowMinute;
    State.WantedUntilMinute = -1.0;
    State.ActiveOffense = OffenseType::None;
    State.Escalation = EscalationLevel::None;
    ReleaseEngagingPatrol(Telemetry.NowMinute, Config.StopCooldownMinutes);
    return Result;
}

PoliceEventResult PoliceSystem::ReportAccident(const AccidentReport& Accident, const VisibilityContext& Visibility,
                                               const std::vector<WitnessSource>& Witnesses)
{
    PoliceEventResult Result;
    if (!Accident.bPlayerDriving || !std::isfinite(Accident.NowMinute) || Accident.NowMinute < 0.0
        || !FinitePosition(Accident.Location) || !std::isfinite(Accident.ImpactKmh) || Accident.ImpactKmh < 0.0
        || (Accident.ImpactKmh < 12.0 && !Accident.bHitPedestrianOrTraffic))
        return Result;

    int PatrolIdx = -1;
    Position2D WitnessPos{};
    const bool bDirectPolice = AnyDirectPoliceSight(Accident.Location, Visibility, Witnesses, PatrolIdx);
    const bool bCivilian = !bDirectPolice && AnyCivilianWitness(Accident.Location, Visibility, Witnesses, WitnessPos);

    if (!bDirectPolice && !bCivilian)
    {
        // Unwitnessed crash: police do NOT know about it.
        return Result;
    }

    if (EngagingPatrol >= 0 || bCheckpointStop)
    {
        // A witnessed crash may upgrade the current offence, but must not replace its patrol.
        if (PriorityRank(OffenseType::TrafficAccident) > PriorityRank(State.ActiveOffense))
        {
            State.ActiveOffense = OffenseType::TrafficAccident;
            if (EngagingPatrol >= 0 && Units[EngagingPatrol].State == PatrolState::Investigating)
            {
                bPendingAccidentAtScene = true;
                AccidentScene = Accident.Location;
                Units[EngagingPatrol].TargetPosition = Accident.Location;
            }
            StopProgressSeconds = 0.0;
            Result.bDetectionChanged = true;
            Result.PrimaryOffense = State.ActiveOffense;
            Result.Escalation = State.Escalation;
        }
        return Result;
    }

    // Repeated collision callbacks describe one pending incident, not multiple fines.
    Reports.erase(std::remove_if(Reports.begin(), Reports.end(), [&](const PendingReport& R) {
        return Accident.NowMinute >= R.ExpiresAtMinute;
    }), Reports.end());
    if (!Reports.empty()) return Result;

    if (bDirectPolice && PatrolIdx >= 0 && Units[PatrolIdx].IsAvailable(Accident.NowMinute))
    {
        bPendingAccidentAtScene = true;
        AccidentScene = Accident.Location;
        State.ActiveOffense = OffenseType::TrafficAccident;
        EngagingPatrol = PatrolIdx;
        Units[PatrolIdx].State = PatrolState::PullingOver;
        Units[PatrolIdx].TargetPosition = Accident.Location;
        Units[PatrolIdx].bSirenActive = true;
        State.Escalation = EscalationLevel::TrafficStop;
        State.WantedUntilMinute = Accident.NowMinute + 20.0;
        Result.bDetectionChanged = true;
        Result.bStopInitiated = true;
        Result.bTriggerSiren = true;
        Result.SirenPosition = Units[PatrolIdx].Position;
        Result.PrimaryOffense = OffenseType::TrafficAccident;
        Result.Escalation = EscalationLevel::TrafficStop;
        Result.NoticeCs = "Hlídka PČR viděla nehodu · zůstaň na místě ke kontrole.";
        return Result;
    }

    // Civilian witness calls dispatch; dispatch sends an available patrol if one exists.
    const int Dispatched = NearestAvailablePatrol(Accident.Location, Accident.NowMinute);
    if (Dispatched >= 0)
    {
        bPendingAccidentAtScene = true;
        AccidentScene = Accident.Location;
        State.ActiveOffense = OffenseType::TrafficAccident;
        EngagingPatrol = Dispatched;
        Units[Dispatched].State = PatrolState::Investigating;
        Units[Dispatched].TargetPosition = Accident.Location;
        Units[Dispatched].bSirenActive = Accident.bHitPedestrianOrTraffic;
        State.Escalation = EscalationLevel::TrafficStop;
        State.WantedUntilMinute = Accident.NowMinute + 15.0;
        Result.bDetectionChanged = true;
        Result.bTriggerSiren = Accident.bHitPedestrianOrTraffic;
        Result.SirenPosition = Units[Dispatched].Position;
        Result.PrimaryOffense = OffenseType::TrafficAccident;
        Result.Escalation = EscalationLevel::TrafficStop;
        Result.NoticeCs = "Svědek nahlásil nehodu · hlídka PČR vyjela na místo.";
    }
    else if (bDirectPolice && PatrolIdx < 0)
    {
        bCheckpointStop = true;
        State.ActiveOffense = OffenseType::TrafficAccident;
        State.Escalation = EscalationLevel::TrafficStop;
        State.WantedUntilMinute = Accident.NowMinute + 10.0;
        Result.bDetectionChanged = true;
        Result.bStopInitiated = true;
        Result.PrimaryOffense = State.ActiveOffense;
        Result.Escalation = State.Escalation;
    }
    else
    {
        Reports.push_back({Accident.Location, OffenseType::TrafficAccident, Accident.NowMinute,
                           Accident.NowMinute + Config.ReportExpiryMinutes, true});
    }
    return Result;
}

PoliceEventResult PoliceSystem::Step(const DriverTelemetry& Telemetry, const VisibilityContext& Visibility,
                                     const std::vector<WitnessSource>& Witnesses)
{
    PoliceEventResult Result;
    if (!std::isfinite(Telemetry.DtSeconds) || Telemetry.DtSeconds <= 0.0
        || !std::isfinite(Telemetry.NowMinute) || Telemetry.NowMinute < 0.0
        || !FinitePosition(Telemetry.PlayerPosition) || !std::isfinite(Telemetry.SpeedKmh)
        || Telemetry.SpeedKmh < 0.0 || !std::isfinite(Telemetry.SpeedLimitKmh) || Telemetry.SpeedLimitKmh <= 0.0)
        return Result;
    const double Dt = std::min(Telemetry.DtSeconds, 5.0);

    // Expire stale dispatch reports
    Reports.erase(std::remove_if(Reports.begin(), Reports.end(), [&](const PendingReport& R) {
        return Telemetry.NowMinute >= R.ExpiresAtMinute;
    }), Reports.end());

    // Advance background patrols
    for (int I = 0; I < static_cast<int>(Units.size()); ++I)
    {
        if (I == EngagingPatrol) continue;
        AdvancePatrolRoute(Units[I], Dt);
    }

    // Expire wanted window if inactive
    if (State.WantedUntilMinute >= 0.0 && Telemetry.NowMinute >= State.WantedUntilMinute && EngagingPatrol < 0)
    {
        State.WantedUntilMinute = -1.0;
        State.ActiveOffense = OffenseType::None;
        State.Escalation = EscalationLevel::None;
        ReleaseEngagingPatrol(Telemetry.NowMinute, 0.0);
    }

    // Dispatch a queued, unexpired crash as soon as a patrol is available.
    if (EngagingPatrol < 0 && !bCheckpointStop && !Reports.empty())
    {
        const PendingReport Report = Reports.front();
        const int Dispatched = NearestAvailablePatrol(Report.Location, Telemetry.NowMinute);
        if (Dispatched >= 0)
        {
            Reports.erase(Reports.begin());
            EngagingPatrol = Dispatched;
            auto& Patrol = Units[Dispatched];
            Patrol.State = PatrolState::Investigating;
            Patrol.TargetPosition = Report.Location;
            bPendingAccidentAtScene = Report.bHasAccident;
            AccidentScene = Report.Location;
            State.ActiveOffense = Report.Offense;
            State.Escalation = EscalationLevel::TrafficStop;
            State.WantedUntilMinute = Telemetry.NowMinute + 15.0;
            Result.bDetectionChanged = true;
            Result.PrimaryOffense = State.ActiveOffense;
            Result.Escalation = State.Escalation;
            return Result;
        }
    }

    int SightPatrolIdx = -1;
    const bool bDirectPolice = AnyDirectPoliceSight(Telemetry.PlayerPosition, Visibility, Witnesses, SightPatrolIdx);

    // Static checkpoint witness resolution when no mobile patrol actor is engaged
    if (bCheckpointStop)
    {
        if (bDirectPolice && (!Telemetry.bInVehicle || Telemetry.SpeedKmh < 3.0))
        {
            StopProgressSeconds += Dt;
            if (StopProgressSeconds >= Config.PullOverHoldSeconds)
                return ResolveTrafficStop(Telemetry);
        }
        else
        {
            StopProgressSeconds = 0.;
        }
        return Result;
    }

    // Handle active patrol engagement (Investigating, PullingOver, Pursuing)
    if (EngagingPatrol >= 0 && EngagingPatrol < static_cast<int>(Units.size()))
    {
        auto& Patrol = Units[EngagingPatrol];
        const bool bEngagedSight = PatrolHasSight(Patrol, Telemetry.PlayerPosition,
                                                 EffectiveSightRangeMetres(Visibility), Witnesses);

        if (Patrol.State == PatrolState::Investigating)
        {
            MovePatrolTowards(Patrol, Patrol.TargetPosition, Config.PatrolRespondSpeedMps, Dt);
            if (bPendingAccidentAtScene && Distance2D(Telemetry.PlayerPosition, AccidentScene) > 45.0
                && !bEngagedSight)
            {
                // Player left accident scene before patrol arrived -> upgrades to HitAndRun if patrol arrives
                if (Distance2D(Patrol.Position, AccidentScene) <= 12.0)
                {
                    State.ActiveOffense = OffenseType::HitAndRun;
                    State.Escalation = EscalationLevel::Pursuit;
                    State.WantedUntilMinute = Telemetry.NowMinute + 25.0;
                    Patrol.State = PatrolState::Pursuing;
                    Patrol.bSirenActive = true;
                    Result.bEscalatedToPursuit = true;
                    Result.bTriggerSiren = true;
                    Result.SirenPosition = Patrol.Position;
                    Result.PrimaryOffense = OffenseType::HitAndRun;
                    Result.Escalation = EscalationLevel::Pursuit;
                    Result.NoticeCs = "PČR zjistila ujetí od nehody · hlídka pátrá v okolí.";
                    return Result;
                }
            }
            if (bEngagedSight)
            {
                Patrol.State = PatrolState::PullingOver;
                Patrol.TargetPosition = Telemetry.PlayerPosition;
                Patrol.bSirenActive = true;
                State.Escalation = EscalationLevel::TrafficStop;
                Result.bStopInitiated = true;
                Result.bTriggerSiren = true;
                Result.SirenPosition = Patrol.Position;
                Result.PrimaryOffense = State.ActiveOffense;
                Result.Escalation = EscalationLevel::TrafficStop;
                Result.NoticeCs = "Hlídka PČR dorazila · zastav ke kontrole.";
                return Result;
            }
            if (Distance2D(Patrol.Position, Patrol.TargetPosition) <= 4.0)
            {
                // Nobody at scene and player wasn't spotted -> patrol clears
                ReleaseEngagingPatrol(Telemetry.NowMinute, 3.0);
                State.ActiveOffense = OffenseType::None;
                State.Escalation = EscalationLevel::None;
                State.WantedUntilMinute = -1.0;
            }
            return Result;
        }

        if (Patrol.State == PatrolState::PullingOver)
        {
            const double Dist = Distance2D(Patrol.Position, Telemetry.PlayerPosition);
            if (bEngagedSight) Patrol.TargetPosition = Telemetry.PlayerPosition;
            if (Distance2D(Patrol.Position, Patrol.TargetPosition) > 10.0)
                MovePatrolTowards(Patrol, Patrol.TargetPosition, Config.PatrolRespondSpeedMps, Dt);

            const bool bStopped = !Telemetry.bInVehicle || Telemetry.SpeedKmh < 3.0;
            if (bStopped && Dist <= Config.PullOverMaxDistanceMetres && bEngagedSight)
            {
                StopProgressSeconds += Dt;
                FleeSeconds = 0.;
                if (StopProgressSeconds >= Config.PullOverHoldSeconds)
                    return ResolveTrafficStop(Telemetry);
            }
            else if (Telemetry.bInVehicle && (!bEngagedSight || Telemetry.SpeedKmh >= Config.FleeTriggerSpeedKmh
                                               || Dist > Config.FleeTriggerDistanceMetres))
            {
                StopProgressSeconds = 0.;
                FleeSeconds += Dt;
                if (FleeSeconds >= Config.FleeGraceSeconds)
                {
                    Patrol.State = PatrolState::Pursuing;
                    Patrol.bSirenActive = true;
                    State.ActiveOffense = OffenseType::FleeingStop;
                    State.Escalation = EscalationLevel::Pursuit;
                    State.WantedUntilMinute = Telemetry.NowMinute + 25.0;
                    Result.bEscalatedToPursuit = true;
                    Result.bTriggerSiren = true;
                    Result.SirenPosition = Patrol.Position;
                    Result.PrimaryOffense = OffenseType::FleeingStop;
                    Result.Escalation = EscalationLevel::Pursuit;
                    Result.NoticeCs = "Hlídka PČR: Zastavte vozidlo! Zahájeno pronásledování.";
                }
            }
            else
            {
                StopProgressSeconds = 0.0;
                FleeSeconds = 0.0;
            }
            return Result;
        }

        if (Patrol.State == PatrolState::Pursuing)
        {
            const double Dist = Distance2D(Patrol.Position, Telemetry.PlayerPosition);
            if (bEngagedSight)
            {
                Patrol.TargetPosition = Telemetry.PlayerPosition;
                OutOfSightSeconds = 0.;
                if (Dist > 9.0)
                    MovePatrolTowards(Patrol, Telemetry.PlayerPosition, Config.PatrolPursuitSpeedMps, Dt);

                if (Dist <= 16.0 && (!Telemetry.bInVehicle || Telemetry.SpeedKmh < 3.0))
                {
                    StopProgressSeconds += Dt;
                    if (StopProgressSeconds >= Config.PullOverHoldSeconds)
                        return ResolveTrafficStop(Telemetry);
                }
                else
                {
                    StopProgressSeconds = 0.;
                }
            }
            else
            {
                // Player broke line of sight / distance: patrol searches last known area
                MovePatrolTowards(Patrol, Patrol.TargetPosition, Config.PatrolRespondSpeedMps, Dt);
                StopProgressSeconds = 0.0;
                OutOfSightSeconds += Dt;
                if (OutOfSightSeconds >= Config.EscapeOutOfSightSeconds
                    && (Dist >= Config.EscapeDistanceMetres || OutOfSightSeconds >= 2.0 * Config.EscapeOutOfSightSeconds))
                {
                    Result.bEscaped = true;
                    Result.PrimaryOffense = State.ActiveOffense;
                    Result.NoticeCs = "Hlídka ztratila kontakt a vrací se na stanoviště.";
                    ReleaseEngagingPatrol(Telemetry.NowMinute, Config.StopCooldownMinutes * 0.5);
                    State.ActiveOffense = OffenseType::None;
                    State.Escalation = EscalationLevel::None;
                    State.WantedUntilMinute = -1.0;
                }
            }
            return Result;
        }
    }

    // Cooldown between regular traffic stops
    if (State.LastStopMinute >= 0.0 && (Telemetry.NowMinute - State.LastStopMinute) < Config.StopCooldownMinutes)
    {
        DirectNoticeSeconds = 0.;
        CivilianNoticeSeconds = 0.;
        RecordedSpeedOverKmh = 0.;
        ObservedOffense = OffenseType::None;
        return Result;
    }

    int Severity = 0;
    const OffenseType Offense = EvaluateDrivingOffense(Telemetry, Severity);
    if (Offense != ObservedOffense || Offense == OffenseType::None)
    {
        DirectNoticeSeconds = 0.;
        CivilianNoticeSeconds = 0.;
        RecordedSpeedOverKmh = 0.;
        ObservedOffense = Offense;
    }
    if (Offense == OffenseType::None) return Result;

    if (bDirectPolice)
    {
        if (CivilianNoticeSeconds > 0.) RecordedSpeedOverKmh = 0.;
        CivilianNoticeSeconds = 0.;
        RecordedSpeedOverKmh = std::max(RecordedSpeedOverKmh, Telemetry.SpeedKmh - Telemetry.SpeedLimitKmh);
        DirectNoticeSeconds += Dt;
        if (DirectNoticeSeconds >= Config.DirectDetectionSeconds)
        {
            DirectNoticeSeconds = 0.;
            const int PatrolIdx = SightPatrolIdx >= 0 ? SightPatrolIdx
                : NearestAvailablePatrol(Telemetry.PlayerPosition, Telemetry.NowMinute);
            if (PatrolIdx >= 0 && Units[PatrolIdx].IsAvailable(Telemetry.NowMinute))
            {
                State.ActiveOffense = Offense;
                const bool bPatrolAlreadyNear = SightPatrolIdx >= 0;
                EngagingPatrol = PatrolIdx;
                Units[PatrolIdx].State = bPatrolAlreadyNear ? PatrolState::PullingOver : PatrolState::Investigating;
                Units[PatrolIdx].TargetPosition = Telemetry.PlayerPosition;
                Units[PatrolIdx].bSirenActive = bPatrolAlreadyNear;
                State.Escalation = Severity >= 3 ? EscalationLevel::TrafficStop : EscalationLevel::Ticket;
                State.WantedUntilMinute = Telemetry.NowMinute + 20.0;
                Result.bDetectionChanged = true;
                Result.bStopInitiated = bPatrolAlreadyNear;
                Result.bTriggerSiren = bPatrolAlreadyNear;
                Result.SirenPosition = Units[PatrolIdx].Position;
                Result.PrimaryOffense = Offense;
                Result.Escalation = State.Escalation;
                Result.NoticeCs = !bPatrolAlreadyNear
                    ? "Kontrolní bod nahlásil přestupek · hlídka PČR vyjela."
                    : Offense == OffenseType::UnlicensedDriving
                    ? "Hlídka PČR · zastav ke kontrole (podezření na řízení bez oprávnění)."
                    : Offense == OffenseType::Speeding
                    ? "Hlídka PČR · překročil/a jsi rychlost, zastav u kraje."
                    : "Hlídka PČR · nebezpečná jízda, zastav vozidlo.";
            }
            else if (SightPatrolIdx < 0)
            {
                // Static checkpoint witness without mobile patrol nearby: create short stop request if near checkpoint
                bCheckpointStop = true;
                State.ActiveOffense = Offense;
                State.Escalation = EscalationLevel::TrafficStop;
                State.WantedUntilMinute = Telemetry.NowMinute + 10.0;
                Result.bDetectionChanged = true;
                Result.bStopInitiated = true;
                Result.bTriggerSiren = true;
                Result.SirenPosition = Telemetry.PlayerPosition;
                Result.PrimaryOffense = Offense;
                Result.Escalation = EscalationLevel::TrafficStop;
                Result.NoticeCs = "Kontrolní bod · zastav v dohledu hlídky.";
            }
            else RecordedSpeedOverKmh = 0.;
        }
        return Result;
    }

    if (DirectNoticeSeconds > 0.) RecordedSpeedOverKmh = 0.;
    DirectNoticeSeconds = 0.;

    // Civilian witnesses only report serious offenses (reckless / high speeding / unlicensed youth) when a patrol is available
    Position2D WitnessPos{};
    if (Severity >= 3 && AnyCivilianWitness(Telemetry.PlayerPosition, Visibility, Witnesses, WitnessPos))
    {
        RecordedSpeedOverKmh = std::max(RecordedSpeedOverKmh, Telemetry.SpeedKmh - Telemetry.SpeedLimitKmh);
        CivilianNoticeSeconds += Dt;
        if (CivilianNoticeSeconds >= Config.CivilianReportDelaySeconds)
        {
            CivilianNoticeSeconds = 0.;
            const int PatrolIdx = NearestAvailablePatrol(Telemetry.PlayerPosition, Telemetry.NowMinute);
            if (PatrolIdx >= 0)
            {
                EngagingPatrol = PatrolIdx;
                Units[PatrolIdx].State = PatrolState::Investigating;
                Units[PatrolIdx].TargetPosition = Telemetry.PlayerPosition;
                Units[PatrolIdx].bSirenActive = false;
                State.ActiveOffense = Offense;
                State.Escalation = EscalationLevel::TrafficStop;
                State.WantedUntilMinute = Telemetry.NowMinute + 12.0;
                Result.bDetectionChanged = true;
                Result.PrimaryOffense = Offense;
                Result.Escalation = EscalationLevel::TrafficStop;
                Result.NoticeCs = "Občan nahlásil nebezpečnou jízdu · hlídka vyjela do oblasti.";
            }
            else RecordedSpeedOverKmh = 0.;
        }
    }
    else
    {
        CivilianNoticeSeconds = 0.;
        RecordedSpeedOverKmh = 0.;
    }
    return Result;
}
}
