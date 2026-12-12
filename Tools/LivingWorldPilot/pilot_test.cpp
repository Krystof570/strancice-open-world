#include "PilotSimulation.h"

#include <algorithm>
#include <cassert>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <string_view>

using namespace StrancicePilot;

namespace
{
constexpr double Tick = .05;
constexpr double Period = 150.0;

double Distance(Point a, Point b)
{
    return std::hypot(a.x - b.x, a.y - b.y);
}

double Gap(const Simulation& world, double a, double b)
{
    const double gap = b - a;
    return gap < 0 ? gap + world.RoadLength() : gap;
}

void CheckPose(Pose p)
{
    assert(std::isfinite(p.position.x) && std::isfinite(p.position.y) && std::isfinite(p.position.z));
    assert(std::isfinite(p.heading) && p.speed >= 0);
    assert(p.position.x > 700 && p.position.x < 1000 && p.position.y > 870 && p.position.y < 1050);
}

void Test()
{
    Simulation empty(0, 0);
    empty.Step(Tick);
    assert(empty.Vehicles().empty() && empty.PedestrianCount() == 0);

    Simulation sim(16, 16);
    const Point obstacle = DrivingPath()[77];
    assert(sim.RoadLength() > 470 && sim.RoadLength() < 530);
    assert(sim.PedestrianCount() == WalkingPaths().size());
    const Pose initial = sim.VehiclePose(0);
    sim.Step(.75);
    assert(Distance(initial.position, sim.VehiclePose(0).position) < 1e-8);
    double minGap = sim.RoadLength();
    double minPlayerClearance = 20;
    bool stoppedForPlayer = false;
    bool resumed = false;
    bool pedestrianWaited = false;
    bool pedestrianWalked = false;
    bool wrapped = false;
    for (int i = 0; i < 7200; ++i)
    {
        const double time = i * Tick;
        const double before = sim.Vehicles()[0].distance;
        sim.Step(Tick, time < 40 ? std::optional(obstacle) : std::nullopt);
        wrapped |= sim.Vehicles()[0].distance < before;
        for (std::size_t car = 0; car < sim.Vehicles().size(); ++car)
        {
            const auto pose = sim.VehiclePose(car);
            CheckPose(pose);
            assert(pose.speed < 8.34);
            const auto leader = (car + 1) % sim.Vehicles().size();
            minGap = std::min(minGap, Gap(sim, sim.Vehicles()[car].distance, sim.Vehicles()[leader].distance));
            const double distance = Distance(pose.position, obstacle);
            if (time < 40)
            {
                minPlayerClearance = std::min(minPlayerClearance, distance);
                stoppedForPlayer |= distance < 5 && pose.speed < .04;
            }
            if (time > 41 && time < 95)
            {
                resumed |= distance < 2 && pose.speed > 2;
            }
        }
        for (std::size_t person = 0; person < sim.PedestrianCount(); ++person)
        {
            const auto pose = sim.PedestrianPose(person);
            CheckPose(pose);
            pedestrianWaited |= time > 5 && pose.speed == 0;
            pedestrianWalked |= pose.speed > 1;
        }
    }
    assert(minGap >= 5.799);
    assert(minPlayerClearance > 2.9 && stoppedForPlayer && resumed);
    assert(pedestrianWaited && pedestrianWalked && wrapped);
    Simulation offRoad(1, 0);
    Simulation clear(1, 0);
    for (int i = 0; i < 400; ++i)
    {
        offRoad.Step(Tick, {Point{obstacle.x, obstacle.y, obstacle.z + 7}});
        clear.Step(Tick);
    }
    assert(offRoad.Vehicles()[0].distance == clear.Vehicles()[0].distance);
    std::cout << "PASS 360 simulation seconds; "
              << sim.RoadLength() << " m road loop; " << sim.PedestrianCount()
              << " walking paths; minimum car centre gap " << minGap
              << " m; minimum distance to stationary blocker " << minPlayerClearance << " m\n";
}

void XY(Point p)
{
    std::cout << '[' << std::setprecision(3) << p.x << ',' << p.y << ']';
}

void Show(Pose p)
{
    std::cout << '[' << std::setprecision(2) << p.position.x << ',' << p.position.y << ','
              << p.heading << ',' << p.speed << ']';
}

void Trace()
{
    Simulation sim(9, 9);
    const Point obstacle = DrivingPath()[77];
    std::cout << std::fixed << "{\"block\":";
    XY(obstacle);
    std::cout << ",\"road\":[";
    bool first = true;
    for (Point point : DrivingPath())
    {
        if (!first) std::cout << ',';
        first = false;
        XY(point);
    }
    std::cout << "],\"walk\":[";
    first = true;
    for (const auto& path : WalkingPaths())
    {
        if (!first) std::cout << ',';
        first = false;
        std::cout << '[';
        for (std::size_t i = 0; i < path.size(); ++i)
        {
            if (i) std::cout << ',';
            XY(path[i]);
        }
        std::cout << ']';
    }
    std::cout << "],\"frames\":[";
    for (int i = 0; i <= static_cast<int>(Period / Tick); ++i)
    {
        const double time = i * Tick;
        if (i % 5 == 0)
        {
            if (i) std::cout << ',';
            std::cout << '[' << std::setprecision(2) << time << ',' << (time < 40 ? 1 : 0);
            for (std::size_t car = 0; car < sim.Vehicles().size(); ++car)
            {
                std::cout << ',';
                Show(sim.VehiclePose(car));
            }
            for (std::size_t person = 0; person < sim.PedestrianCount(); ++person)
            {
                std::cout << ',';
                Show(sim.PedestrianPose(person));
            }
            std::cout << ']';
        }
        sim.Step(Tick, time < 40 ? std::optional(obstacle) : std::nullopt);
    }
    std::cout << "]}\n";
}
}

int main(int argc, char** argv)
{
    if (argc == 2 && std::string_view(argv[1]) == "--trace")
    {
        Trace();
    }
    else
    {
        Test();
    }
}
