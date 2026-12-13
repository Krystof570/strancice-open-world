#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "StrancicePlayerVisual.generated.h"

class UAnimInstance;
class UAnimSequence;
class USkeletalMesh;
class UStaticMesh;

UCLASS()
class STRANCICEOPENWORLD_API AStrancicePlayerVisual : public AActor
{
    GENERATED_BODY()

public:
    UPROPERTY(EditAnywhere, Category = "Strancice|Player")
    TObjectPtr<USkeletalMesh> Body;

    UPROPERTY(EditAnywhere, Category = "Strancice|Living World")
    TArray<TObjectPtr<UStaticMesh>> TrafficMeshes;

    UPROPERTY(EditAnywhere, Category = "Strancice|Living World")
    TMap<FName, TObjectPtr<USkeletalMesh>> ResidentMeshes;

    UPROPERTY(EditAnywhere, Category = "Strancice|Living World")
    TMap<FName, float> ResidentScales;

    UPROPERTY(EditAnywhere, Category = "Strancice|Living World")
    TMap<FName, TObjectPtr<UAnimSequence>> ResidentClips;

    UPROPERTY(EditAnywhere, Category = "Strancice|Player")
    TSubclassOf<UAnimInstance> RetargetedAnimation;
};
