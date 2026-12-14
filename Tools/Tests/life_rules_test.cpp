#include "LifeRules.h"

#include <cassert>
#include <cmath>
#include <iostream>
#include <limits>

using namespace Strancice::Life;

int main()
{
    assert(LateReturn(1200, 1290, 1290) == 0);
    assert(LateReturn(1230, 1440 + 30, 1290) == 180);
    assert(LateReturn(0, 75, 1290) == 0);
    assert(LateReturn(1230, 1240, -1) == 0);
    assert(LateReturn(-1, 2000, 1290) == 0);
    assert(Day(1440) == 1 && MinuteOfDay(1440) == 0);
    assert(IsCalendarMinute(1450.5) && !IsCalendarMinute(-1));
    assert(!IsCalendarMinute(std::numeric_limits<double>::quiet_NaN()));
    assert(!IsCalendarMinute(std::numeric_limits<double>::infinity()));
    assert(WithinOpeningHours(9 * 60, 8 * 60, 18 * 60));
    assert(!WithinOpeningHours(18 * 60, 8 * 60, 18 * 60));
    assert(WithinOpeningHours(0, 22 * 60, 2 * 60));
    assert(!WithinOpeningHours(2 * 60, 22 * 60, 2 * 60));
    assert(!WithinOpeningHours(12 * 60, -1, 18 * 60));
    assert(!WithinOpeningHours(12 * 60, 8 * 60, -1));
    assert(WithinOpeningHours(1439, 8 * 60, 1440));
    assert(LateReturn(std::numeric_limits<int>::max(), std::numeric_limits<int>::max(), 1439) == 0);
    assert(DamageLoss(8) == 0 && DamageLoss(200) == 100);
    assert(DamageLoss(18, .35) == 8);
    assert(RepairPrice(80, 45000) == 9000);
    assert(RepairPrice(-100, 10000) == 10000 && RepairPrice(120, 10000) == 0);
    assert(LocalWeather(0).Kind == Weather::Clear);
    assert(LocalWeather(360.).Kind == Weather::Cloud);
    assert(LocalWeather(720.).Kind == Weather::Mist);
    assert(LocalWeather(1080.).Kind == Weather::Rain);
    assert(LocalWeather(1440.).Kind == Weather::Thunder);
    assert(LocalWeather(1800.).Kind == Weather::Clear);
    const auto Transition = LocalWeather(340.);
    assert(Transition.Fog > LocalWeather(320.).Fog && Transition.Fog < LocalWeather(360.).Fog);
    assert(std::abs(LocalWeather(359.999).Sunlight - LocalWeather(360.).Sunlight) < .0001);
    assert(std::abs(LocalWeather(1799.999).Fog - LocalWeather(1800.).Fog) < .0001);
    assert(LocalWeather(1440.).Rain > LocalWeather(1080.).Rain && LocalWeather(720.).Rain == 0.);
    std::cout << "PASS absolute calendar, midnight curfew, shopping hours, impact, repair and weather rules\n";
}
