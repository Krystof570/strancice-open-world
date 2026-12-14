#pragma once

#include "CoreMinimal.h"
#include "Engine/TimerHandle.h"
#include "GameFramework/Actor.h"
#include "UObject/SoftObjectPtr.h"
#include "StranciceTransitPreview.generated.h"

class AStranciceCharacter;
class UStaticMesh;
class UStaticMeshComponent;
class UPointLightComponent;
class USkeletalMeshComponent;
namespace Strancice::Living { struct TransitFrame; }

USTRUCT()
struct FStranciceTransitPart
{
    GENERATED_BODY()

    UPROPERTY() TSoftObjectPtr<UStaticMesh> Mesh;
    UPROPERTY() FTransform Closed;
    UPROPERTY() FTransform Open;
    UPROPERTY() bool bColliding = false;
};

UCLASS()
class STRANCICEOPENWORLD_API AStranciceTransitPreview : public AActor
{
    GENERATED_BODY()

public:
    AStranciceTransitPreview();

    UFUNCTION(BlueprintCallable, Category = "Strancice|Import")
    bool Configure(const FString& InTitle, const TArray<UStaticMesh*>& Meshes, const TArray<FTransform>& Closed,
        const TArray<FTransform>& Open, const TArray<int32>& Collisions, const TArray<FVector>& FloorSpots);

    UFUNCTION(BlueprintCallable, Category = "Strancice|Import")
    bool ConfigureService(const FString& InServiceTitle, const TArray<FVector>& Path,
        const TArray<FVector>& Stops, const TArray<FString>& StopNames, const TArray<float>& Timing,
        const TArray<int32>& Exterior, bool bAllowRide);

    FText Prompt(bool bInside, const FVector& Position) const;
    FText Interact(AStranciceCharacter& Character, bool& bInside);
    void ClearPreview();
    double InteractionDistance(const FVector& Position) const;
    FString ServiceSummary(double Minute) const;
    bool CanSellTickets() const { return bEnableService && bRideAllowed; }
    bool RoadObstacle(FVector& Position) const;

protected:
    virtual void BeginPlay() override;

private:
    bool OpenPreview();
    void SetDoors(bool bOpen);
    bool GoToCoach(AStranciceCharacter& Character, int32 Index);
    Strancice::Living::TransitFrame ServiceFrame(double Minute) const;
    double ClockMinute() const;
    int32 NearbyStop(const FVector& Position) const;
    void UpdateService();
    void SeatPassengers(int32 Count);
    FVector CabinOffset() const;

    UPROPERTY() FString Title;
    UPROPERTY() TArray<FStranciceTransitPart> Parts;
    UPROPERTY() TArray<FVector> BoardingSpots;
    UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> PreviewMeshes;
    UPROPERTY(Transient) TArray<TObjectPtr<UPointLightComponent>> CabinLights;
    UPROPERTY(Transient) TArray<TObjectPtr<USkeletalMeshComponent>> Passengers;
    UPROPERTY() FString ServiceTitle;
    UPROPERTY() TArray<FVector> ServiceWaypoints;
    UPROPERTY() TArray<FVector> ServiceStops;
    UPROPERTY() TArray<FString> ServiceStopNames;
    UPROPERTY() TArray<float> ServiceTiming;
    UPROPERTY() TArray<int32> ExteriorParts;
    UPROPERTY() bool bRideAllowed = false;
    UPROPERTY() TObjectPtr<USceneComponent> ExteriorRoot;
    UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> ExteriorMeshes;
    TArray<double> RouteDistances;
    FTimerHandle ServiceTimer;
    int32 RideDestination = INDEX_NONE;
    double RideArrival = -1.;
    bool bEnableService = false;
    bool bExteriorOpen = false;
    int32 CurrentCoach = 0;
    bool bDoorsOpen = false;
};
