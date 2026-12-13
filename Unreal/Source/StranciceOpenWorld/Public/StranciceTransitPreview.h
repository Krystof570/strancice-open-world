#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "UObject/SoftObjectPtr.h"
#include "StranciceTransitPreview.generated.h"

class AStranciceCharacter;
class UStaticMesh;
class UStaticMeshComponent;
class UPointLightComponent;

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

    FText Prompt(bool bInside) const;
    FText Interact(AStranciceCharacter& Character, bool& bInside);
    void ClearPreview();

private:
    bool OpenPreview();
    void SetDoors(bool bOpen);
    bool GoToCoach(AStranciceCharacter& Character, int32 Index);

    UPROPERTY() FString Title;
    UPROPERTY() TArray<FStranciceTransitPart> Parts;
    UPROPERTY() TArray<FVector> BoardingSpots;
    UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> PreviewMeshes;
    UPROPERTY(Transient) TArray<TObjectPtr<UPointLightComponent>> CabinLights;
    int32 CurrentCoach = 0;
    bool bDoorsOpen = false;
};
