#pragma once

#include "ChaosVehicleWheel.h"
#include "StranciceVehicleWheel.generated.h"

UCLASS(Blueprintable)
class STRANCICEOPENWORLD_API UStranciceVehicleWheel : public UChaosVehicleWheel
{
	GENERATED_BODY()

public:
	UStranciceVehicleWheel();
};

UCLASS(Blueprintable)
class STRANCICEOPENWORLD_API UStranciceVehicleFrontWheel : public UStranciceVehicleWheel
{
	GENERATED_BODY()

public:
	UStranciceVehicleFrontWheel();
};

UCLASS(Blueprintable)
class STRANCICEOPENWORLD_API UStranciceVehicleRearWheel : public UStranciceVehicleWheel
{
	GENERATED_BODY()

public:
	UStranciceVehicleRearWheel();
};
