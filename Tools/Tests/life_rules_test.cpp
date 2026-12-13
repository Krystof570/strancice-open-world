#include "LifeRules.h"

#include <cassert>
#include <iostream>

using namespace Strancice::Life;

int main()
{
    assert(LateReturn(1200, 1290, 1290) == 0);
    assert(LateReturn(1230, 1440 + 30, 1290) == 180);
    assert(LateReturn(0, 75, 1290) == 0);
    assert(LateReturn(1230, 1240, -1) == 0);
    assert(LateReturn(-1, 2000, 1290) == 0);
    assert(Day(1440) == 1 && MinuteOfDay(1440) == 0);
    assert(WithinOpeningHours(9 * 60, 8 * 60, 18 * 60));
    assert(!WithinOpeningHours(18 * 60, 8 * 60, 18 * 60));
    assert(WithinOpeningHours(0, 22 * 60, 2 * 60));
    assert(!WithinOpeningHours(2 * 60, 22 * 60, 2 * 60));
    assert(DamageLoss(8) == 0 && DamageLoss(200) == 100);
    assert(DamageLoss(18, .35) == 8);
    assert(RepairPrice(80, 45000) == 9000);
    assert(RepairPrice(-100, 10000) == 10000 && RepairPrice(120, 10000) == 0);
    std::cout << "PASS absolute calendar, midnight curfew, shopping hours, impact and repair rules\n";
}
