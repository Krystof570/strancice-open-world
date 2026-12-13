#include "StranciceWorldAudio.h"

#include "StranciceWorkContent.h"
#include "Engine/World.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "TimerManager.h"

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
    Wind = CreateDefaultSubobject<UAudioComponent>(TEXT("WorkWind"));
    Rain = CreateDefaultSubobject<UAudioComponent>(TEXT("WorkRain"));
    for (UAudioComponent* Track : {Wind.Get(),Rain.Get()})
    {
        Track->SetupAttachment(OutdoorLoop);
        Track->bAutoActivate = false;
        Track->bAllowSpatialization = false;
    }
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

    if (WorkContent)
    {
        Wind->SetSound(WorkContent->Sound(TEXT("Wind_Verge")));
        Wind->FadeIn(1.f,.08f);
        if (FParse::Param(FCommandLine::Get(),TEXT("WorkRain")) || FParse::Param(FCommandLine::Get(),TEXT("WorkStorm")))
        {
            Rain->SetSound(WorkContent->Sound(TEXT("Rain_Steady")));
            Rain->FadeIn(1.f,.24f);
        }
        if (FParse::Param(FCommandLine::Get(),TEXT("WorkStorm")))
        {
            GetWorldTimerManager().SetTimer(ThunderTimer, FTimerDelegate::CreateWeakLambda(this,[this]
            {
                if (auto* Thunder = WorkContent->Sound(TEXT("Thunder_Distant")))
                    UGameplayStatics::PlaySound2D(this,Thunder,.36f);
            }),23.f,true,6.f);
        }
    }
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
    const bool bGreen = !Grass.IsEmpty() && (Surface->ActorHasTag(TEXT("StranciceSurface.Terrain"))
        || Surface->ActorHasTag(TEXT("StranciceSurface.Grass"))
        || Surface->ActorHasTag(TEXT("StranciceSurface.Landcover")));
    const TArray<TObjectPtr<USoundWave>>& Clips = bPaved ? Asphalt : (bGreen ? Grass : Gravel);
    if (Clips.IsEmpty())
    {
        return;
    }

    int32& Previous = bPaved ? PreviousAsphalt : (bGreen ? PreviousGrass : PreviousGravel);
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

void AStranciceWorldAudio::ConfigureWorkAudio(UStranciceWorkContent* Content)
{
    Modify();
    WorkContent = Content;
    if (!Content)
        return;
    Ambience = Content->Sound(TEXT("Village_Day"));
    Asphalt.Reset();
    Gravel.Reset();
    Grass.Reset();
    for (int32 I=1; I<=3; ++I)
    {
        Asphalt.Add(Content->Sound(*FString::Printf(TEXT("Step_Asphalt_%02d"),I)));
        Gravel.Add(Content->Sound(*FString::Printf(TEXT("Step_Gravel_%02d"),I)));
        Grass.Add(Content->Sound(*FString::Printf(TEXT("Step_Grass_%02d"),I)));
    }
}

void AStranciceWorldAudio::UpdateWorkAmbience(double Daylight, float WindLevel)
{
    if (!WorkContent)
        return;
    auto* NewLoop=WorkContent->Sound(Daylight>.16 ? TEXT("Village_Day") : TEXT("Village_Night"));
    if (NewLoop && OutdoorLoop->Sound != NewLoop)
    {
        OutdoorLoop->SetSound(NewLoop);
        OutdoorLoop->FadeIn(.75f,.36f);
    }
    Wind->SetVolumeMultiplier(FMath::Clamp(WindLevel,.06f,.24f));
}

void AStranciceWorldAudio::PlayWorkCue(FName Name, const FVector& Position, float Volume, float Duration)
{
    if (!WorkContent)
        return;
    auto* Clip=WorkContent->Sound(Name);
    if (!Clip)
        return;
    if (Duration>0.f)
    {
        if (auto* Voice=UGameplayStatics::SpawnSoundAtLocation(this,Clip,Position,FRotator::ZeroRotator,
            Volume,1.f,0.f,FootstepAttenuation))
            Voice->StopDelayed(Duration);
    }
    else
    {
        UGameplayStatics::PlaySoundAtLocation(this,Clip,Position,FRotator::ZeroRotator,
            Volume,1.f,0.f,FootstepAttenuation);
    }
}
