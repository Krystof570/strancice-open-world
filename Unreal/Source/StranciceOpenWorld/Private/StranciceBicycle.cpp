#include "StranciceBicycle.h"

#include "Components/CapsuleComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "StranciceCharacter.h"

namespace
{
bool TraceGround(UWorld& World, FVector Point, const AActor& Ignored, FHitResult& Ground)
{
    FCollisionQueryParams Query(SCENE_QUERY_STAT(StranciceBicycleGround), true, &Ignored);
    return World.LineTraceSingleByChannel(Ground, Point + FVector(0, 0, 145),
        Point - FVector(0, 0, 170), ECC_Visibility, Query) && Ground.ImpactNormal.Z > .67;
}
}

AStranciceBicycle::AStranciceBicycle()
{
    PrimaryActorTick.bCanEverTick = false;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Root")));
    for (const FName Name : {FName(TEXT("Frame")), FName(TEXT("FrontWheel")), FName(TEXT("RearWheel")),
                            FName(TEXT("Steering")), FName(TEXT("Crank"))})
    {
        auto* Part = CreateDefaultSubobject<UStaticMeshComponent>(Name);
        Part->SetupAttachment(GetRootComponent());
        Part->SetMobility(EComponentMobility::Movable);
        Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Part->SetCanEverAffectNavigation(false);
        Parts.Add(Name, Part);
    }
}

bool AStranciceBicycle::Configure(const FString& InTitle, float InWheelRadius,
    const TMap<FName, UStaticMesh*>& Meshes, const TMap<FName, FVector>& Pivots)
{
    for (const auto& Pair : Parts)
        if (!Meshes.FindRef(Pair.Key) || !Pivots.Contains(Pair.Key)) return false;
    if (InWheelRadius <= 0.f || InTitle.IsEmpty()) return false;
    Modify();
    Title = InTitle;
    WheelRadius = InWheelRadius;
    for (const auto& Pair : Parts)
    {
        Pair.Value->Modify();
        Pair.Value->SetStaticMesh(Meshes.FindRef(Pair.Key));
        Pair.Value->SetRelativeLocation(Pivots.FindRef(Pair.Key));
    }
    return true;
}

void AStranciceBicycle::BeginPlay()
{
    Super::BeginPlay();
    FHitResult Floor;
    if (TraceGround(*GetWorld(), GetActorLocation(), *this, Floor))
        SetActorLocation(Floor.ImpactPoint);
}

bool AStranciceBicycle::Mount(AStranciceCharacter& Character)
{
    if (Rider.IsValid() || Character.IsRidingBicycle() || Character.GetVelocity().Size2D() > 200.)
        return false;
    FHitResult Floor;
    if (!TraceGround(*GetWorld(), GetActorLocation(), Character, Floor)) return false;
    const float Height = Character.GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
    const FVector Position = Floor.ImpactPoint + FVector(0, 0, Height + 3.f);
    if (!Character.TeleportTo(Position, FRotator(0, GetActorRotation().Yaw, 0))) return false;
    Rider = &Character;
    AttachToComponent(Character.GetRootComponent(), FAttachmentTransformRules::KeepWorldTransform);
    SetActorRelativeLocation(FVector(0, 0, -Height));
    SetActorRelativeRotation(FRotator::ZeroRotator);
    Character.SetBicycle(this);
    return true;
}

bool AStranciceBicycle::Dismount(AStranciceCharacter& Character)
{
    if (Rider.Get() != &Character || Character.GetVelocity().Size2D() > 125.) return false;
    const FTransform ParkedPose = GetActorTransform();
    const float Height = Character.GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
    for (const double Side : {-95., 95.})
    {
        FHitResult Floor;
        const FVector Point = GetActorLocation() + GetActorRightVector() * Side;
        if (TraceGround(*GetWorld(), Point, Character, Floor)
            && Character.TeleportTo(Floor.ImpactPoint + FVector(0, 0, Height + 3.f), Character.GetActorRotation()))
        {
            Drop();
            SetActorTransform(ParkedPose);
            return true;
        }
    }
    return false;
}

void AStranciceBicycle::Drop()
{
    DetachFromActor(FDetachmentTransformRules::KeepWorldTransform);
    if (auto* Character = Rider.Get()) Character->SetBicycle(nullptr);
    Rider.Reset();
    Animate(0., 0.f, false);
}

bool AStranciceBicycle::HasClearFront(const AStranciceCharacter& Character) const
{
    FCollisionQueryParams Query(SCENE_QUERY_STAT(StranciceBicycleFront), false, &Character);
    Query.AddIgnoredActor(this);
    const FVector Start = GetActorLocation() + FVector(0, 0, 42.);
    FHitResult Hit;
    return !GetWorld()->SweepSingleByChannel(Hit, Start, Start + GetActorForwardVector() * 102.,
        FQuat::Identity, ECC_Pawn, FCollisionShape::MakeSphere(24.f), Query);
}

void AStranciceBicycle::Animate(double Distance, float Steering, bool bPedalling)
{
    WheelAngle = FMath::Fmod(WheelAngle - FMath::RadiansToDegrees(Distance / WheelRadius), 360.);
    if (bPedalling) PedalAngle = FMath::Fmod(PedalAngle - Distance * .80, 360.);
    const float Yaw = FMath::Clamp(Steering, -1.f, 1.f) * 31.f;
    Parts.FindChecked(TEXT("RearWheel"))->SetRelativeRotation(FRotator(WheelAngle, 0, 0));
    Parts.FindChecked(TEXT("FrontWheel"))->SetRelativeRotation(FRotator(WheelAngle, Yaw, 0));
    Parts.FindChecked(TEXT("Steering"))->SetRelativeRotation(FRotator(0, Yaw, 0));
    Parts.FindChecked(TEXT("Crank"))->SetRelativeRotation(FRotator(PedalAngle, 0, 0));
}
