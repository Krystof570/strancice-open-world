#pragma once

#include "Commandlets/Commandlet.h"
#include "StranciceTerrainCommandlet.generated.h"

UCLASS()
class STRANCICEOPENWORLDEDITOR_API UStranciceTerrainCommandlet final : public UCommandlet
{
    GENERATED_BODY()

public:
    UStranciceTerrainCommandlet();
    virtual int32 Main(const FString& Params) override;
};
