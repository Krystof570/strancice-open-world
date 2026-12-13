#include "LivingSimulation.h"

#include <algorithm>
#include <cmath>
#include <functional>
#include <limits>
#include <queue>
#include <utility>

namespace Strancice::Living
{
namespace
{
double Dot(Point A, Point B) { return A.X * B.X + A.Y * B.Y; }
Point Unit(Point V)
{
    const double Length = std::hypot(V.X, V.Y);
    return Length > .0001 ? Point{V.X / Length, V.Y / Length, 0} : Point{1, 0, 0};
}
Point Right(Point V) { return {-V.Y, V.X, 0}; }
bool InFront(Point From, Point Forward, Point Other, double Range, double Width)
{
    const Point Delta = Other - From;
    const double Along = Dot(Delta, Forward);
    return std::abs(Delta.Z) < 2.2 && Along >= -.2 && Along < Range
        && std::abs(Dot(Delta, Right(Forward))) < Width;
}
}

Point operator+(Point A, Point B) { return {A.X + B.X, A.Y + B.Y, A.Z + B.Z}; }
Point operator-(Point A, Point B) { return {A.X - B.X, A.Y - B.Y, A.Z - B.Z}; }
Point operator*(Point A, double Factor) { return {A.X * Factor, A.Y * Factor, A.Z * Factor}; }
double Distance(Point A, Point B) { return std::hypot(A.X - B.X, A.Y - B.Y); }

Route::Route(std::vector<Waypoint> Points) : Knots(std::move(Points))
{
    if (Knots.empty()) return;
    Distances.push_back(0);
    for (std::size_t Index = 1; Index < Knots.size(); ++Index)
        Distances.push_back(Distances.back() + Distance(Knots[Index - 1].Position, Knots[Index].Position));
}

double Route::Length() const { return Distances.empty() ? 0 : Distances.back(); }

std::size_t Route::Segment(double Metres) const
{
    if (Distances.size() < 2) return 0;
    const auto Next = std::upper_bound(Distances.begin(), Distances.end(), std::clamp(Metres, 0., Length()));
    return std::min(static_cast<std::size_t>(Next - Distances.begin() - 1), Distances.size() - 2);
}

Point Route::At(double Metres) const
{
    if (Knots.size() < 2) return Knots.empty() ? Point{} : Knots.front().Position;
    const auto I = Segment(Metres);
    const double Span = Distances[I + 1] - Distances[I];
    const double Alpha = Span > 0 ? (std::clamp(Metres, 0., Length()) - Distances[I]) / Span : 0.;
    return Knots[I].Position + (Knots[I + 1].Position - Knots[I].Position) * Alpha;
}

Point Route::Direction(double Metres) const
{
    return Unit(At(std::min(Metres + .40, Length())) - At(std::max(0., Metres - .15)));
}

bool Route::IsCrossing(double Metres) const { return !Knots.empty() && Knots[Segment(Metres)].Crossing; }
double Route::SpeedLimit(double Metres) const { return Knots.empty() ? 0 : Knots[Segment(Metres)].Limit; }

Point Route::CrossingCentre(double Metres) const
{
    if (Knots.size() < 2) return At(Metres);
    const auto I = Segment(Metres);
    return (Knots[I].Position + Knots[I + 1].Position) * .5;
}

double Route::Project(Point Position) const
{
    double Best = std::numeric_limits<double>::infinity(), Result = 0;
    for (std::size_t I = 1; I < Knots.size(); ++I)
    {
        const Point A = Knots[I - 1].Position;
        const Point Delta = Knots[I].Position - A;
        const double Square = Dot(Delta, Delta);
        if (Square == 0) continue;
        const double T = std::clamp(Dot(Position - A, Delta) / Square, 0., 1.);
        const double Error = Distance(Position, A + Delta * T);
        if (Error < Best)
        {
            Best = Error;
            Result = Distances[I - 1] + T * std::sqrt(Square);
        }
    }
    return Result;
}

Route FindWalkRoute(const std::vector<Point>& Nodes, const std::vector<WalkEdge>& Edges,
                    std::size_t Start, std::size_t End)
{
    if (Start >= Nodes.size() || End >= Nodes.size() || Start == End) return Route{};
    std::vector<std::vector<std::size_t>> Links(Nodes.size());
    for (std::size_t I = 0; I < Edges.size(); ++I)
    {
        const auto& E = Edges[I];
        if (E.A >= Nodes.size() || E.B >= Nodes.size()) return Route{};
        Links[E.A].push_back(I);
        Links[E.B].push_back(I);
    }

    using Entry = std::pair<double, std::size_t>;
    std::priority_queue<Entry, std::vector<Entry>, std::greater<Entry>> Work;
    std::vector<double> Costs(Nodes.size(), std::numeric_limits<double>::infinity());
    std::vector<std::size_t> Parents(Nodes.size(), Edges.size());
    Costs[Start] = 0;
    Work.emplace(0, Start);
    while (!Work.empty())
    {
        const auto [Cost, Node] = Work.top();
        Work.pop();
        if (Node == End) break;
        if (Cost != Costs[Node]) continue;
        for (const auto I : Links[Node])
        {
            const auto& E = Edges[I];
            const auto Next = Node == E.A ? E.B : E.A;
            const double Length = E.HasPortal ? Distance(Nodes[Node], E.Portal) + Distance(E.Portal, Nodes[Next])
                                              : Distance(Nodes[Node], Nodes[Next]);
            const double Total = Cost + Length + (E.Crossing ? 3. : 0.);
            if (Total >= Costs[Next]) continue;
            Costs[Next] = Total;
            Parents[Next] = I;
            Work.emplace(Total, Next);
        }
    }
    if (!std::isfinite(Costs[End])) return Route{};
    std::vector<Waypoint> Points{{Nodes[End]}};
    for (auto Node = End; Node != Start;)
    {
        const auto& E = Edges[Parents[Node]];
        Node = Node == E.A ? E.B : E.A;
        if (E.HasPortal) Points.push_back({E.Portal, 0, E.Crossing});
        Points.push_back({Nodes[Node], 0, E.Crossing});
    }
    std::reverse(Points.begin(), Points.end());
    return Route(std::move(Points));
}

Simulation::Simulation(Route Road, std::vector<Commute> Trips, Route Bay, Configuration Config)
    : Loop(std::move(Road)), Parking(std::move(Bay)), Commutes(std::move(Trips)), Settings(Config),
      State(Settings.Seed ? Settings.Seed : 1)
{
    Commutes.erase(std::remove_if(Commutes.begin(), Commutes.end(), [](const Commute& Trip) {
        return Trip.Outbound.Length() == 0 || Trip.Inbound.Length() == 0;
    }), Commutes.end());
    if (!Commutes.empty())
    {
        Residents.resize(std::clamp(Settings.Pedestrians, 0, 64));
        for (auto& Person : Residents)
        {
            Person.Trip = Random() % Commutes.size();
            Person.Style = Random() % 6;
            const auto& Trip = Commutes[Person.Trip];
            if (Settings.StartMinute >= Trip.ReturnMinute) Person.Backward = true;
            const double Start = Person.Backward ? Trip.ReturnMinute : Trip.DepartureMinute;
            if (Settings.StartMinute >= Start)
            {
                const auto& Path = Person.Backward ? Trip.Inbound : Trip.Outbound;
                Person.Along = Path.Length() * ((Random() % 90) / 100.);
            }
            const auto& Path = Person.Backward ? Trip.Inbound : Trip.Outbound;
            Person.Position = Path.At(Person.Along);
            Person.Forward = Path.Direction(Person.Along);
        }
    }
    if (Loop.Length() > 0)
    {
        const auto Count = std::min(std::clamp(Settings.Cars, 0, 24), static_cast<int>(Loop.Length() / 9.));
        Traffic.resize(Count);
        for (std::size_t I = 0; I < Traffic.size(); ++I)
        {
            auto& Driver = Traffic[I];
            Driver.Along = Loop.Length() * I / Traffic.size();
            Driver.Driver = .68 + (Random() % 32) / 100.;
            Driver.Style = Random() % 6;
            Driver.Position = Loop.At(Driver.Along);
            Driver.Forward = Loop.Direction(Driver.Along);
        }
        if (!Traffic.empty() && Parking.Length() > 0)
        {
            BayAt = Loop.Project(Parking.At(0));
            BayOwner = 0;
            auto& Parked = Traffic.front();
            Parked.Along = BayAt;
            Parked.Position = Parking.At(Parking.Length());
            Parked.Forward = Parking.Direction(Parking.Length());
            Parked.State = Motion::Parked;
            Parked.Pause = 5;
            Parked.BayProgress = Parking.Length();
        }
    }
}

unsigned Simulation::Random()
{
    State ^= State << 13;
    State ^= State >> 17;
    State ^= State << 5;
    return State;
}

double Simulation::Wrapped(double Metres) const
{
    return std::fmod(Metres + Loop.Length(), Loop.Length());
}

double Simulation::MinuteOfDay() const
{
    const double Minute = WorldMinute >= 0. ? WorldMinute : Settings.StartMinute + Ticks * StepSeconds / 60.;
    return std::fmod(Minute, 1440.);
}

bool Simulation::Blocked(Point Position, Point Heading, double LookAhead, double Radius,
                         const std::vector<Obstacle>& Objects) const
{
    return std::any_of(Objects.begin(), Objects.end(), [&](const Obstacle& Item) {
        return InFront(Position, Heading, Item.Position, LookAhead + Item.Radius, Radius + Item.Radius);
    });
}

void Simulation::Step(Point Observer, const std::vector<Obstacle>& External)
{
    ++Ticks;
    PreviousTraffic = Traffic;
    PreviousResidents = Residents;
    for (std::size_t I = 0; I < Residents.size(); ++I)
        StepPerson(I, Observer, External);
    for (std::size_t I = 0; I < Traffic.size(); ++I)
        StepCar(I, Observer, External, PreviousTraffic);
}

void Simulation::StepPerson(std::size_t Index, Point Observer, const std::vector<Obstacle>& External)
{
    auto& Walker = Residents[Index];
    Walker.Active = Distance(Observer, Walker.Position) <= Settings.ActivationRadius;
    Walker.CrossingRequested = false;
    if (!Walker.Active) { Walker.Speed = 0; return; }
    const auto& Trip = Commutes[Walker.Trip];
    const double Minute = MinuteOfDay();
    const bool Return = Minute >= Trip.ReturnMinute || Minute < Trip.DepartureMinute;
    const auto* Path = Walker.Backward ? &Trip.Inbound : &Trip.Outbound;
    if (Walker.Along >= Path->Length() - .001 && Return != Walker.Backward)
    {
        Walker.Backward = Return;
        Path = Walker.Backward ? &Trip.Inbound : &Trip.Outbound;
        Walker.Along = 0;
    }
    if ((!Walker.Backward && Minute < Trip.DepartureMinute && Walker.Along == 0)
        || Walker.Along >= Path->Length() || Walker.Pause > 0)
    {
        Walker.Pause = std::max(0., Walker.Pause - StepSeconds);
        Walker.Speed = 0;
        Walker.State = Motion::Waiting;
        return;
    }

    const double Ahead = std::min(Path->Length(), Walker.Along + .18);
    const bool InCrossing = Path->IsCrossing(Walker.Along) && Walker.State == Motion::Crossing;
    const bool Entering = Path->IsCrossing(Ahead) && !InCrossing;
    if (InCrossing || Entering)
    {
        Walker.CrossingRequested = true;
        Walker.CrossingPoint = Path->CrossingCentre(InCrossing ? Walker.Along : Ahead);
    }
    const Point Heading = Path->Direction(Walker.Along);
    const auto OtherWalker = [&](const Person& Other) {
        const auto* Self = &PreviousResidents[Index];
        if (&Other == Self || !Other.Active || Dot(Other.Forward, Heading) <= -.3)
            return false;
        if (Distance(Walker.Position, Other.Position) < .04)
            return &Other < Self;
        return Dot(Other.Position - Walker.Position, Heading) > 0
            && InFront(Walker.Position, Heading, Other.Position, .65, .29);
    };
    const bool CarNear = Entering && std::any_of(PreviousTraffic.begin(), PreviousTraffic.end(), [&](const Car& Driver) {
        const double StoppingRange = 4.8 + Driver.Speed * Driver.Speed / 7. + Driver.Speed * .45;
        const bool TooClose = Distance(Driver.Position, Walker.CrossingPoint) < 3.2;
        return Driver.Active && (Driver.Speed > .2 || TooClose)
            && InFront(Driver.Position, Driver.Forward, Walker.CrossingPoint, StoppingRange, 2.8);
    });
    const bool ExternalOnCrossing = Entering && std::any_of(External.begin(), External.end(), [&](const Obstacle& Item) {
        return Distance(Item.Position, Walker.CrossingPoint) < Item.Radius + 1.3
            && std::abs(Item.Position.Z - Walker.CrossingPoint.Z) < 2.2;
    });
    if (CarNear || ExternalOnCrossing || Blocked(Walker.Position, Heading, .6, .28, External)
        || std::any_of(PreviousResidents.begin(), PreviousResidents.end(), OtherWalker))
    {
        Walker.Speed = 0;
        Walker.State = InCrossing ? Motion::Crossing : Motion::Yielding;
        return;
    }
    Walker.Speed = 1.10 + Walker.Style * .058;
    Walker.Along = std::min(Path->Length(), Walker.Along + Walker.Speed * StepSeconds);
    Walker.Forward = Path->Direction(Walker.Along);
    Walker.State = Path->IsCrossing(Walker.Along) ? Motion::Crossing : Motion::Moving;
    const double Side = Walker.State == Motion::Crossing ? 0 : .12;
    Walker.Position = Path->At(Walker.Along) + Right(Walker.Forward) * Side;
    if (Walker.Along >= Path->Length()) Walker.Pause = 1.5 + Walker.Style * .4;
}

void Simulation::StepCar(std::size_t Index, Point Observer, const std::vector<Obstacle>& External,
                         const std::vector<Car>& Previous)
{
    auto& Driver = Traffic[Index];
    Driver.Active = Distance(Observer, Driver.Position) <= Settings.ActivationRadius;
    if (!Driver.Active) { Driver.Speed = 0; return; }
    const double BrakeRange = 2.4 + Driver.Speed * Driver.Speed / 7. + Driver.Speed * .4;
    const auto VehicleNear = [&](const Car& Other) {
        if (&Other == &Previous[Index] || !Other.Active)
            return false;
        const bool OnRoad = Other.State == Motion::Moving || Other.State == Motion::Yielding;
        const double Gap = Wrapped(Other.Along - Driver.Along);
        return (OnRoad && Gap > .01 && Gap < BrakeRange + 2.2)
            || InFront(Driver.Position, Driver.Forward, Other.Position, BrakeRange + 2.2, 1.8);
    };
    const auto PersonNear = [&](const Person& Walker) {
        if (!Walker.Active)
            return false;
        return InFront(Driver.Position, Driver.Forward, Walker.Position,
                       BrakeRange + 1.8, Walker.State == Motion::Crossing ? 1.9 : 1.15)
            || (Walker.CrossingRequested && InFront(Driver.Position, Driver.Forward, Walker.CrossingPoint,
                                                     BrakeRange + 1.8, 1.9));
    };
    const bool Occupied = Blocked(Driver.Position, Driver.Forward, BrakeRange, 1.1, External)
        || std::any_of(Previous.begin(), Previous.end(), VehicleNear)
        || std::any_of(Residents.begin(), Residents.end(), PersonNear);

    if (Driver.State == Motion::Parked || Driver.State == Motion::Merging || Driver.State == Motion::Parking)
    {
        Driver.Pause = std::max(0., Driver.Pause - StepSeconds);
        const bool ParkingIn = Driver.State == Motion::Parking;
        const bool JoinBusy = std::any_of(Previous.begin(), Previous.end(), [&](const Car& Other) {
            return &Other != &Previous[Index] && Other.Active && Distance(Other.Position, Parking.At(0)) < 6.;
        });
        if (Driver.Pause > 0 || (!ParkingIn && JoinBusy)) return;
        Driver.Forward = Parking.Direction(Driver.BayProgress) * (ParkingIn ? 1. : -1.);
        if (Blocked(Driver.Position, Driver.Forward, 1.8, .9, External)
            || std::any_of(Residents.begin(), Residents.end(), PersonNear)) return;
        Driver.State = ParkingIn ? Motion::Parking : Motion::Merging;
        Driver.BayProgress = std::clamp(Driver.BayProgress + (ParkingIn ? .8 : -.8) * StepSeconds, 0., Parking.Length());
        Driver.Position = Parking.At(Driver.BayProgress);
        if (ParkingIn && Driver.BayProgress >= Parking.Length())
        {
            Driver.State = Motion::Parked;
            Driver.Pause = 18.;
        }
        else if (!ParkingIn && Driver.BayProgress <= 0)
        {
            Driver.State = Motion::Moving;
            Driver.Along = BayAt;
            BayOwner = -1;
        }
        return;
    }

    const double Minute = MinuteOfDay();
    const bool QuietTime = Minute < 360. || Minute >= 1320.;
    const bool QuietInactive = QuietTime && Index % 2 != 0;
    if (QuietInactive) { Driver.Active = false; Driver.Speed = 0; return; }
    const Point HeadingAhead = Loop.Direction(Wrapped(Driver.Along + 4.));
    const double Turn = Dot(Driver.Forward, HeadingAhead);
    const double CurveLimit = Turn < .8 ? 2.8 : Turn < .95 ? 4.6 : 12.;
    double Target = Occupied ? 0. : std::min(Loop.SpeedLimit(Driver.Along) * Driver.Driver, CurveLimit);
    for (double Ahead = 1.; Ahead < BrakeRange; Ahead += 1.)
    {
        const double Limit = Loop.SpeedLimit(Wrapped(Driver.Along + Ahead)) * Driver.Driver;
        Target = std::min(Target, std::sqrt(Limit * Limit + 7. * (Ahead - 1.)));
    }
    const bool WantBay = Parking.Length() > 0 && BayOwner < 0 && Ticks > 260 && Index % 3 == 0;
    const double ToBay = Wrapped(BayAt - Driver.Along);
    if (WantBay && ToBay < 4.) Target = std::min(Target, 1.5);
    Driver.Speed += std::clamp(Target - Driver.Speed, -4.5 * StepSeconds, 1.65 * StepSeconds);
    const double Advance = Occupied && Driver.Speed < .3 ? 0. : Driver.Speed * StepSeconds;
    if (WantBay && ToBay <= Advance && Driver.Speed <= 2.)
    {
        Driver.State = Motion::Parking;
        Driver.Speed = 0;
        Driver.BayProgress = 0;
        BayOwner = static_cast<int>(Index);
        return;
    }
    Driver.Along = Wrapped(Driver.Along + Advance);
    Driver.Position = Loop.At(Driver.Along);
    Driver.Forward = Loop.Direction(Driver.Along);
    Driver.State = Occupied ? Motion::Yielding : Motion::Moving;
}
}
