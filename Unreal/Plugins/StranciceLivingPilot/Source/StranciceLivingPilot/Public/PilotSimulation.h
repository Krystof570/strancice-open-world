#pragma once

#include <cstddef>
#include <optional>
#include <vector>

// Portable simulation. UE is an adapter and does not change the metre-based route contract.
namespace StrancicePilot
{
struct Point
{
    double x = 0;
    double y = 0;
    double z = 0;
};

struct Pose
{
    Point position;
    double heading = 0;
    double speed = 0;
};

struct Agent
{
    double distance = 0;
    double speed = 0;
};

using PedestrianPath = std::vector<Point>;

const std::vector<Point>& DrivingPath();
const std::vector<PedestrianPath>& WalkingPaths();

class Simulation
{
public:
    Simulation(std::size_t vehicleCount, std::size_t pedestrianCount);
    void Step(double dt, std::optional<Point> player = {});
    Pose VehiclePose(std::size_t index) const;
    Pose PedestrianPose(std::size_t index) const;
    const std::vector<Agent>& Vehicles() const { return vehicles_; }
    std::size_t PedestrianCount() const { return people_.size(); }
    double RoadLength() const;

private:
    struct Person
    {
        std::size_t path = 0;
        double distance = 0;
        double wait = 0;
        double speed = 0;
        bool forward = true;
    };

    std::vector<Agent> vehicles_;
    std::vector<Agent> nextVehicles_;
    std::vector<Person> people_;
};
}
