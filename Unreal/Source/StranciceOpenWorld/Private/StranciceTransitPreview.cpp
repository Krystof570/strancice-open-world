#include "StranciceTransitPreview.h"

#include "Components/CapsuleComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SceneComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "StranciceCharacter.h"
#include "StranciceWorldAudio.h"

namespace
{
const FVector PreviewOffset(0, 0, -4850);
}

AStranciceTransitPreview::AStranciceTransitPreview()
{
    PrimaryActorTick.bCanEverTick = false;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Root")));
}

bool AStranciceTransitPreview::Configure(const FString& InTitle, const TArray<UStaticMesh*>& Meshes,
    const TArray<FTransform>& Closed, const TArray<FTransform>& Open, const TArray<int32>& Collisions,
    const TArray<FVector>& FloorSpots)
{
    if (InTitle.IsEmpty() || FloorSpots.IsEmpty() || Meshes.IsEmpty() || Meshes.Num() != Closed.Num()
        || Closed.Num() != Open.Num() || Meshes.Contains(nullptr))
        return false;
    Modify();
    Title = InTitle;
    BoardingSpots = FloorSpots;
    Parts.Reset();
    for (int32 Index = 0; Index < Meshes.Num(); ++Index)
    {
        auto& Part = Parts.AddDefaulted_GetRef();
        Part.Mesh = Meshes[Index];
        Part.Closed = Closed[Index];
        Part.Open = Open[Index];
        Part.bColliding = Collisions.Contains(Index);
    }
    return true;
}

bool AStranciceTransitPreview::OpenPreview()
{
    if (Parts.IsEmpty()) return false;
    for (const auto& Part : Parts)
    {
        auto* Mesh = Part.Mesh.LoadSynchronous();
        if (!Mesh)
        {
            ClearPreview();
            return false;
        }
        auto* Component = NewObject<UStaticMeshComponent>(this);
        Component->SetupAttachment(GetRootComponent());
        Component->SetStaticMesh(Mesh);
        Component->SetRelativeTransform(Part.Closed);
        Component->AddLocalOffset(PreviewOffset);
        Component->SetCollisionProfileName(Part.bColliding ? TEXT("BlockAll") : TEXT("NoCollision"));
        Component->SetCanEverAffectNavigation(false);
        Component->SetCastShadow(false);
        AddInstanceComponent(Component);
        Component->RegisterComponent();
        PreviewMeshes.Add(Component);
    }
    for (const FVector& Floor : BoardingSpots)
    {
        auto* Light = NewObject<UPointLightComponent>(this);
        Light->SetupAttachment(GetRootComponent());
        Light->SetRelativeLocation(Floor + PreviewOffset + FVector(0, 0, 155));
        Light->SetIntensity(460);
        Light->SetAttenuationRadius(1150);
        Light->SetCastShadows(false);
        AddInstanceComponent(Light);
        Light->RegisterComponent();
        CabinLights.Add(Light);
    }
    return true;
}

void AStranciceTransitPreview::SetDoors(bool bOpen)
{
    if (bDoorsOpen == bOpen) return;
    bDoorsOpen = bOpen;
    for (int32 Index = 0; Index < Parts.Num(); ++Index)
    {
        const auto& Part = Parts[Index];
        if (Part.Closed.Equals(Part.Open)) continue;
        const auto& Transform = bOpen ? Part.Open : Part.Closed;
        PreviewMeshes[Index]->SetRelativeLocationAndRotation(Transform.GetLocation() + PreviewOffset, Transform.GetRotation());
    }
    for (TActorIterator<AStranciceWorldAudio> It(GetWorld()); It; ++It)
    {
        const FVector SoundLocation = GetActorLocation() + PreviewOffset + BoardingSpots[CurrentCoach];
        It->PlayCue(bOpen ? TEXT("Door_Open") : TEXT("Door_Close"), SoundLocation, .36f);
        break;
    }
}

FText AStranciceTransitPreview::Prompt(bool bInside) const
{
    if (!bInside) return FText::FromString(Title + TEXT(" · prohlídka stojícího vozidla"));
    return FText::FromString(BoardingSpots.IsValidIndex(CurrentCoach + 1)
        ? TEXT("Přejít do dalšího vozu") : TEXT("Vystoupit na nádraží"));
}

bool AStranciceTransitPreview::GoToCoach(AStranciceCharacter& Character, int32 Index)
{
    const FVector Feet = GetActorTransform().TransformPosition(BoardingSpots[Index] + PreviewOffset);
    const float Height = Character.GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
    if (!Character.TeleportTo(Feet + FVector(0, 0, Height + 4.f), GetActorRotation())) return false;
    Character.GetCharacterMovement()->StopMovementImmediately();
    CurrentCoach = Index;
    return true;
}

FText AStranciceTransitPreview::Interact(AStranciceCharacter& Character, bool& bInside)
{
    if (!bInside)
    {
        if (!Character.GetCharacterMovement()->IsMovingOnGround() || !OpenPreview())
            return FText::FromString(TEXT("Prohlídka není dostupná z tohoto místa."));
        const FTransform Outside = Character.GetActorTransform();
        SetDoors(true);
        if (!GoToCoach(Character, 0))
        {
            ClearPreview();
            return FText::FromString(TEXT("Nástupní prostor se nepodařilo najít."));
        }
        Character.SetTransitReturn(Outside);
        bInside = true;
        return FText::FromString(Title + TEXT(" · prohlídka interiéru"));
    }
    if (BoardingSpots.IsValidIndex(CurrentCoach + 1) && GoToCoach(Character, CurrentCoach + 1))
    {
        SetDoors(!bDoorsOpen);
        return Prompt(true);
    }
    const FTransform Outside = Character.GetLifeSaveTransform();
    SetDoors(false);
    if (!Character.TeleportTo(Outside.GetLocation(), Outside.Rotator()))
        return FText::FromString(TEXT("Výstup blokuje překážka."));
    Character.GetCharacterMovement()->StopMovementImmediately();
    Character.ClearTransitReturn();
    bInside = false;
    ClearPreview();
    return FText::FromString(TEXT("Jsi zpět u nádraží."));
}

void AStranciceTransitPreview::ClearPreview()
{
    for (const auto& Component : PreviewMeshes)
        if (Component) Component->DestroyComponent();
    for (const auto& Light : CabinLights)
        if (Light) Light->DestroyComponent();
    PreviewMeshes.Reset();
    CabinLights.Reset();
    bDoorsOpen = false;
    CurrentCoach = 0;
}
