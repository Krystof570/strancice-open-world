#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Engine/TimerHandle.h"
#include "StranciceWorldAudio.generated.h"

class UStranciceWorkContent;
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

    UFUNCTION(BlueprintCallable, Category = "Strancice|Audio")
    void ConfigureWorkAudio(UStranciceWorkContent* Content);

    void UpdateWorkAmbience(double Daylight, float WindLevel);
    void PlayWorkCue(FName Name, const FVector& Position, float Volume=1.f, float Duration=0.f);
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

    UPROPERTY()
    TObjectPtr<UStranciceWorkContent> WorkContent;
    UPROPERTY()
    TObjectPtr<UAudioComponent> Wind;
    UPROPERTY()
    TObjectPtr<UAudioComponent> Rain;
    UPROPERTY()
    TArray<TObjectPtr<USoundWave>> Grass;
    FTimerHandle ThunderTimer;
    int32 PreviousGrass = INDEX_NONE;

    int32 PreviousAsphalt = INDEX_NONE;
    int32 PreviousGravel = INDEX_NONE;
};
