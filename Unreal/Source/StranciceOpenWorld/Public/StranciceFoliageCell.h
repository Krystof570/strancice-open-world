#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "StranciceFoliageCell.generated.h"

class UHierarchicalInstancedStaticMeshComponent;
class UStaticMesh;

UCLASS()
class STRANCICEOPENWORLD_API AStranciceFoliageCell : public AActor
{
    GENERATED_BODY()

public:
    AStranciceFoliageCell();

    UFUNCTION(BlueprintCallable, Category = "Strancice|Import")
    int32 Configure(UStaticMesh* Mesh, const TArray<FTransform>& Instances);

private:
    UPROPERTY(VisibleAnywhere)
    TObjectPtr<UHierarchicalInstancedStaticMeshComponent> Foliage;
};
