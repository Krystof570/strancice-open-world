#include "LifeRules.h"

#include <algorithm>
#include <cmath>

namespace Strancice::Life
{
int Day(int AbsoluteMinute) { return std::max(0, AbsoluteMinute) / MinutesPerDay; }
int MinuteOfDay(int AbsoluteMinute) { return std::max(0, AbsoluteMinute) % MinutesPerDay; }

int LateReturn(int AwaySince, int Arrival, int CurfewMinute)
{
    if (AwaySince < 0 || CurfewMinute < 0 || CurfewMinute >= MinutesPerDay || Arrival < AwaySince)
        return 0;
    return std::max(0, Arrival - (Day(AwaySince) * MinutesPerDay + CurfewMinute));
}

int DamageLoss(double ImpactKmh, double ZoneWeight)
{
    if (!std::isfinite(ImpactKmh) || !std::isfinite(ZoneWeight) || ZoneWeight <= 0)
        return 0;
    return static_cast<int>(std::round(std::clamp((ImpactKmh - 8.) * 2.2 * ZoneWeight, 0., 100.)));
}

int RepairPrice(int Condition, int FullPrice)
{
    return static_cast<int>(std::lround((100 - std::clamp(Condition, 0, 100)) / 100.
                                       * std::max(0, FullPrice)));
}

bool WithinOpeningHours(int Now, int Start, int End)
{
    return Start <= End ? Start <= Now && Now < End : Start <= Now || Now < End;
}

WeatherState LocalWeather(double AbsoluteMinute)
{
    const WeatherState States[] = {
        {Weather::Clear, .006, 1., .08, 0.}, {Weather::Cloud, .015, .57, .15, 0.},
        {Weather::Mist, .051, .64, .06, 0.}, {Weather::Rain, .028, .48, .21, .22},
        {Weather::Thunder, .037, .31, .29, .41}
    };
    if (!std::isfinite(AbsoluteMinute) || AbsoluteMinute < 0)
        return States[0];
    const double Cycle = std::fmod(AbsoluteMinute, 1800.);
    const auto Index = static_cast<int>(Cycle / 360.);
    const auto& A = States[Index];
    const auto& B = States[(Index + 1) % 5];
    const double T = std::clamp((Cycle - Index * 360. - 320.) / 40., 0., 1.);
    const double Blend = T * T * (3. - 2. * T);
    const auto Mix = [Blend](double From, double To) { return From + (To - From) * Blend; };
    return {T < .5 ? A.Kind : B.Kind, Mix(A.Fog, B.Fog), Mix(A.Sunlight, B.Sunlight),
            Mix(A.Wind, B.Wind), Mix(A.Rain, B.Rain)};
}
}
