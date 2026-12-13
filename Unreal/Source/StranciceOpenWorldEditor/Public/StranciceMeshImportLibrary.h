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
    static bool ConfigureFleetCollision(USkeletalMesh* Mesh, const TArray<FVector>& ChassisHull,
        const TArray<FVector>& CabinHull);

    UFUNCTION(BlueprintCallable, Category = "Strancice|Import")
    static bool ValidateFleetMorphs(USkeletalMesh* Mesh, const TArray<FName>& Names, int32 NumLODs);

    UFUNCTION(BlueprintCallable, Category = "Strancice|Import")
    static bool ValidateWorkSound(USoundWave* Sound, int32 Channels);
};
