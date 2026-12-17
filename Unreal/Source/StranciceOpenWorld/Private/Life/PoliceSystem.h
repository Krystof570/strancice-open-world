#pragma once

#include <string>
#include <vector>

namespace Strancice::Life
{
struct Position2D
{
    double X = 0.;
    double Y = 0.;
};

double Distance2D(Position2D A, Position2D B);

enum class OffenseType
{
    None,
    Speeding,
    UnlicensedDriving,
    TrafficAccident,
    RecklessDriving,
    FleeingStop,
    HitAndRun
};

enum class EscalationLevel
{
    None = 0,
    Warning = 1,
    Ticket = 2,
    TrafficStop = 3,
    Pursuit = 4
};

enum class PatrolState
{
    Patrolling,
    Investigating,
    PullingOver,
    Pursuing,
    Cooldown
};

struct VisibilityContext
{
    double FogDensity = 0.006;
    double Sunlight = 1.0;
    double Rain = 0.0;
    bool bHeadlightsOn = true;
    double BaseSightMetres = 42.0;
};

double EffectiveSightRangeMetres(const VisibilityContext& Context);

struct WitnessSource
{
    int Id = 0;
    Position2D Position;
    bool bIsPolice = false;
    bool bHasLineOfSight = true;
};

struct PatrolUnit
{
    int Id = 0;
    Position2D Position;
    Position2D HomePosition;
    Position2D TargetPosition;
    std::vector<Position2D> Route;
    std::size_t RouteIndex = 0;
    PatrolState State = PatrolState::Patrolling;
    double SpeedMps = 0.;
    double AvailableAtMinute = 0.;
    double StateTimerSeconds = 0.;
    bool bSirenActive = false;

    bool IsAvailable(double NowMinute) const;
};

struct DriverTelemetry
{
    double NowMinute = 0.;
    double DtSeconds = 1.;
    Position2D PlayerPosition;
    bool bInVehicle = false;
    bool bHasLicence = true;
    double SpeedKmh = 0.;
    double SpeedLimitKmh = 50.;
    bool bNearPedestriansOrCrossing = false;
    bool bLightsDamagedOrOffAtNight = false;
    int VehicleAvgCondition = 100;
};

struct AccidentReport
{
    double NowMinute = 0.;
    Position2D Location;
    double ImpactKmh = 0.;
    bool bHitPedestrianOrTraffic = false;
    bool bPlayerDriving = true;
};

struct PoliceConfig
{
    double SpeedToleranceKmh = 8.0;
    double SeriousSpeedingOverKmh = 25.0;
    double RecklessNearPeopleKmh = 38.0;
    double CivilianWitnessRangeScale = 0.78;
    double CivilianReportDelaySeconds = 4.0;
    double DirectDetectionSeconds = 2.0;
    double PullOverHoldSeconds = 2.0;
    double PullOverMaxDistanceMetres = 26.0;
    double FleeTriggerDistanceMetres = 34.0;
    double FleeTriggerSpeedKmh = 18.0;
    double FleeGraceSeconds = 3.5;
    double EscapeDistanceMetres = 135.0;
    double EscapeOutOfSightSeconds = 18.0;
    double PatrolCruiseSpeedMps = 8.5;
    double PatrolRespondSpeedMps = 12.5;
    double PatrolPursuitSpeedMps = 16.5;
    double StopCooldownMinutes = 12.0;
    double ReportExpiryMinutes = 6.0;
    int MinorSpeedFineCzk = 800;
    int SeriousSpeedFineCzk = 2200;
    int RecklessFineCzk = 2500;
    int AccidentFineCzk = 2000;
    int HitAndRunFineCzk = 4500;
    int UnlicensedFineCzk = 5000;
    int FleeingFineCzk = 3500;
    int DefectFineCzk = 500;
};

struct PoliceRecord
{
    int Warnings = 0;
    int Tickets = 0;
    int PenaltyPoints = 0;
    int TotalFinesCzk = 0;
    double LastStopMinute = -1000.0;
    double WantedUntilMinute = -1.0;
    OffenseType ActiveOffense = OffenseType::None;
    EscalationLevel Escalation = EscalationLevel::None;
};

struct PoliceEventResult
{
    bool bDetectionChanged = false;
    bool bTriggerSiren = false;
    Position2D SirenPosition;
    bool bStopInitiated = false;
    bool bStopResolved = false;
    bool bEscalatedToPursuit = false;
    bool bEscaped = false;
    OffenseType PrimaryOffense = OffenseType::None;
    EscalationLevel Escalation = EscalationLevel::None;
    int FineCzk = 0;
    int PointsDelta = 0;
    std::string EventId;
    std::string NoticeCs;
};

class PoliceSystem
{
public:
    explicit PoliceSystem(PoliceConfig InConfig = {});

    void ConfigurePatrols(std::vector<PatrolUnit> InPatrols);
    void RestoreRecord(const PoliceRecord& Saved);
    const PoliceRecord& Record() const { return State; }
    const std::vector<PatrolUnit>& Patrols() const { return Units; }

    PoliceEventResult Step(const DriverTelemetry& Telemetry, const VisibilityContext& Visibility,
                           const std::vector<WitnessSource>& Witnesses);

    PoliceEventResult ReportAccident(const AccidentReport& Accident, const VisibilityContext& Visibility,
                                     const std::vector<WitnessSource>& Witnesses);

    bool IsStopOrPursuitActive() const;
    int ActivePatrolIndex() const { return EngagingPatrol; }

private:
    struct PendingReport
    {
        Position2D Location;
        OffenseType Offense = OffenseType::None;
        double ReportedAtMinute = 0.;
        double ExpiresAtMinute = 0.;
        bool bHasAccident = false;
    };

    PoliceConfig Config;
    PoliceRecord State;
    std::vector<PatrolUnit> Units;
    std::vector<PendingReport> Reports;
    int EngagingPatrol = -1;
    bool bCheckpointStop = false;
    OffenseType ObservedOffense = OffenseType::None;
    double DirectNoticeSeconds = 0.;
    double CivilianNoticeSeconds = 0.;
    double StopProgressSeconds = 0.;
    double FleeSeconds = 0.;
    double OutOfSightSeconds = 0.;
    bool bPendingAccidentAtScene = false;
    Position2D AccidentScene;
    double RecordedSpeedOverKmh = 0.;

    OffenseType EvaluateDrivingOffense(const DriverTelemetry& Telemetry, int& OutSeverity) const;
    bool AnyDirectPoliceSight(Position2D Target, const VisibilityContext& Visibility,
                              const std::vector<WitnessSource>& Witnesses, int& OutPatrolIdx) const;
    bool AnyCivilianWitness(Position2D Target, const VisibilityContext& Visibility,
                            const std::vector<WitnessSource>& Witnesses, Position2D& OutPos) const;
    int NearestAvailablePatrol(Position2D Target, double NowMinute) const;
    void MovePatrolTowards(PatrolUnit& Unit, Position2D Target, double SpeedMps, double DtSeconds) const;
    void AdvancePatrolRoute(PatrolUnit& Unit, double DtSeconds) const;
    PoliceEventResult ResolveTrafficStop(const DriverTelemetry& Telemetry);
    void ReleaseEngagingPatrol(double NowMinute, double CooldownMinutes);
};
}
