#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "StrancicePlayerVisual.generated.h"

class UAnimInstance;
class USkeletalMesh;
class UStranciceWorkContent;

UCLASS()
class STRANCICEOPENWORLD_API AStrancicePlayerVisual : public AActor
{
    GENERATED_BODY()

public:
    UPROPERTY(EditAnywhere, Category = "Strancice|Player")
    TObjectPtr<USkeletalMesh> Body;

    UPROPERTY(EditAnywhere, Category = "Strancice|Player")
    TSubclassOf<UAnimInstance> RetargetedAnimation;

    UPROPERTY(EditAnywhere, Category = "Strancice|Player")
    TObjectPtr<UStranciceWorkContent> WorkContent;
};
