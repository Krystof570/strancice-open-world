#pragma once

namespace Strancice::Life
{
constexpr int MinutesPerDay = 1440;
int Day(int AbsoluteMinute);
int MinuteOfDay(int AbsoluteMinute);
bool IsCalendarMinute(double Minute);
int LateReturn(int AwaySince, int Arrival, int CurfewMinute);
int DamageLoss(double ImpactKmh, double ZoneWeight = 1.0);
int RepairPrice(int Condition, int FullPrice);
bool WithinOpeningHours(int Now, int Start, int End);

enum class Weather { Clear, Cloud, Mist, Rain, Thunder };
struct WeatherState
{
    Weather Kind;
    double Fog;
    double Sunlight;
    double Wind;
    double Rain;
};
WeatherState LocalWeather(double AbsoluteMinute);
}
