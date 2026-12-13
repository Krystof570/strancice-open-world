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

    UFUNCTION(BlueprintCallable, Category = "Strancice|Audio")
    void ConfigureLivingBank(const TMap<FName, USoundWave*>& Sounds);

    USoundWave* FindCue(FName Name) const { return LivingBank.FindRef(Name); }
    int32 GetLivingBankSize() const { return LivingBank.Num(); }
    void PlayCue(FName Name, const FVector& Position, float Gain = 1.f);
    void PlayWitnessSiren(const FVector& Position);
    void UpdateLifeMix(bool bNight, float Wind, float Rain, bool bThunder);
    void PlayFootstep(const FHitResult& Floor, float SpeedCmPerSecond);

protected:
    virtual void BeginPlay() override;

private:
    UPROPERTY(VisibleAnywhere)
    TObjectPtr<UAudioComponent> OutdoorLoop;

    UPROPERTY()
    TObjectPtr<UAudioComponent> WindLoop;

    UPROPERTY()
    TObjectPtr<UAudioComponent> RainLoop;

    UPROPERTY()
    TMap<FName, TObjectPtr<USoundWave>> LivingBank;

    UPROPERTY()
    TObjectPtr<USoundWave> Ambience;

    UPROPERTY()
    TArray<TObjectPtr<USoundWave>> Asphalt;

    UPROPERTY()
    TArray<TObjectPtr<USoundWave>> Gravel;
    UPROPERTY()
    TArray<TObjectPtr<USoundWave>> Grass;

    UPROPERTY(Transient)
    TObjectPtr<USoundAttenuation> FootstepAttenuation;

    int32 PreviousAsphalt = INDEX_NONE;
    int32 PreviousGravel = INDEX_NONE;
    int32 PreviousGrass = INDEX_NONE;
    bool bStorm = false;
};
