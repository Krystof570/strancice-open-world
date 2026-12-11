#pragma once

#include "Animation/AnimInstance.h"
#include "StranciceVehicleAnimInstance.generated.h"

UCLASS(Transient)
class UStranciceVehicleAnimInstance : public UAnimInstance
{
	GENERATED_BODY()

protected:
	virtual FAnimInstanceProxy* CreateAnimInstanceProxy() override;
	virtual void DestroyAnimInstanceProxy(FAnimInstanceProxy* InProxy) override;
};
