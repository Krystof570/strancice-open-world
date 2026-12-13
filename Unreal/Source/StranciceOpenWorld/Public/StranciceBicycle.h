#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "StranciceBicycle.generated.h"

class AStranciceCharacter;
class UStaticMesh;
class UStaticMeshComponent;

UCLASS()
class STRANCICEOPENWORLD_API AStranciceBicycle : public AActor
{
    GENERATED_BODY()

public:
    AStranciceBicycle();

    UFUNCTION(BlueprintCallable, Category = "Strancice|Import")
    bool Configure(const FString& InTitle, float InWheelRadius, const TMap<FName, UStaticMesh*>& Meshes,
        const TMap<FName, FVector>& Pivots);

    const FString& GetTitle() const { return Title; }
    bool Mount(AStranciceCharacter& Character);
    bool Dismount(AStranciceCharacter& Character);
    void Drop();
    void Animate(double Distance, float Steering, bool bPedalling);
    bool HasClearFront(const AStranciceCharacter& Character) const;

protected:
    virtual void BeginPlay() override;

private:
    UPROPERTY()
    FString Title;
    UPROPERTY()
    float WheelRadius = 34.2f;
    UPROPERTY()
    TMap<FName, TObjectPtr<UStaticMeshComponent>> Parts;
    TWeakObjectPtr<AStranciceCharacter> Rider;
    float WheelAngle = 0.f;
    float PedalAngle = 0.f;
};
