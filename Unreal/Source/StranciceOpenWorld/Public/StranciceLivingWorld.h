#pragma once

#include "CoreMinimal.h"
#include "Engine/TimerHandle.h"
#include "GameFramework/Actor.h"
#include "StranciceLivingWorld.generated.h"

class AStranciceVehiclePawn;
class AStranciceCharacter;
class AStranciceWorldAudio;
class USkeletalMeshComponent;
class UStranciceWorkContent;
class UInstancedStaticMeshComponent;
namespace Strancice::Living { class Simulation; }

UCLASS(Config=Game)
class STRANCICEOPENWORLD_API AStranciceLivingWorld : public AActor
{
    GENERATED_BODY()

public:
    AStranciceLivingWorld();
    virtual ~AStranciceLivingWorld() override;
    bool TalkToResident(AStranciceCharacter& Character);

protected:
    virtual void BeginPlay() override;
    virtual void EndPlay(const EEndPlayReason::Type Reason) override;

private:
    void UpdateSimulation();
    void UpdatePresentation();
    bool ReadPilotRoutes();

    UPROPERTY(Config, EditAnywhere, Category="Strancice|Living World")
    bool bEnablePedestrians = true;

    UPROPERTY(Config, EditAnywhere, Category="Strancice|Living World")
    bool bEnableTraffic = true;

    UPROPERTY(Config, EditAnywhere, Category="Strancice|Living World")
    int32 PedestrianCount = 18;

    UPROPERTY(Config, EditAnywhere, Category="Strancice|Living World")
    int32 CarCount = 7;

    UPROPERTY(Config, EditAnywhere, Category="Strancice|Living World")
    float SimulationRadiusMetres = 160.f;

    UPROPERTY(Config, EditAnywhere, Category="Strancice|Living World")
    int32 Seed = 12349;

    UPROPERTY(Config, EditAnywhere, Category="Strancice|Living World")
    float StartMinute = 470.f;

    UPROPERTY()
    TArray<TObjectPtr<UInstancedStaticMeshComponent>> PedestrianBodies;

    UPROPERTY()
    TArray<TObjectPtr<UInstancedStaticMeshComponent>> CarBodies;

    UPROPERTY()
    TObjectPtr<UInstancedStaticMeshComponent> Heads;

    UPROPERTY(Transient)
    TObjectPtr<UStranciceWorkContent> WorkContent;
    UPROPERTY(Transient)
    TArray<TObjectPtr<USkeletalMeshComponent>> Residents;
    TArray<FName> ResidentAnimation;
    TArray<double> ResidentTalkingUntil;
    TWeakObjectPtr<AStranciceWorldAudio> WorkAudio;
    double NextPassSound = 0.;

    TArray<TWeakObjectPtr<AStranciceVehiclePawn>> PlayerVehicles;
    TUniquePtr<Strancice::Living::Simulation> Simulation;
    FTimerHandle SimulationTimer;
    bool bDebug = false;
    int32 PresentationTick = 0;
};
