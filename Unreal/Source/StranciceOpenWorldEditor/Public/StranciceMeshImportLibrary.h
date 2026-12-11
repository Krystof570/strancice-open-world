#pragma once

#include "Kismet/BlueprintFunctionLibrary.h"
#include "StranciceMeshImportLibrary.generated.h"

class UStaticMesh;

UCLASS()
class STRANCICEOPENWORLDEDITOR_API UStranciceMeshImportLibrary : public UBlueprintFunctionLibrary
{
    GENERATED_BODY()

public:
    /** Configure generated, immovable world geometry to collide against its own triangles. */
    UFUNCTION(BlueprintCallable, Category = "Strancice|Import")
    static bool ConfigureStaticCollision(UStaticMesh* Mesh, bool bDoubleSided);
};
