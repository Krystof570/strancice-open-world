#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "StranciceWorldAudio.generated.h"

class UAudioComponent;
class USoundAttenuation;
class USoundWave;
struct FHitResult;

UCLASS()
class STRANCICEOPENWORLD_API AStranciceWorldAudio : public AActor
{
    GENERATED_BODY()

public:
    AStranciceWorldAudio();

    UFUNCTION(BlueprintCallable, Category = "Strancice|Audio")
    void Configure(USoundWave* Ambience, const TArray<USoundWave*>& Asphalt, const TArray<USoundWave*>& Gravel);

    UFUNCTION(BlueprintPure, Category = "Strancice|Audio")
    bool HasCompleteAudio() const;

    void PlayFootstep(const FHitResult& Floor, float SpeedCmPerSecond);

protected:
    virtual void BeginPlay() override;

private:
    UPROPERTY(VisibleAnywhere)
    TObjectPtr<UAudioComponent> OutdoorLoop;

    UPROPERTY()
    TObjectPtr<USoundWave> Ambience;

    UPROPERTY()
    TArray<TObjectPtr<USoundWave>> Asphalt;

    UPROPERTY()
    TArray<TObjectPtr<USoundWave>> Gravel;

    UPROPERTY(Transient)
    TObjectPtr<USoundAttenuation> FootstepAttenuation;

    int32 PreviousAsphalt = INDEX_NONE;
    int32 PreviousGravel = INDEX_NONE;
};
