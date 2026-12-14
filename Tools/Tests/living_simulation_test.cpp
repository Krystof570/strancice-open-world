#include "LivingSimulation.h"

#include <cassert>
#include <cmath>
#include <iostream>

using namespace Strancice::Living;

int main()
{
    const std::vector<Point> Nodes{{0, -6, 0}, {0, -2, 0}, {0, 2, 0}, {0, 6, 0}, {40, 40, 0}};
    const std::vector<WalkEdge> Edges{{0, 1, {0, -4, 0}, true}, {1, 2, {}, false, true}, {2, 3, {}, false}};
    const Route Out = FindWalkRoute(Nodes, Edges, 0, 3);
    const Route Back = FindWalkRoute(Nodes, Edges, 3, 0);
    assert(Out.Length() == 12 && Back.Length() == 12);
    assert(Out.IsCrossing(6) && Back.IsCrossing(6) && !Out.IsCrossing(1));
    assert(FindWalkRoute(Nodes, Edges, 0, 4).Length() == 0);
    const Route Road({{{-24, 0, 0}, 6}, {{24, 0, 0}, 6}, {{24, 20, 0}, 5},
                      {{-24, 20, 0}, 5}, {{-24, 0, 0}, 6}});
    assert(Road.Length() == 136);
    assert(std::abs(Road.Project({0, 2, 0}) - 24) < .001);
    const Route Bay({{{-15, 0, 0}}, {{-14, -3, 0}}});
    const Configuration Settings{8, 5, 31415, 160, 470};
    Simulation First(Road, {{Out, Back, 430, 1020}}, Bay, Settings);
    Simulation Replay(Road, {{Out, Back, 430, 1020}}, Bay, Settings);
    bool CarStoppedForObstacle = false, WalkerMoved = false, SeenParking = false, SeenMerging = false;
    bool SeenCrossing = false;
    for (int Tick = 0; Tick < 900; ++Tick)
    {
        const std::vector<Obstacle> Player = Tick < 400 ? std::vector<Obstacle>{{{4, 0, 0}, 1.1}}
                                                        : std::vector<Obstacle>{};
        First.Step({0, 0, 0}, Player);
        Replay.Step({0, 0, 0}, Player);
        for (std::size_t I = 0; I < First.Cars().size(); ++I)
        {
            const auto& A = First.Cars()[I];
            const auto& B = Replay.Cars()[I];
            assert(Distance(A.Position, B.Position) < .000001 && A.Speed == B.Speed && A.State == B.State);
            assert(A.Speed >= 0 && A.Speed <= 6.01);
            SeenParking |= A.State == Motion::Parked;
            SeenMerging |= A.State == Motion::Merging;
            CarStoppedForObstacle |= Tick < 400 && A.State == Motion::Yielding && A.Speed < .3
                && A.Position.X < 4 && std::abs(A.Position.Y) < .1;
        }
        for (std::size_t I = 0; I < First.People().size(); ++I)
        {
            const auto& A = First.People()[I];
            const auto& B = Replay.People()[I];
            assert(Distance(A.Position, B.Position) < .000001 && A.State == B.State);
            WalkerMoved |= A.Speed > 0;
            SeenCrossing |= A.State == Motion::Crossing;
        }
    }
    assert(CarStoppedForObstacle && WalkerMoved && SeenParking && SeenMerging && SeenCrossing);
    First.Step({500, 500, 0}, {});
    for (const auto& Car : First.Cars()) assert(!Car.Active && Car.Speed == 0);
    for (const auto& Walker : First.People()) assert(!Walker.Active && Walker.Speed == 0);

    Simulation Scheduled(Road, {{Out, Back, 430, 1020}}, Route{}, {1, 0, 7, 160, 429.99});
    for (int Tick = 0; Tick < 5; ++Tick)
    {
        Scheduled.Step({0, 0, 0}, {});
        assert(Scheduled.People().front().State == Motion::Waiting);
        assert(Scheduled.People().front().Along == 0);
    }
    for (int Tick = 0; Tick < 10; ++Tick)
        Scheduled.Step({0, 0, 0}, {});
    assert(Scheduled.People().front().Along > 0);

    // Let walkers approach the crossing while vehicles are circulating at their set speed.
    Simulation PriorityTest(Road, {{Out, Back, 430, 1020}}, Route{}, {3, 5, 283, 160, 429.80});
    bool UsedCrossing = false;
    for (int Tick = 0; Tick < 500; ++Tick)
    {
        PriorityTest.Step({0, 0, 0}, {});
        for (const auto& Walker : PriorityTest.People())
        {
            if (Walker.State != Motion::Crossing || std::abs(Walker.Position.Y) > .7)
                continue;
            UsedCrossing = true;
            for (const auto& Car : PriorityTest.Cars())
                assert(std::abs(Car.Position.Y) > 1.5 || std::abs(Car.Position.X - Walker.Position.X) > 2.3);
        }
    }
    assert(UsedCrossing);

    const Route WestEast({{{-24, 0, 0}, 6}, {{-5, 0, 0}, 6, false, 1, 2},
                          {{5, 0, 0}, 6}, {{24, 0, 0}, 6}, {{24, -45, 0}, 6},
                          {{-24, -45, 0}, 6}, {{-24, 0, 0}, 6}});
    const Route SouthNorth({{{0, -22, 0}, 5}, {{0, -5, 0}, 5, false, 1, 1},
                            {{0, 5, 0}, 5}, {{0, 23, 0}, 5}, {{45, 23, 0}, 5},
                            {{45, -22, 0}, 5}, {{0, -22, 0}, 5}});
    Simulation Network(WestEast, {}, Route{}, {0, 12, 432, 160, 490}, {SouthNorth});
    Simulation NetworkReplay(WestEast, {}, Route{}, {0, 12, 432, 160, 490}, {SouthNorth});
    int Passed[2]{};
    bool YieldFound = false;
    for (int Tick = 0; Tick < 1500; ++Tick)
    {
        int InJunction = 0;
        Network.Step({0, 0, 0}, {});
        NetworkReplay.Step({0, 0, 0}, {});
        for (std::size_t Index = 0; Index < Network.Cars().size(); ++Index)
        {
            const auto& Driver = Network.Cars()[Index];
            const auto& Same = NetworkReplay.Cars()[Index];
            assert(Driver.Position.X == Same.Position.X && Driver.Position.Y == Same.Position.Y);
            const auto& Trip = Driver.Trip == 0 ? WestEast : SouthNorth;
            if (Trip.JunctionWithin(Driver.Along, 0.).Id != 0)
            {
                ++InJunction;
                ++Passed[Driver.Trip];
            }
            YieldFound |= Driver.YieldSeconds > 0.;
        }
        assert(InJunction <= 1);
    }
    assert(Passed[0] > 0 && Passed[1] > 0 && YieldFound);
    Network.SetWorldMinute(120.);
    Network.Step({0, 0, 0}, {});
    unsigned NightTraffic = 0;
    for (const auto& Driver : Network.Cars()) NightTraffic += Driver.Active;
    assert(NightTraffic > 0 && NightTraffic < Network.Cars().size());

    const TransitSchedule Bus;
    assert(!TransitAt(Bus, 359.999).Present);
    const auto Board = TransitAt(Bus, 361.);
    assert(Board.Boarding && Board.Stop == 0 && Board.Arrival == 380. && Board.Passengers > 0);
    const auto Ride = TransitAt(Bus, 372.);
    assert(Ride.Stop == -1 && Ride.Progress == .5 && !Ride.Reverse);
    const auto Return = TransitAt(Bus, 384.);
    assert(Return.Reverse && Return.Boarding && Return.Stop == 1 && Return.Progress == 1.);
    assert(NextTransitVisit(Bus, 373., 1) == 384.);
    assert(NextTransitVisit(Bus, 1400., 0) == 1800.);
    const TransitSchedule Train{390, 1320, 58., 49., 5., .60};
    const auto Station = TransitAt(Train, 421.);
    assert(Station.Present && Station.Stop == 0 && !Station.Boarding && Station.Progress == .6);
    assert(NextTransitVisit(Train, 390., 0) == 419.4);
    assert(!TransitAt(Train, 447.).Present);
    std::cout << "PASS routing, schedules, crossing priority, obstacle yield, parking, activation and seeded replay\n";
}
