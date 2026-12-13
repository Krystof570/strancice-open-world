#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "PilotSimulation.h"
#include "StranciceLivingPilotActor.generated.h"

class UInstancedStaticMeshComponent;

UCLASS()
class STRANCICELIVINGPILOT_API AStranciceLivingPilotActor : public AActor
{
    GENERATED_BODY()

public:
    AStranciceLivingPilotActor();

    UPROPERTY(EditAnywhere, Category = "Living Pilot", meta = (ClampMin = "0", ClampMax = "16"))
    int32 CarCount = 9;

    UPROPERTY(EditAnywhere, Category = "Living Pilot", meta = (ClampMin = "0", ClampMax = "9"))
    int32 PedestrianCount = 9;

    UPROPERTY(EditAnywhere, Category = "Living Pilot")
    bool bBrakeForPlayer = true;

    virtual void Tick(float DeltaSeconds) override;

protected:
    virtual void BeginPlay() override;

private:
    UPROPERTY(VisibleDefaultsOnly, Category = "Living Pilot")
    TObjectPtr<UInstancedStaticMeshComponent> Cars;
    UPROPERTY(VisibleDefaultsOnly, Category = "Living Pilot")
    TObjectPtr<UInstancedStaticMeshComponent> Wheels;
    UPROPERTY(VisibleDefaultsOnly, Category = "Living Pilot")
    TObjectPtr<UInstancedStaticMeshComponent> Clothes;
    UPROPERTY(VisibleDefaultsOnly, Category = "Living Pilot")
    TObjectPtr<UInstancedStaticMeshComponent> Heads;

    TUniquePtr<StrancicePilot::Simulation> Simulation;
    TArray<FTransform> CarTransforms;
    TArray<FTransform> WheelTransforms;
    TArray<FTransform> ClothesTransforms;
    TArray<FTransform> HeadTransforms;
    TArray<double> Steps;
    double Accumulator = 0.0;

    void DrawAgents(double Elapsed, bool bCreate);
};
