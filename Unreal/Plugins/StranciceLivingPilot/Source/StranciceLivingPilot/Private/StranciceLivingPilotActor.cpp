#include "StranciceLivingPilotActor.h"

#include "Components/InstancedStaticMeshComponent.h"
#include "Components/SceneComponent.h"
#include "Engine/StaticMesh.h"
#include "GameFramework/Pawn.h"
#include "Kismet/GameplayStatics.h"
#include "Modules/ModuleManager.h"
#include "UObject/ConstructorHelpers.h"

IMPLEMENT_MODULE(FDefaultModuleImpl, StranciceLivingPilot)

namespace
{
constexpr double TickStep = 0.05;
constexpr double CmPerM = 100.0;
constexpr double TwoPi = 6.283185307179586;
constexpr int32 CarParts = 2;
constexpr int32 CarWheels = 4;
constexpr int32 PersonParts = 5;

FVector Position(StrancicePilot::Point P)
{
    return FVector(P.x, P.y, P.z) * CmPerM;
}

FTransform Part(const FVector& Origin, const FQuat& Yaw, const FVector& Offset, const FVector& Scale,
    FQuat LocalRotation = FQuat::Identity)
{
    return FTransform(Yaw * LocalRotation, Origin + Yaw.RotateVector(Offset), Scale);
}

void SetParts(UInstancedStaticMeshComponent& Component, const TArray<FTransform>& Instances, bool bCreate)
{
    if (Instances.IsEmpty())
    {
        return;
    }
    if (bCreate)
    {
        Component.AddInstances(Instances, false, true, false);
    }
    else
    {
        Component.BatchUpdateInstancesTransforms(0, Instances, true, true, true);
    }
}
}

AStranciceLivingPilotActor::AStranciceLivingPilotActor()
{
    PrimaryActorTick.bCanEverTick = true;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("PilotRoot")));

    Cars = CreateDefaultSubobject<UInstancedStaticMeshComponent>(TEXT("Cars"));
    Wheels = CreateDefaultSubobject<UInstancedStaticMeshComponent>(TEXT("Wheels"));
    Clothes = CreateDefaultSubobject<UInstancedStaticMeshComponent>(TEXT("PedestrianClothes"));
    Heads = CreateDefaultSubobject<UInstancedStaticMeshComponent>(TEXT("PedestrianHeads"));

    for (UInstancedStaticMeshComponent* Component : {Cars.Get(), Wheels.Get(), Clothes.Get(), Heads.Get()})
    {
        Component->SetupAttachment(GetRootComponent());
        Component->SetMobility(EComponentMobility::Movable);
        Component->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Component->SetGenerateOverlapEvents(false);
        Component->SetCanEverAffectNavigation(false);
    }
    static ConstructorHelpers::FObjectFinder<UStaticMesh> Cube(TEXT("/Engine/BasicShapes/Cube.Cube"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> Cylinder(TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> Sphere(TEXT("/Engine/BasicShapes/Sphere.Sphere"));
    Cars->SetStaticMesh(Cube.Object);
    Wheels->SetStaticMesh(Cylinder.Object);
    Clothes->SetStaticMesh(Cube.Object);
    Heads->SetStaticMesh(Sphere.Object);
}

void AStranciceLivingPilotActor::BeginPlay()
{
    Super::BeginPlay();
    if (GetNetMode() == NM_DedicatedServer)
    {
        SetActorTickEnabled(false);
        return;
    }

    Simulation = MakeUnique<StrancicePilot::Simulation>(
        FMath::Clamp(CarCount, 0, 16), FMath::Clamp(PedestrianCount, 0, 9));
    const int32 NumCars = static_cast<int32>(Simulation->Vehicles().size());
    const int32 NumPeople = static_cast<int32>(Simulation->PedestrianCount());
    CarTransforms.SetNum(NumCars * CarParts);
    WheelTransforms.SetNum(NumCars * CarWheels);
    ClothesTransforms.SetNum(NumPeople * PersonParts);
    HeadTransforms.SetNum(NumPeople);
    Steps.Init(0.0, NumPeople);
    DrawAgents(0.0, true);
}

void AStranciceLivingPilotActor::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    if (!Simulation)
    {
        return;
    }

    std::optional<StrancicePilot::Point> Blocker;
    if (bBrakeForPlayer)
    {
        const APawn* Player = UGameplayStatics::GetPlayerPawn(this, 0);
        if (Player)
        {
            const FVector Location = Player->GetActorLocation() / CmPerM;
            Blocker = StrancicePilot::Point{Location.X, Location.Y, Location.Z};
        }
    }

    Accumulator += FMath::Min(static_cast<double>(DeltaSeconds), .25);
    double Elapsed = 0;
    while (Accumulator >= TickStep)
    {
        Simulation->Step(TickStep, Blocker);
        Accumulator -= TickStep;
        Elapsed += TickStep;
    }
    if (Elapsed > 0)
    {
        DrawAgents(Elapsed, false);
    }
}

void AStranciceLivingPilotActor::DrawAgents(double Elapsed, bool bCreate)
{
    const FQuat Axle(FVector::ForwardVector, TwoPi * .25);
    for (int32 Index = 0; Index < CarTransforms.Num() / CarParts; ++Index)
    {
        const auto Pose = Simulation->VehiclePose(Index);
        const FVector Origin = Position(Pose.position);
        const FQuat Yaw = FQuat(FVector::UpVector, Pose.heading);
        CarTransforms[Index * CarParts] = Part(Origin, Yaw, FVector(0, 0, 55), FVector(4.10, 1.77, .63));
        CarTransforms[Index * CarParts + 1] = Part(Origin, Yaw, FVector(-26, 0, 101), FVector(2.15, 1.56, .42));
        for (int32 Wheel = 0; Wheel < CarWheels; ++Wheel)
        {
            const FVector Offset(Wheel < 2 ? 128 : -128, Wheel % 2 == 0 ? 76 : -76, 30);
            WheelTransforms[Index * CarWheels + Wheel] = Part(Origin, Yaw, Offset, FVector(.60, .60, .19), Axle);
        }
    }
    for (int32 Index = 0; Index < HeadTransforms.Num(); ++Index)
    {
        const auto Pose = Simulation->PedestrianPose(Index);
        const FVector Origin = Position(Pose.position);
        const FQuat Yaw = FQuat(FVector::UpVector, Pose.heading);
        Steps[Index] = FMath::Fmod(Steps[Index] + Elapsed * Pose.speed * 5.2, TwoPi);
        const double Swing = Pose.speed > 0 ? .43 * FMath::Sin(Steps[Index]) : 0;
        const int32 First = Index * PersonParts;
        HeadTransforms[Index] = Part(Origin, Yaw, FVector(0, 0, 160), FVector(.22, .21, .24));
        ClothesTransforms[First] = Part(Origin, Yaw, FVector(0, 0, 116), FVector(.21, .36, .51));
        for (int32 Side = 0; Side < 2; ++Side)
        {
            const double Sign = Side ? 1 : -1;
            const FQuat Leg = FQuat(FVector::RightVector, Sign * Swing);
            const FQuat Arm = FQuat(FVector::RightVector, -Sign * Swing * .75);
            ClothesTransforms[First + 1 + Side] = Part(Origin, Yaw,
                FVector(0, 10.1 * Sign, 84) + Leg.RotateVector(FVector(0, 0, -39)),
                FVector(.14, .14, .78), Leg);
            ClothesTransforms[First + 3 + Side] = Part(Origin, Yaw,
                FVector(0, 23 * Sign, 136) + Arm.RotateVector(FVector(0, 0, -23.5)),
                FVector(.105, .105, .47), Arm);
        }
    }
    SetParts(*Cars, CarTransforms, bCreate);
    SetParts(*Wheels, WheelTransforms, bCreate);
    SetParts(*Clothes, ClothesTransforms, bCreate);
    SetParts(*Heads, HeadTransforms, bCreate);
}
