#pragma once

#include "ChaosVehicleWheel.h"
#include "StranciceVehicleWheel.generated.h"

UCLASS()
class UStranciceVehicleWheel : public UChaosVehicleWheel
{
	GENERATED_BODY()

public:
	UStranciceVehicleWheel();
};

UCLASS()
class UStranciceVehicleFrontWheel : public UStranciceVehicleWheel
{
	GENERATED_BODY()

public:
	UStranciceVehicleFrontWheel();
};

UCLASS()
class UStranciceVehicleRearWheel : public UStranciceVehicleWheel
{
	GENERATED_BODY()

public:
	UStranciceVehicleRearWheel();
};
