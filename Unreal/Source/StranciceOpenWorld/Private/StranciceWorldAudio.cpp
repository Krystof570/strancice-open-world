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
    WindLoop = CreateDefaultSubobject<UAudioComponent>(TEXT("WindLoop"));
    RainLoop = CreateDefaultSubobject<UAudioComponent>(TEXT("RainLoop"));
    for (UAudioComponent* Audio : {WindLoop.Get(), RainLoop.Get()})
    {
        Audio->SetupAttachment(GetRootComponent());
        Audio->bAutoActivate = false;
        Audio->bAllowSpatialization = false;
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
    const int32 Count = LivingBank.IsEmpty() ? 4 : 3;
    const auto MonoClips = [Count](const TArray<TObjectPtr<USoundWave>>& Clips)
    {
        return Clips.Num() == Count && !Clips.ContainsByPredicate([](const TObjectPtr<USoundWave>& Clip)
        {
            return !Clip || Clip->NumChannels != 1;
        });
    };
    return Ambience && Ambience->NumChannels == 2 && MonoClips(Asphalt) && MonoClips(Gravel);
}

void AStranciceWorldAudio::ConfigureLivingBank(const TMap<FName, USoundWave*>& Sounds)
{
    Modify();
    LivingBank.Reset();
    for (const auto& Pair : Sounds)
        if (Pair.Value) LivingBank.Add(Pair.Key, Pair.Value);
    const auto Steps = [this](const TCHAR* Surface, TArray<TObjectPtr<USoundWave>>& Set)
    {
        TArray<TObjectPtr<USoundWave>> Clips;
        for (int32 Index = 1; Index <= 3; ++Index)
            if (auto* Sound = FindCue(*FString::Printf(TEXT("Step_%s_%02d"), Surface, Index)))
                Clips.Add(Sound);
        if (Clips.Num() == 3) Set = MoveTemp(Clips);
    };
    Steps(TEXT("Asphalt"), Asphalt);
    Steps(TEXT("Gravel"), Gravel);
    Steps(TEXT("Grass"), Grass);
    if (USoundWave* Day = FindCue(TEXT("Village_Day"))) Ambience = Day;
}

void AStranciceWorldAudio::PlayCue(FName Name, const FVector& Position, float Gain)
{
    auto* Wave = FindCue(Name);
    if (!Wave || Wave->bLooping) return;
    UGameplayStatics::PlaySoundAtLocation(this, Wave, Position, FRotator::ZeroRotator,
        Gain, 1.f, 0.f, FootstepAttenuation);
}

void AStranciceWorldAudio::PlayWitnessSiren(const FVector& Position)
{
    if (auto* Wave = FindCue(TEXT("Police_Siren_Wail")))
        if (auto* Audio = UGameplayStatics::SpawnSoundAtLocation(this, Wave, Position, FRotator::ZeroRotator,
            .31f, 1.f, 0.f, FootstepAttenuation))
            Audio->FadeOut(5.f, 0.f);
}

void AStranciceWorldAudio::UpdateLifeMix(bool bNight, float Wind, float Rain, bool bThunder)
{
    if (LivingBank.IsEmpty()) return;
    if (auto* Village = FindCue(bNight ? TEXT("Village_Night") : TEXT("Village_Day")))
        if (OutdoorLoop->Sound != Village)
        {
            OutdoorLoop->SetSound(Village);
            OutdoorLoop->FadeIn(1.7f, .35f);
        }
    const auto WeatherLoop = [this](UAudioComponent& Audio, FName Name, float Gain)
    {
        if (Gain < .015f)
        {
            if (Audio.IsPlaying()) Audio.FadeOut(.75f, 0.f);
        }
        else if (Audio.IsPlaying()) Audio.SetVolumeMultiplier(Gain);
        else if (auto* Wave = FindCue(Name))
        {
            Audio.SetSound(Wave);
            Audio.FadeIn(1.f, Gain);
        }
    };
    WeatherLoop(*WindLoop, TEXT("Wind_Verge"), Wind);
    WeatherLoop(*RainLoop, TEXT("Rain_Steady"), Rain);
    if (bThunder && !bStorm)
        if (auto* Thunder = FindCue(TEXT("Thunder_Distant")))
            UGameplayStatics::PlaySound2D(this, Thunder, .34f);
    bStorm = bThunder;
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
    const bool bGrass = !bPaved && !Grass.IsEmpty() && Surface->ActorHasTag(TEXT("StranciceSurface.Terrain"));
    const TArray<TObjectPtr<USoundWave>>& Clips = bPaved ? Asphalt : bGrass ? Grass : Gravel;
    if (Clips.IsEmpty())
    {
        return;
    }

    int32& Previous = bPaved ? PreviousAsphalt : bGrass ? PreviousGrass : PreviousGravel;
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
