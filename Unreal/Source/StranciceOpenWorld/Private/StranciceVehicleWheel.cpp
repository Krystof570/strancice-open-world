#include "StranciceVehicleWheel.h"

UStranciceVehicleWheel::UStranciceVehicleWheel()
{
	WheelRadius = 32.4f;
	WheelWidth = 21.2f;
	WheelMass = 18.0f;
	SpringRate = 310.0f;
	SpringPreload = 55.0f;
	SuspensionDampingRatio = 0.68f;
	SuspensionMaxRaise = 11.0f;
	SuspensionMaxDrop = 12.0f;
	SuspensionSmoothing = 2;
	RollbarScaling = 0.45f;
	FrictionForceMultiplier = 1.0f;
	CorneringStiffness = 1100.0f;
	bAffectedByBrake = true;
	bABSEnabled = true;
	SweepShape = ESweepShape::Raycast;
	SweepType = ESweepType::ComplexSweep;
}

UStranciceVehicleFrontWheel::UStranciceVehicleFrontWheel()
{
	AxleType = EAxleType::Front;
	MaxSteerAngle = 34.0f;
	bAffectedBySteering = true;
	bAffectedByEngine = true;
	bAffectedByHandbrake = false;
	bTractionControlEnabled = true;
	MaxBrakeTorque = 1650.0f;
}

UStranciceVehicleRearWheel::UStranciceVehicleRearWheel()
{
	AxleType = EAxleType::Rear;
	MaxSteerAngle = 0.0f;
	bAffectedBySteering = false;
	bAffectedByEngine = false;
	bAffectedByHandbrake = true;
	MaxBrakeTorque = 1150.0f;
	MaxHandBrakeTorque = 2800.0f;
}
