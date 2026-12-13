#include "StranciceTransitPreview.h"

#include "Algo/LowerBound.h"
#include "Animation/AnimSequence.h"
#include "Components/CapsuleComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SceneComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "LivingWorld/LivingSimulation.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "StranciceCharacter.h"
#include "StrancicePlayerController.h"
#include "StrancicePlayerVisual.h"
#include "StranciceWorldAudio.h"
#include "TimerManager.h"

namespace
{
const FVector PreviewOffset(0, 0, -4850);

Strancice::Living::TransitSchedule Timetable(const TArray<float>& Values)
{
    return {Values[0], Values[1], Values[2], Values[3], Values[4], Values[5]};
}
}

AStranciceTransitPreview::AStranciceTransitPreview()
{
    PrimaryActorTick.bCanEverTick = false;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Root")));
    ExteriorRoot = CreateDefaultSubobject<USceneComponent>(TEXT("ExteriorRoot"));
    ExteriorRoot->SetupAttachment(GetRootComponent());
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

bool AStranciceTransitPreview::ConfigureService(const FString& InServiceTitle, const TArray<FVector>& Path,
    const TArray<FVector>& Stops, const TArray<FString>& StopNames, const TArray<float>& Timing,
    const TArray<int32>& Exterior, bool bAllowRide)
{
    if (Path.Num() < 2 || Stops.Num() != StopNames.Num() || Stops.Num() != (bAllowRide ? 2 : 1)
        || Timing.Num() != 6 || Exterior.IsEmpty() || Exterior.ContainsByPredicate([this](int32 Index) {
            return !Parts.IsValidIndex(Index);
        }))
        return false;
    Modify();
    ServiceTitle = InServiceTitle;
    ServiceWaypoints = Path;
    ServiceStops = Stops;
    ServiceStopNames = StopNames;
    ServiceTiming = Timing;
    ExteriorParts = Exterior;
    bRideAllowed = bAllowRide;
    return true;
}

void AStranciceTransitPreview::BeginPlay()
{
    Super::BeginPlay();
    bEnableService = ServiceWaypoints.Num() > 1 && ServiceTiming.Num() == 6
        && !FParse::Param(FCommandLine::Get(), TEXT("NoTransit"));
    if (!bEnableService) return;
    RouteDistances.Add(0.);
    for (int32 I = 1; I < ServiceWaypoints.Num(); ++I)
        RouteDistances.Add(RouteDistances.Last() + FVector::Dist2D(ServiceWaypoints[I-1], ServiceWaypoints[I]));
    GetWorldTimerManager().SetTimer(ServiceTimer, this, &AStranciceTransitPreview::UpdateService, .1f, true);
}

double AStranciceTransitPreview::ClockMinute() const
{
    const auto* Player = Cast<AStrancicePlayerController>(GetWorld()->GetFirstPlayerController());
    const double Life = Player ? Player->LifeWorldMinute() : -1.;
    return Life >= 0. ? Life : 470. + GetWorld()->GetTimeSeconds();
}

Strancice::Living::TransitFrame AStranciceTransitPreview::ServiceFrame(double Minute) const
{
    return bEnableService ? Strancice::Living::TransitAt(Timetable(ServiceTiming), Minute)
                          : Strancice::Living::TransitFrame{};
}

void AStranciceTransitPreview::UpdateService()
{
    const auto Frame = ServiceFrame(ClockMinute());
    if (!Frame.Present || RouteDistances.IsEmpty())
    {
        ExteriorRoot->SetVisibility(false, true);
        return;
    }
    const double Along = RouteDistances.Last() * Frame.Progress;
    const int32 Next = FMath::Clamp(Algo::LowerBound(RouteDistances, Along), 1, RouteDistances.Num() - 1);
    const double Span = RouteDistances[Next] - RouteDistances[Next - 1];
    const FVector A = ServiceWaypoints[Next - 1], B = ServiceWaypoints[Next];
    const FVector Position = FMath::Lerp(A, B, Span > 0. ? (Along - RouteDistances[Next - 1]) / Span : 0.);
    const auto* Player = GetWorld()->GetFirstPlayerController();
    const auto* Pawn = Player ? Player->GetPawn() : nullptr;
    const double Range = ExteriorMeshes.IsEmpty() ? 17500. : 21000.;
    const bool bShow = Pawn && FVector::DistSquared2D(Pawn->GetActorLocation(), Position) < FMath::Square(Range);
    if (!bShow)
    {
        for (auto& Mesh : ExteriorMeshes)
            if (Mesh) Mesh->DestroyComponent();
        ExteriorMeshes.Reset();
        return;
    }
    if (ExteriorMeshes.IsEmpty())
    {
        for (int32 Index : ExteriorParts)
        {
            auto* Component = NewObject<UStaticMeshComponent>(this);
            Component->SetupAttachment(ExteriorRoot);
            Component->SetStaticMesh(Parts[Index].Mesh.LoadSynchronous());
            Component->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            Component->SetCanEverAffectNavigation(false);
            Component->SetCastShadow(false);
            AddInstanceComponent(Component);
            Component->RegisterComponent();
            ExteriorMeshes.Add(Component);
        }
        bExteriorOpen = Frame.Stop < 0;
        if (!bRideAllowed)
            for (TActorIterator<AStranciceWorldAudio> It(GetWorld()); It; ++It)
            {
                It->PlayCue(TEXT("Vltava_Pass"), Position, .28f);
                break;
            }
    }
    ExteriorRoot->SetWorldLocationAndRotation(Position, ((B - A) * (Frame.Reverse ? -1. : 1.)).Rotation());
    ExteriorRoot->SetVisibility(true, true);
    if (bExteriorOpen != (Frame.Stop >= 0))
    {
        bExteriorOpen = Frame.Stop >= 0;
        for (int32 I = 0; I < ExteriorParts.Num(); ++I)
        {
            const auto& Part = Parts[ExteriorParts[I]];
            ExteriorMeshes[I]->SetRelativeTransform(bExteriorOpen ? Part.Open : Part.Closed);
        }
        if (bRideAllowed && !bExteriorOpen)
            for (TActorIterator<AStranciceWorldAudio> It(GetWorld()); It; ++It)
            {
                It->PlayCue(TEXT("Bus_Pull_Away"), Position, .34f);
                break;
            }
    }
}

bool AStranciceTransitPreview::RoadObstacle(FVector& Position) const
{
    if (!bRideAllowed || ExteriorMeshes.IsEmpty() || !ServiceFrame(ClockMinute()).Present)
        return false;
    Position = ExteriorRoot->GetComponentLocation();
    return true;
}

FString AStranciceTransitPreview::ServiceSummary(double Minute) const
{
    if (!bEnableService) return FString();
    FString Display = ServiceTitle + TEXT(" · fiktivní herní jízdní řád");
    const auto Spec = Timetable(ServiceTiming);
    for (int32 Index = 0; Index < ServiceStopNames.Num(); ++Index)
    {
        const double Visit = Strancice::Living::NextTransitVisit(Spec, Minute, Index);
        if (Visit < 0.) continue;
        const int32 At = FMath::FloorToInt(FMath::Fmod(Visit, 1440.));
        Display += FString::Printf(TEXT("\n%s · %02d:%02d%s"), *ServiceStopNames[Index], At / 60, At % 60,
            FMath::FloorToInt(Visit / 1440.) > FMath::FloorToInt(Minute / 1440.) ? TEXT(" zítra") : TEXT(""));
    }
    if (!bRideAllowed) Display += TEXT("\nVizuální provoz · nástup čeká na ověření nástupiště.");
    return Display;
}

int32 AStranciceTransitPreview::NearbyStop(const FVector& Position) const
{
    if (!CanSellTickets()) return INDEX_NONE;
    for (int32 I = 0; I < ServiceStops.Num(); ++I)
        if (FVector::DistSquared(ServiceStops[I], Position) <= FMath::Square(530.)) return I;
    return INDEX_NONE;
}

double AStranciceTransitPreview::InteractionDistance(const FVector& Position) const
{
    const int32 Stop = NearbyStop(Position);
    if (Stop != INDEX_NONE) return FVector::DistSquared(ServiceStops[Stop], Position);
    const double Distance = FVector::DistSquared(GetActorLocation(), Position);
    return Distance <= FMath::Square(220.) ? Distance : TNumericLimits<double>::Max();
}

FVector AStranciceTransitPreview::CabinOffset() const
{
    if (!bRideAllowed || ServiceStops.Num() != 2) return PreviewOffset;
    return (ServiceStops[0] + ServiceStops[1]) * .5 - GetActorLocation() + PreviewOffset;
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
        Component->AddLocalOffset(CabinOffset());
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
        Light->SetRelativeLocation(Floor + CabinOffset() + FVector(0, 0, 155));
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
        PreviewMeshes[Index]->SetRelativeLocationAndRotation(Transform.GetLocation() + CabinOffset(), Transform.GetRotation());
    }
    for (TActorIterator<AStranciceWorldAudio> It(GetWorld()); It; ++It)
    {
        const FVector SoundLocation = GetActorLocation() + CabinOffset() + BoardingSpots[CurrentCoach];
        It->PlayCue(bOpen ? TEXT("Door_Open") : TEXT("Door_Close"), SoundLocation, .36f);
        break;
    }
}

FText AStranciceTransitPreview::Prompt(bool bInside, const FVector& Position) const
{
    if (bInside && RideDestination != INDEX_NONE)
        return FText::FromString(ClockMinute() >= RideArrival ? TEXT("Vystoupit") : TEXT("Jízda · počkej na zastávku"));
    const int32 Stop = NearbyStop(Position);
    if (!bInside && Stop != INDEX_NONE)
        return FText::FromString(ServiceStopNames[Stop] + TEXT(" · Pomezí"));
    if (!bInside) return FText::FromString(Title + TEXT(" · prohlídka stojícího vozidla"));
    return FText::FromString(BoardingSpots.IsValidIndex(CurrentCoach + 1)
        ? TEXT("Přejít do dalšího vozu") : TEXT("Vystoupit na nádraží"));
}

bool AStranciceTransitPreview::GoToCoach(AStranciceCharacter& Character, int32 Index)
{
    const FVector Feet = GetActorTransform().TransformPosition(BoardingSpots[Index] + CabinOffset());
    const float Height = Character.GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
    if (!Character.TeleportTo(Feet + FVector(0, 0, Height + 4.f), GetActorRotation())) return false;
    Character.GetCharacterMovement()->StopMovementImmediately();
    CurrentCoach = Index;
    return true;
}

void AStranciceTransitPreview::SeatPassengers(int32 Count)
{
    const FName Profiles[] = {TEXT("Walker_01"), TEXT("Walker_02"), TEXT("Walker_03")};
    for (TActorIterator<AStrancicePlayerVisual> It(GetWorld()); It; ++It)
    {
        auto* Sit = It->ResidentClips.FindRef(TEXT("Sit")).Get();
        if (!Sit) return;
        const int32 Visible = FMath::Min(Count, static_cast<int32>(UE_ARRAY_COUNT(Profiles)));
        for (int32 I = 0; I < Visible; ++I)
        {
            auto* Body = It->ResidentMeshes.FindRef(Profiles[I]).Get();
            if (!Body) continue;
            auto* Component = NewObject<USkeletalMeshComponent>(this);
            Component->SetupAttachment(GetRootComponent());
            Component->SetSkeletalMeshAsset(Body);
            Component->SetRelativeLocation(CabinOffset() + BoardingSpots[0] + FVector(-110. - I * 76., I % 2 ? 80. : -80., 0.));
            Component->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            Component->SetCastShadow(false);
            Component->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::OnlyTickPoseWhenRendered;
            AddInstanceComponent(Component);
            Component->RegisterComponent();
            Component->PlayAnimation(Sit, true);
            Passengers.Add(Component);
        }
        break;
    }
}

FText AStranciceTransitPreview::Interact(AStranciceCharacter& Character, bool& bInside)
{
    if (!bInside)
    {
        const int32 Stop = NearbyStop(Character.GetActorLocation());
        const auto Frame = ServiceFrame(ClockMinute());
        auto* Player = Cast<AStrancicePlayerController>(Character.GetController());
        const bool bRide = Stop != INDEX_NONE;
        if (bRide && (!Frame.Boarding || Frame.Stop != Stop))
            return FText::FromString(TEXT("Pomezí zatím nenastupuje. Další spoj je v telefonu."));
        if (bRide && (!Player || !Player->UseLifeBusTicket(false)))
            return FText::FromString(TEXT("Před nástupem kup autobusovou jízdenku v telefonu."));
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
        if (bRide)
        {
            RideDestination = 1 - Stop;
            RideArrival = Frame.Arrival;
            SeatPassengers(Frame.Passengers);
            SetDoors(false);
            Player->UseLifeBusTicket(true);
        }
        bInside = true;
        return FText::FromString(bRide ? TEXT("Pomezí · ") + ServiceStopNames[RideDestination]
            : Title + TEXT(" · prohlídka interiéru"));
    }
    if (RideDestination != INDEX_NONE && ClockMinute() < RideArrival)
        return FText::FromString(TEXT("Autobus je na cestě. Vystoupit lze v cíli."));
    if (BoardingSpots.IsValidIndex(CurrentCoach + 1) && GoToCoach(Character, CurrentCoach + 1))
    {
        SetDoors(!bDoorsOpen);
        return Prompt(true, Character.GetActorLocation());
    }
    FTransform Outside = Character.GetLifeSaveTransform();
    if (ServiceStops.IsValidIndex(RideDestination))
    {
        const FVector Stop = ServiceStops[RideDestination];
        const FCollisionQueryParams Query(SCENE_QUERY_STAT(StranciceBusExit), false, &Character);
        FHitResult Floor;
        if (!GetWorld()->LineTraceSingleByChannel(Floor, Stop + FVector(0, 0, 150), Stop - FVector(0, 0, 220),
            ECC_Visibility, Query) || Floor.ImpactNormal.Z < .68)
            return FText::FromString(TEXT("Výstupní povrch se ještě nepodařilo načíst."));
        Outside.SetLocation(Floor.ImpactPoint + FVector(0, 0, Character.GetCapsuleComponent()->GetScaledCapsuleHalfHeight() + 4));
    }
    const bool bArrivedByBus = RideDestination != INDEX_NONE;
    SetDoors(false);
    if (!Character.TeleportTo(Outside.GetLocation(), Outside.Rotator()))
        return FText::FromString(TEXT("Výstup blokuje překážka."));
    Character.GetCharacterMovement()->StopMovementImmediately();
    Character.ClearTransitReturn();
    bInside = false;
    ClearPreview();
    return FText::FromString(bArrivedByBus ? TEXT("Vystoupil/a jsi na zastávce.") : TEXT("Jsi zpět u nádraží."));
}

void AStranciceTransitPreview::ClearPreview()
{
    for (const auto& Component : PreviewMeshes)
        if (Component) Component->DestroyComponent();
    for (const auto& Light : CabinLights)
        if (Light) Light->DestroyComponent();
    for (const auto& Passenger : Passengers)
        if (Passenger) Passenger->DestroyComponent();
    PreviewMeshes.Reset();
    CabinLights.Reset();
    Passengers.Reset();
    RideDestination = INDEX_NONE;
    RideArrival = -1.;
    bDoorsOpen = false;
    CurrentCoach = 0;
}
