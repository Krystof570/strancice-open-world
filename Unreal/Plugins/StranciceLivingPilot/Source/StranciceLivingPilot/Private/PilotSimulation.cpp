#include "PilotSimulation.h"

#include <algorithm>
#include <cmath>
#include <limits>
#include <utility>

namespace StrancicePilot
{
namespace
{
struct RoadPoint
{
    double x, y, z, speed;
};

#include "PilotRoutes.inl"

constexpr double VehicleGap = 5.8;
constexpr double CruiseBuffer = 8.5;
constexpr double Acceleration = 1.65;
constexpr double Braking = 3.0;
constexpr double Pi = 3.14159265358979323846;

double Distance(Point a, Point b)
{
    return std::hypot(a.x - b.x, a.y - b.y);
}

Point Interpolate(Point a, Point b, double t)
{
    return {a.x + (b.x - a.x) * t, a.y + (b.y - a.y) * t, a.z + (b.z - a.z) * t};
}

struct Path
{
    std::vector<Point> points;
    std::vector<double> distance{0.0};
    bool closed;

    Path(std::vector<Point> source, bool loop) : points(std::move(source)), closed(loop)
    {
        if (closed)
        {
            points.push_back(points.front());
        }
        for (std::size_t i = 1; i < points.size(); ++i)
        {
            distance.push_back(distance.back() + Distance(points[i - 1], points[i]));
        }
    }

    double Length() const { return distance.back(); }

    double Resolve(double along) const
    {
        if (!closed)
        {
            return std::clamp(along, 0.0, Length());
        }
        const double wrapped = std::fmod(along, Length());
        return wrapped < 0 ? wrapped + Length() : wrapped;
    }

    std::size_t Segment(double resolved) const
    {
        const auto next = std::upper_bound(distance.begin(), distance.end(), resolved);
        return std::min(points.size() - 2, static_cast<std::size_t>(next - distance.begin() - 1));
    }

    Point Sample(double along) const
    {
        const double resolved = Resolve(along);
        const std::size_t i = Segment(resolved);
        return Interpolate(points[i], points[i + 1], (resolved - distance[i]) / (distance[i + 1] - distance[i]));
    }

    Pose Location(double along, bool forward, double speed, double smoothing) const
    {
        const Point start = Sample(along - smoothing);
        const Point end = Sample(along + smoothing);
        return {Sample(along), std::atan2(end.y - start.y, end.x - start.x) + (forward ? 0 : Pi), speed};
    }
};

const Path& Loop()
{
    static const Path path(DrivingPath(), true);
    return path;
}

const std::vector<Path>& Footpaths()
{
    static const auto paths = []
    {
        std::vector<Path> result;
        for (const auto& points : WalkingPaths())
        {
            result.emplace_back(points, false);
        }
        return result;
    }();
    return paths;
}

std::optional<double> PlayerProjection(Point player, const Path& loop)
{
    double best = 2.25 * 2.25;
    std::optional<double> along;
    for (std::size_t i = 0; i + 1 < loop.points.size(); ++i)
    {
        const Point a = loop.points[i];
        const Point b = loop.points[i + 1];
        const double dx = b.x - a.x;
        const double dy = b.y - a.y;
        const double t = std::clamp(((player.x - a.x) * dx + (player.y - a.y) * dy) /
            (dx * dx + dy * dy), 0.0, 1.0);
        const Point p = Interpolate(a, b, t);
        const double error = (player.x - p.x) * (player.x - p.x) + (player.y - p.y) * (player.y - p.y);
        if (error <= best && std::abs(player.z - p.z) <= 2.5)
        {
            best = error;
            along = loop.Resolve(loop.distance[i] + t * (loop.distance[i + 1] - loop.distance[i]));
        }
    }
    return along;
}

double RoadTarget(const Path& loop, double distance)
{
    const std::size_t current = loop.Segment(distance);
    const std::size_t future = loop.Segment(loop.Resolve(distance + 6));
    const auto now = loop.Location(distance, true, 0, 1.2);
    const auto ahead = loop.Location(distance + 5.5, true, 0, 1.2);
    const double bend = std::abs(std::remainder(ahead.heading - now.heading, 2 * Pi));
    const double bendSpeed = 8.33 / (1 + 1.65 * bend);
    return std::min({Road[current].speed, Road[future].speed, bendSpeed});
}
}

const std::vector<Point>& DrivingPath()
{
    static const auto points = []
    {
        std::vector<Point> result;
        for (const auto& road : Road)
        {
            result.push_back({road.x, road.y, road.z});
        }
        return result;
    }();
    return points;
}

const std::vector<PedestrianPath>& WalkingPaths()
{
    static const auto points = []
    {
        std::vector<PedestrianPath> result;
        for (std::size_t i = 1; i < sizeof(FootOffsets) / sizeof(FootOffsets[0]); ++i)
        {
            result.emplace_back(Foot + FootOffsets[i - 1], Foot + FootOffsets[i]);
        }
        return result;
    }();
    return points;
}

Simulation::Simulation(std::size_t vehicleCount, std::size_t pedestrianCount)
{
    vehicleCount = std::min({vehicleCount, std::size_t{16}, static_cast<std::size_t>(RoadLength() / CruiseBuffer)});
    for (std::size_t i = 0; i < vehicleCount; ++i)
    {
        vehicles_.push_back({RoadLength() * (static_cast<double>(i) + 0.34) / vehicleCount, 0.0});
    }
    nextVehicles_ = vehicles_;
    pedestrianCount = std::min(pedestrianCount, Footpaths().size());
    for (std::size_t i = 0; i < pedestrianCount; ++i)
    {
        people_.push_back({i, Footpaths()[i].Length() * (0.25 + 0.12 * (i % 5)),
            (i % 3) * .63, 1.12 + (i % 5) * .09, i % 2 == 0});
    }
}

void Simulation::Step(double dt, std::optional<Point> player)
{
    // Called with a fixed step by both the UE actor and the portable test runner.
    if (!(dt > 0) || dt > .1)
    {
        return;
    }
    const Path& loop = Loop();
    const auto blocked = player ? PlayerProjection(*player, loop) : std::nullopt;
    for (std::size_t i = 0; i < vehicles_.size(); ++i)
    {
        const Agent& car = vehicles_[i];
        const Agent& leader = vehicles_[(i + 1) % vehicles_.size()];
        const double gap = vehicles_.size() > 1 ? loop.Resolve(leader.distance - car.distance) : loop.Length();
        double clearance = std::max(0.0, gap - VehicleGap);
        if (blocked)
        {
            const double ahead = loop.Resolve(*blocked - car.distance);
            clearance = std::min(clearance, std::max(0.0, ahead - 3.2));
        }
        const double headwaySpeed = std::min(clearance / 1.25, std::sqrt(2 * Braking * clearance));
        const double desired = std::min(RoadTarget(loop, car.distance), headwaySpeed);
        const double approach = std::clamp(desired, car.speed - Braking * dt, car.speed + Acceleration * dt);
        const double movement = std::min(clearance, approach * dt);
        nextVehicles_[i] = {loop.Resolve(car.distance + movement), movement / dt};
    }
    vehicles_.swap(nextVehicles_);

    for (Person& actor : people_)
    {
        if (actor.wait > 0)
        {
            actor.wait = std::max(0.0, actor.wait - dt);
            continue;
        }
        const double limit = Footpaths()[actor.path].Length();
        const double direction = actor.forward ? 1 : -1;
        actor.distance = std::clamp(actor.distance + direction * actor.speed * dt, 0.0, limit);
        if (actor.distance == 0 || actor.distance == limit)
        {
            actor.forward = !actor.forward;
            actor.wait = 1.75 + .23 * (actor.path % 5);
        }
    }
}

Pose Simulation::VehiclePose(std::size_t index) const
{
    const Agent& agent = vehicles_[index];
    return Loop().Location(agent.distance, true, agent.speed, 1.5);
}

Pose Simulation::PedestrianPose(std::size_t index) const
{
    const Person& actor = people_[index];
    return Footpaths()[actor.path].Location(actor.distance, actor.forward, actor.wait > 0 ? 0 : actor.speed, .36);
}

double Simulation::RoadLength() const
{
    return Loop().Length();
}
}
