#pragma once

#include "Kismet/BlueprintFunctionLibrary.h"
#include "StranciceMeshImportLibrary.generated.h"

class UStaticMesh;
class USkeletalMesh;
class USoundWave;

UCLASS()
class STRANCICEOPENWORLDEDITOR_API UStranciceMeshImportLibrary : public UBlueprintFunctionLibrary
{
    GENERATED_BODY()

public:
    /** Configure generated, immovable world geometry to collide against its own triangles. */
    UFUNCTION(BlueprintCallable, Category = "Strancice|Import")
    static bool ConfigureStaticCollision(UStaticMesh* Mesh, bool bDoubleSided);

    UFUNCTION(BlueprintCallable, Category = "Strancice|Import")
    static bool ValidateCharacterRig(USkeletalMesh* Mesh, const TMap<FName, FName>& BoneParents);

    UFUNCTION(BlueprintCallable, Category = "Strancice|Import")
    static bool ConfigureWorkVehiclePhysics(USkeletalMesh* Mesh, const TArray<FVector>& Centers,
        const TArray<FVector>& Dimensions);

    UFUNCTION(BlueprintCallable, Category = "Strancice|Import")
    static bool ValidateWorkMorphs(USkeletalMesh* Mesh, const TArray<FName>& TargetNames, int32 LODCount);

    UFUNCTION(BlueprintCallable, Category = "Strancice|Import")
    static bool ValidateWorkSound(USoundWave* Sound, int32 Channels);
};
