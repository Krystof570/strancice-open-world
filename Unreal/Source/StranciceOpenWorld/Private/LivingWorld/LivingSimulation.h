#pragma once

// Engine-independent, metre-based simulation. UE only provides real obstacles and presentation.
#include <cstddef>
#include <map>
#include <vector>

namespace Strancice::Living
{
struct Point
{
    double X = 0, Y = 0, Z = 0;
};

Point operator+(Point A, Point B);
Point operator-(Point A, Point B);
Point operator*(Point A, double Factor);
double Distance(Point A, Point B);

struct Waypoint
{
    Point Position;
    double Limit = 0; // m/s for cars
    bool Crossing = false; // applies to the segment starting at this point
    unsigned Junction = 0;
    int Priority = 0;
};

struct JunctionApproach
{
    unsigned Id = 0;
    int Priority = 0;
    double Ahead = 0.;
};

class Route
{
public:
    explicit Route(std::vector<Waypoint> Points = {});
    double Length() const;
    Point At(double DistanceAlong) const;
    Point Direction(double DistanceAlong) const;
    bool IsCrossing(double DistanceAlong) const;
    Point CrossingCentre(double DistanceAlong) const;
    double SpeedLimit(double DistanceAlong) const;
    double Project(Point Position) const;
    JunctionApproach JunctionWithin(double Along, double Range) const;
    const std::vector<Waypoint>& Points() const { return Knots; }

private:
    std::size_t Segment(double DistanceAlong) const;
    std::vector<Waypoint> Knots;
    std::vector<double> Distances;
};

struct WalkEdge
{
    std::size_t A, B;
    Point Portal;
    bool HasPortal = false;
    bool Crossing = false;
};

Route FindWalkRoute(const std::vector<Point>& Nodes, const std::vector<WalkEdge>& Edges,
                    std::size_t Start, std::size_t End);

struct TransitSchedule
{
    double First = 360., Last = 1320., Headway = 24., Travel = 16., Dwell = 4.;
    double Intermediate = 0.; // zero for the two-stop shuttle, positive for a through service
};

struct TransitFrame
{
    bool Present = false, Reverse = false, Boarding = false;
    double Progress = 0., Arrival = -1.;
    int Stop = -1, Passengers = 0;
};

TransitFrame TransitAt(const TransitSchedule& Schedule, double Minute);
double NextTransitVisit(const TransitSchedule& Schedule, double Minute, int Stop);

struct Commute
{
    Route Outbound, Inbound;
    double DepartureMinute = 450;
    double ReturnMinute = 1020;
};

struct Configuration
{
    int Pedestrians = 20;
    int Cars = 8;
    unsigned Seed = 12349;
    double ActivationRadius = 160;
    double StartMinute = 470;
};

enum class Motion { Parked, Merging, Moving, Yielding, Waiting, Crossing, Parking };

struct Person
{
    Point Position, Forward, CrossingPoint;
    Motion State = Motion::Waiting;
    double Speed = 0, Along = 0, Pause = 0;
    unsigned Style = 0;
    std::size_t Trip = 0;
    bool Backward = false, Active = false, CrossingRequested = false;
};

struct Car
{
    Point Position, Forward;
    Motion State = Motion::Moving;
    double Speed = 0, Along = 0, BayProgress = 0, Pause = 0, Driver = 1;
    unsigned Style = 0;
    bool Active = false;
    std::size_t Trip = 0; // 0 is the original pilot and its parking bay
    double YieldSeconds = 0.;
};

struct Obstacle
{
    Point Position;
    double Radius = 0;
};

class Simulation
{
public:
    static constexpr double StepSeconds = .1;
    Simulation(Route Loop, std::vector<Commute> Commutes, Route Parking, Configuration Settings,
               std::vector<Route> RoadTrips = {});
    void Step(Point Observer, const std::vector<Obstacle>& External);
    void SetWorldMinute(double Minute) { WorldMinute = Minute; }
    const std::vector<Person>& People() const { return Residents; }
    const std::vector<Car>& Cars() const { return Traffic; }
    const Route& Road() const { return Loop; }
    const std::vector<Route>& Roads() const { return RoadTrips; }
    const std::vector<Commute>& Trips() const { return Commutes; }

private:
    bool Blocked(Point Position, Point Heading, double LookAhead, double Radius,
                 const std::vector<Obstacle>& Objects) const;
    const Route& CarRoute(const Car& Vehicle) const;
    bool InRange(const Car& Vehicle, std::size_t Index, Point Observer) const;
    void ReserveJunctions(Point Observer);
    double MinuteOfDay() const;
    unsigned Random();
    void StepPerson(std::size_t Index, Point Observer, const std::vector<Obstacle>& External);
    void StepCar(std::size_t Index, Point Observer, const std::vector<Obstacle>& External,
                 const std::vector<Car>& Previous);

    Route Loop, Parking;
    std::vector<Route> RoadTrips;
    std::vector<Commute> Commutes;
    Configuration Settings;
    std::vector<Person> Residents, PreviousResidents;
    std::vector<Car> Traffic, PreviousTraffic;
    unsigned State;
    unsigned Ticks = 0;
    int BayOwner = -1;
    double BayAt = 0;
    double WorldMinute = -1.;
    std::map<unsigned, std::size_t> JunctionOwners;
};
}
