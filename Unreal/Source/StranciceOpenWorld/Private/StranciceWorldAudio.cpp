#include "StranciceWorldAudio.h"

#include "Components/AudioComponent.h"
#include "Engine/HitResult.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundAttenuation.h"
#include "Sound/SoundWave.h"

AStranciceWorldAudio::AStranciceWorldAudio()
{
    PrimaryActorTick.bCanEverTick = false;
    OutdoorLoop = CreateDefaultSubobject<UAudioComponent>(TEXT("OutdoorLoop"));
    SetRootComponent(OutdoorLoop);
    OutdoorLoop->bAutoActivate = false;
    OutdoorLoop->bAllowSpatialization = false;
}

void AStranciceWorldAudio::Configure(USoundWave* InAmbience, const TArray<USoundWave*>& InAsphalt,
    const TArray<USoundWave*>& InGravel)
{
    Modify();
    Ambience = InAmbience;
    Asphalt.Reset(InAsphalt.Num());
    Gravel.Reset(InGravel.Num());
    for (USoundWave* Sound : InAsphalt)
    {
        Asphalt.Add(Sound);
    }
    for (USoundWave* Sound : InGravel)
    {
        Gravel.Add(Sound);
    }
}

bool AStranciceWorldAudio::HasCompleteAudio() const
{
    const auto FourMonoClips = [](const TArray<TObjectPtr<USoundWave>>& Clips)
    {
        return Clips.Num() == 4 && !Clips.ContainsByPredicate([](const TObjectPtr<USoundWave>& Clip)
        {
            return !Clip || Clip->NumChannels != 1;
        });
    };
    return Ambience && Ambience->NumChannels == 2 && FourMonoClips(Asphalt) && FourMonoClips(Gravel);
}

void AStranciceWorldAudio::BeginPlay()
{
    Super::BeginPlay();

    FootstepAttenuation = NewObject<USoundAttenuation>(this);
    FootstepAttenuation->Attenuation.bAttenuate = true;
    FootstepAttenuation->Attenuation.bSpatialize = true;
    FootstepAttenuation->Attenuation.AttenuationShapeExtents = FVector(170.0, 0.0, 0.0);
    FootstepAttenuation->Attenuation.FalloffDistance = 1150.0f;

    if (Ambience)
    {
        OutdoorLoop->SetSound(Ambience);
        OutdoorLoop->FadeIn(1.7f, .42f);
    }
}

void AStranciceWorldAudio::PlayFootstep(const FHitResult& Floor, float SpeedCmPerSecond)
{
    const AActor* Surface = Floor.GetActor();
    if (!Surface || !FootstepAttenuation)
    {
        return;
    }
    const bool bPaved = Surface->ActorHasTag(TEXT("StranciceSurface.Asphalt"))
        || Surface->ActorHasTag(TEXT("StranciceSurface.Setts"))
        || Surface->ActorHasTag(TEXT("StranciceSurface.Walk"))
        || Surface->ActorHasTag(TEXT("StranciceSurface.Curb"));
    const TArray<TObjectPtr<USoundWave>>& Clips = bPaved ? Asphalt : Gravel;
    if (Clips.IsEmpty())
    {
        return;
    }

    int32& Previous = bPaved ? PreviousAsphalt : PreviousGravel;
    int32 Index = FMath::RandHelper(Clips.Num());
    if (Index == Previous && Clips.Num() > 1)
    {
        Index = (Index + 1) % Clips.Num();
    }
    Previous = Index;
    const float Volume = FMath::GetMappedRangeValueClamped(FVector2D(150, 620), FVector2D(.36, .72), SpeedCmPerSecond);
    UGameplayStatics::PlaySoundAtLocation(this, Clips[Index], Floor.ImpactPoint + FVector(0, 0, 9.0),
        FRotator::ZeroRotator, Volume, FMath::FRandRange(.96f, 1.04f), 0.0f, FootstepAttenuation);
}
