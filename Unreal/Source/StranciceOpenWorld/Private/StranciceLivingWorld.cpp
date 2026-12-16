#include "StranciceLivingWorld.h"

#include "Animation/AnimSequence.h"
#include "Animation/AnimSingleNodeInstance.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/SceneComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Dom/JsonObject.h"
#include "DrawDebugHelpers.h"
#include "Engine/Engine.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "LivingWorld/LivingSimulation.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "Serialization/JsonSerializer.h"
#include "StranciceVehiclePawn.h"
#include "StrancicePlayerController.h"
#include "StrancicePlayerVisual.h"
#include "StranciceWorldAudio.h"
#include "StranciceTransitPreview.h"
#include "TimerManager.h"
#include "UObject/ConstructorHelpers.h"

namespace
{
using namespace Strancice::Living;
constexpr int32 Styles = 6;
const FLinearColor Colours[Styles] = {{.14f,.22f,.34f}, {.38f,.17f,.11f}, {.12f,.33f,.21f},
    {.38f,.37f,.33f}, {.30f,.19f,.32f}, {.11f,.12f,.14f}};

Point FromUE(FVector Position) { return {Position.X / 100, Position.Y / 100, Position.Z / 100}; }
FVector ToUE(Point Position) { return FVector(Position.X, Position.Y, Position.Z) * 100.; }

bool ReadPoint(const TSharedPtr<FJsonValue>& Value, Point& Result)
{
    const TArray<TSharedPtr<FJsonValue>>* Items = nullptr;
    return Value && Value->TryGetArray(Items) && Items->Num() == 3
        && (*Items)[0]->TryGetNumber(Result.X) && (*Items)[1]->TryGetNumber(Result.Y)
        && (*Items)[2]->TryGetNumber(Result.Z)
        && FMath::IsFinite(Result.X) && FMath::IsFinite(Result.Y) && FMath::IsFinite(Result.Z);
}

bool ReadTrafficPath(const TArray<TSharedPtr<FJsonValue>>& Entries, std::vector<Waypoint>& Path)
{
    if (Entries.Num() < 3) return false;
    for (const auto& Entry : Entries)
    {
        const TArray<TSharedPtr<FJsonValue>>* Items = nullptr;
        if (!Entry || !Entry->TryGetArray(Items) || Items->Num() != 6) return false;
        double Values[6];
        for (int32 Index = 0; Index < 6; ++Index)
            if (!(*Items)[Index]->TryGetNumber(Values[Index]) || !FMath::IsFinite(Values[Index])) return false;
        if (Values[3] < 5. || Values[3] > 50. || Values[4] < 0. || Values[4] > 65535.
            || Values[5] < 0. || Values[5] > 2. || Values[4] != FMath::FloorToDouble(Values[4]))
            return false;
        Path.push_back({{Values[0], Values[1], Values[2]}, Values[3] / 3.6, false,
            static_cast<unsigned>(Values[4]), static_cast<int>(Values[5])});
    }
    return Distance(Path.front().Position, Path.back().Position) <= .075;
}

bool ReadRoadNetwork(std::vector<Waypoint>& Pilot, std::vector<Route>& Routes)
{
    FString Text;
    TSharedPtr<FJsonObject> Root;
    if (!FFileHelper::LoadFileToString(Text, *FPaths::Combine(FPaths::ProjectContentDir(), TEXT("LivingWorld/RoadNetwork.json")))
        || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root) || !Root
        || Root->GetIntegerField(TEXT("schema")) != 1)
        return false;
    const TArray<TSharedPtr<FJsonValue>> *Paths = nullptr, *Legacy = nullptr;
    if (!Root->TryGetArrayField(TEXT("routes"), Paths) || !Root->TryGetArrayField(TEXT("pilot"), Legacy)
        || Paths->IsEmpty() || Paths->Num() > 32)
        return false;
    std::vector<Waypoint> ExtendedPilot;
    if (!ReadTrafficPath(*Legacy, ExtendedPilot)) return false;
    std::vector<Route> ExtendedRoutes;
    for (const auto& Value : *Paths)
    {
        const auto Entry = Value->AsObject();
        const TArray<TSharedPtr<FJsonValue>>* Points = nullptr;
        std::vector<Waypoint> Path;
        if (!Entry || !Entry->TryGetArrayField(TEXT("points"), Points) || !ReadTrafficPath(*Points, Path))
            return false;
        ExtendedRoutes.emplace_back(MoveTemp(Path));
    }
    Pilot = MoveTemp(ExtendedPilot);
    Routes = MoveTemp(ExtendedRoutes);
    return true;
}

FTransform Transform(Point Position, Point Heading, double Height, FVector Scale, bool bActive)
{
    const FVector Offset = ToUE(Position) + FVector(0, 0, Height);
    const FRotator Rotation(0., FMath::RadiansToDegrees(FMath::Atan2(Heading.Y, Heading.X)), 0.);
    return FTransform(Rotation, bActive ? Offset : FVector::ZeroVector, bActive ? Scale : FVector::ZeroVector);
}

void Present(UInstancedStaticMeshComponent& Mesh, const TArray<FTransform>& Instances)
{
    if (Mesh.GetInstanceCount() != Instances.Num())
    {
        Mesh.ClearInstances();
        Mesh.AddInstances(Instances, false, true, false);
    }
    else if (!Instances.IsEmpty())
    {
        Mesh.BatchUpdateInstancesTransforms(0, Instances, true, true, true);
    }
}
}

AStranciceLivingWorld::AStranciceLivingWorld()
{
    PrimaryActorTick.bCanEverTick = false;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Root")));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> Sphere(TEXT("/Engine/BasicShapes/Sphere.Sphere"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> Cube(TEXT("/Engine/BasicShapes/Cube.Cube"));
    const auto MakePart = [this](const FName Name, UStaticMesh* Mesh)
    {
        auto* Part = CreateDefaultSubobject<UInstancedStaticMeshComponent>(Name);
        Part->SetupAttachment(GetRootComponent());
        Part->SetMobility(EComponentMobility::Movable);
        Part->SetStaticMesh(Mesh);
        Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Part->SetCastShadow(false);
        Part->SetCanEverAffectNavigation(false);
        return Part;
    };
    for (int32 I = 0; I < Styles; ++I)
    {
        PedestrianBodies.Add(MakePart(*FString::Printf(TEXT("Residents%d"), I), Sphere.Object));
        const FName TrafficName(*FString::Printf(TEXT("Traffic%d"), I));
        CarBodies.Add(MakePart(TrafficName, Cube.Object));
    }
    Heads = MakePart(TEXT("Heads"), Sphere.Object);
}

AStranciceLivingWorld::~AStranciceLivingWorld() = default;

bool AStranciceLivingWorld::ReadPilotRoutes()
{
    FString Text;
    const FString Filename = FPaths::Combine(FPaths::ProjectContentDir(), TEXT("LivingWorld/Routes.json"));
    TSharedPtr<FJsonObject> Root;
    if (!FFileHelper::LoadFileToString(Text, *Filename)
        || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root) || !Root)
    {
        UE_LOG(LogTemp, Warning, TEXT("Strancice Living World route data is unavailable: %s"), *Filename);
        return false;
    }

    const TArray<TSharedPtr<FJsonValue>> *Lanes = nullptr, *WalkNodes = nullptr, *WalkEdges = nullptr,
        *Sites = nullptr, *Residents = nullptr, *Bays = nullptr;
    if (Root->GetIntegerField(TEXT("schema")) != 1 || !Root->TryGetArrayField(TEXT("lanes"), Lanes)
        || !Root->TryGetArrayField(TEXT("walk_nodes"), WalkNodes) || !Root->TryGetArrayField(TEXT("walk_edges"), WalkEdges)
        || !Root->TryGetArrayField(TEXT("sites"), Sites) || !Root->TryGetArrayField(TEXT("residents"), Residents)
        || !Root->TryGetArrayField(TEXT("parking"), Bays) || Lanes->Num() != 8)
    {
        return false;
    }
    std::vector<Waypoint> Road;
    for (const auto& Entry : *Lanes)
    {
        const auto Lane = Entry->AsObject();
        if (!Lane) return false;
        const double Limit = Lane->GetNumberField(TEXT("speed_kmh")) / 3.6;
        if (Limit <= 0 || !FMath::IsFinite(Limit)) return false;
        for (const auto& Value : Lane->GetArrayField(TEXT("points")))
        {
            Point P;
            if (!ReadPoint(Value, P)) return false;
            if (!Road.empty() && Distance(Road.back().Position, P) < .001)
                Road.back().Limit = Limit;
            else
                Road.push_back({P, Limit});
        }
    }

    std::vector<Point> Nodes;
    std::vector<WalkEdge> Edges;
    for (const auto& Value : *WalkNodes)
    {
        Point P;
        if (!ReadPoint(Value, P)) return false;
        Nodes.push_back(P);
    }
    for (const auto& Value : *WalkEdges)
    {
        const auto& Array = Value->AsArray();
        if (Array.Num() != 4) return false;
        const int32 A = static_cast<int32>(Array[0]->AsNumber());
        const int32 B = static_cast<int32>(Array[1]->AsNumber());
        if (A < 0 || B < 0 || static_cast<std::size_t>(A) >= Nodes.size() || static_cast<std::size_t>(B) >= Nodes.size())
            return false;
        Point P;
        const bool bPortal = ReadPoint(Array[2], P);
        Edges.push_back({static_cast<std::size_t>(A), static_cast<std::size_t>(B), P, bPortal,
                         !Array[3]->AsString().IsEmpty()});
    }

    TMap<FString, int32> Stops;
    for (const auto& Value : *Sites)
    {
        const auto Site = Value->AsObject();
        if (!Site) return false;
        Stops.Add(Site->GetStringField(TEXT("id")), Site->GetIntegerField(TEXT("walk_node")));
    }
    std::vector<Commute> Trips;
    for (const auto& Value : *Residents)
    {
        const auto Resident = Value->AsObject();
        if (!Resident) return false;
        const FString Home = Resident->GetStringField(TEXT("home"));
        const FString Work = Resident->GetStringField(TEXT("work"));
        const auto* Start = Stops.Find(Home);
        const auto* End = Stops.Find(Work);
        if (!Start || !End) return false;
        auto Out = FindWalkRoute(Nodes, Edges, *Start, *End);
        auto Back = FindWalkRoute(Nodes, Edges, *End, *Start);
        if (Out.Length() == 0 || Back.Length() == 0)
        {
            UE_LOG(LogTemp, Warning, TEXT("Living World ignored a disconnected walk route %s to %s"), *Home, *Work);
            continue;
        }
        Trips.push_back({MoveTemp(Out), MoveTemp(Back), Resident->GetNumberField(TEXT("depart")),
                         Resident->GetNumberField(TEXT("return_at"))});
    }
    std::vector<Waypoint> Parking;
    if (!Bays->IsEmpty())
    {
        const auto Bay = (*Bays)[0]->AsObject();
        if (!Bay) return false;
        for (const auto& Value : Bay->GetArrayField(TEXT("points")))
        {
            Point P;
            if (!ReadPoint(Value, P)) return false;
            Parking.push_back({P});
        }
    }
    if (Road.size() < 3 || Distance(Road.front().Position, Road.back().Position) > .075)
        return false;

    const TCHAR* CommandLine = FCommandLine::Get();
    std::vector<Route> Extended;
    const bool bWide = GetWorld()->GetMapName().EndsWith(TEXT("L_Strancice_CompleteWorld"));
    if (bWide && !FParse::Param(CommandLine, TEXT("PilotTraffic")) && !ReadRoadNetwork(Road, Extended))
        UE_LOG(LogTemp, Warning, TEXT("Strancice road network data failed validation. Using the original pilot."));
    const Configuration Config{
        bEnablePedestrians && !FParse::Param(CommandLine, TEXT("NoPedestrians")) ? PedestrianCount : 0,
        bEnableTraffic && !FParse::Param(CommandLine, TEXT("NoTraffic")) ? CarCount : 0,
        static_cast<unsigned>(Seed), FMath::Clamp(SimulationRadiusMetres, 20.f, 500.f),
        FMath::Clamp(StartMinute, 0.f, 1439.f)};
    Simulation = MakeUnique<Strancice::Living::Simulation>(
        Route(MoveTemp(Road)), MoveTemp(Trips), Route(MoveTemp(Parking)), Config, MoveTemp(Extended));
    return true;
}

void AStranciceLivingWorld::BeginPlay()
{
    Super::BeginPlay();
    if (!ReadPilotRoutes())
    {
        UE_LOG(LogTemp, Warning, TEXT("Living World disabled on this map because route validation failed"));
        return;
    }
    for (TActorIterator<AStranciceVehiclePawn> It(GetWorld()); It; ++It)
        PlayerVehicles.Add(*It);
    for (TActorIterator<AStranciceWorldAudio> It(GetWorld()); It; ++It)
    {
        WorldAudio = *It;
        break;
    }

    for (TActorIterator<AStrancicePlayerVisual> It(GetWorld()); It; ++It)
    {
        PrepareResidents(**It);
        if (It->TrafficMeshes.Num() != Styles) continue;
        for (int32 Index = 0; Index < Styles; ++Index)
        {
            if (!It->TrafficMeshes[Index]) continue;
            CarBodies[Index]->SetStaticMesh(It->TrafficMeshes[Index]);
            AuthoredTraffic[Index] = true;
        }
        break;
    }

    bDebug = FParse::Param(FCommandLine::Get(), TEXT("LivingWorldDebug"));
    if (Simulation->People().empty() && Simulation->Cars().empty() && !bDebug)
        return;
    const auto Colour = [](UInstancedStaticMeshComponent& Part, FLinearColor Tint)
    {
        if (auto* Material = Part.CreateDynamicMaterialInstance(0))
            Material->SetVectorParameterValue(TEXT("Color"), Tint);
    };
    for (int32 I = 0; I < Styles; ++I)
    {
        Colour(*PedestrianBodies[I], Colours[I]);
        if (!AuthoredTraffic[I]) Colour(*CarBodies[I], Colours[(I + 2) % Styles]);
    }
    Colour(*Heads, FLinearColor(.51f, .37f, .30f));
    GetWorldTimerManager().SetTimer(SimulationTimer, this, &AStranciceLivingWorld::UpdateSimulation,
                                   Strancice::Living::Simulation::StepSeconds, true);
}

void AStranciceLivingWorld::PrepareResidents(AStrancicePlayerVisual& Art)
{
    const FName Profiles[] = {TEXT("Walker_01"), TEXT("Walker_02"), TEXT("Walker_03"), TEXT("Mother"),
        TEXT("Father"), TEXT("Partner"), TEXT("Teacher"), TEXT("Shopkeeper"), TEXT("Police")};
    if (!Residents.IsEmpty() || !Art.ResidentClips.FindRef(TEXT("Idle")) || !Art.ResidentClips.FindRef(TEXT("Walk")))
        return;
    for (const FName Role : Profiles)
        if (!Art.ResidentMeshes.FindRef(Role)) return;
    ResidentArt = &Art;
    for (const auto& Walker : Simulation->People())
    {
        const int32 Index = (Residents.Num() + Walker.Style) % UE_ARRAY_COUNT(Profiles);
        const FName Role = Profiles[Index];
        auto* Component = NewObject<USkeletalMeshComponent>(this);
        Component->SetupAttachment(GetRootComponent());
        Component->SetSkeletalMeshAsset(Art.ResidentMeshes.FindRef(Role));
        const float* Scale = Art.ResidentScales.Find(Role);
        Component->SetRelativeScale3D(FVector(Scale ? *Scale : 1.f));
        Component->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Component->SetCastShadow(false);
        Component->SetVisibility(false);
        Component->SetCanEverAffectNavigation(false);
        Component->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::OnlyTickPoseWhenRendered;
        Component->bEnableUpdateRateOptimizations = true;
        AddInstanceComponent(Component);
        Component->RegisterComponent();
        Residents.Add(Component);
        ResidentClips.Add(NAME_None);
    }
}

void AStranciceLivingWorld::EndPlay(const EEndPlayReason::Type Reason)
{
    GetWorldTimerManager().ClearTimer(SimulationTimer);
    Super::EndPlay(Reason);
}

void AStranciceLivingWorld::GatherNearbyWitnessLocations(const FVector& AroundCm, float RadiusMetres,
    TArray<FVector>& OutPositionsCm, bool& bOutPedestrianClose) const
{
    OutPositionsCm.Reset();
    bOutPedestrianClose = false;
    if (!Simulation) return;
    const Point Origin = FromUE(AroundCm);
    const double RadiusSq = static_cast<double>(RadiusMetres) * RadiusMetres;
    for (const auto& Walker : Simulation->People())
    {
        if (!Walker.Active) continue;
        const double Dx = Walker.Position.X - Origin.X;
        const double Dy = Walker.Position.Y - Origin.Y;
        const double DistSq = Dx * Dx + Dy * Dy;
        if (DistSq <= 64.0) bOutPedestrianClose = true;
        if (DistSq <= RadiusSq && OutPositionsCm.Num() < 8)
            OutPositionsCm.Add(ToUE(Walker.Position));
    }
}

void AStranciceLivingWorld::UpdateSimulation()
{
    const auto* Controller = GetWorld()->GetFirstPlayerController();
    const auto* Pawn = Controller ? Controller->GetPawn() : nullptr;
    if (!Simulation || !Pawn) return;
    const auto Position = FromUE(Pawn->GetActorLocation());
    std::vector<Obstacle> External{{Position, Pawn->IsA<AStranciceVehiclePawn>() ? 1.65 : .45}};
    for (const auto& Vehicle : PlayerVehicles)
    {
        if (const auto* Car = Vehicle.Get(); Car && Car != Pawn)
            External.push_back({FromUE(Car->GetActorLocation()), 1.65});
    }
    for (TActorIterator<AStranciceTransitPreview> It(GetWorld()); It; ++It)
    {
        FVector Bus;
        if (It->RoadObstacle(Bus)) External.push_back({FromUE(Bus), 3.8});
    }
    if (const auto* LifePlayer = Cast<AStrancicePlayerController>(Controller))
        Simulation->SetWorldMinute(LifePlayer->LifeWorldMinute());
    Simulation->Step(Position, External);
    const double Now = GetWorld()->GetTimeSeconds();
    if (auto* Audio = WorldAudio.Get(); Audio && !Pawn->IsA<AStranciceVehiclePawn>() && Now >= NextPassSound)
    {
        for (const auto& Car : Simulation->Cars())
        {
            if (Car.Active && Car.Speed >= 4. && Distance(Car.Position, Position) < 8.)
            {
                Audio->PlayCue(TEXT("Car_Pass"), ToUE(Car.Position), .22f);
                NextPassSound = Now + 12.;
                break;
            }
        }
    }
    UpdatePresentation();
}

void AStranciceLivingWorld::UpdatePresentation()
{
    TArray<FTransform> People[Styles], Traffic[Styles], Faces;
    int32 ActivePeople = 0, ActiveCars = 0;
    int32 Index = 0;
    const auto* Art = ResidentArt.Get();
    for (const auto& Walker : Simulation->People())
    {
        ActivePeople += Walker.Active ? 1 : 0;
        if (Art && Residents.IsValidIndex(Index))
        {
            auto* Component = Residents[Index].Get();
            if (Component->IsVisible() != Walker.Active) Component->SetVisibility(Walker.Active);
            if (Walker.Active)
            {
                const FTransform Pose = Transform(Walker.Position, Walker.Forward, 0., FVector::OneVector, true);
                Component->SetWorldLocationAndRotation(Pose.GetLocation(), Pose.GetRotation());
                const FName Clip = Walker.Speed > .1 ? TEXT("Walk") : TEXT("Idle");
                if (ResidentClips[Index] != Clip)
                {
                    Component->PlayAnimation(Art->ResidentClips.FindRef(Clip), true);
                    ResidentClips[Index] = Clip;
                }
                if (auto* Animation = Component->GetSingleNodeInstance())
                    Animation->SetPlayRate(Clip == TEXT("Walk") ? FMath::Clamp(Walker.Speed / 1.4, .65, 1.45) : 1.);
            }
            ++Index;
            continue;
        }
        const double Sway = Walker.Speed > 0 ? 2.8 * FMath::Sin(Walker.Along * 9.) : 0.;
        const float Height = .90f + .038f * Walker.Style;
        People[Walker.Style].Add(Transform(Walker.Position, Walker.Forward, 78 * Height + Sway,
                                           FVector(.34, .40, 1.44) * Height, Walker.Active));
        Faces.Add(Transform(Walker.Position, Walker.Forward, 157 * Height + Sway,
                            FVector(.25, .23, .27) * Height, Walker.Active));
    }
    for (const auto& Car : Simulation->Cars())
    {
        const bool bAuthored = AuthoredTraffic[Car.Style];
        Traffic[Car.Style].Add(Transform(Car.Position, Car.Forward, bAuthored ? 0. : 54.,
            bAuthored ? FVector::OneVector : FVector(3.64 + .14 * Car.Style, 1.72, .94), Car.Active));
        ActiveCars += Car.Active ? 1 : 0;
    }
    for (int32 I = 0; I < Styles; ++I)
    {
        Present(*PedestrianBodies[I], People[I]);
        Present(*CarBodies[I], Traffic[I]);
    }
    Present(*Heads, Faces);
    if (!bDebug || ++PresentationTick % 10 != 1) return;
    const auto Draw = [this](const Route& Path, FColor Colour)
    {
        const auto& Points = Path.Points();
        for (std::size_t I = 1; I < Points.size(); ++I)
        {
            const FVector Offset(0, 0, 12);
            DrawDebugLine(GetWorld(), ToUE(Points[I - 1].Position) + Offset, ToUE(Points[I].Position) + Offset,
                          Points[I - 1].Crossing ? FColor::Yellow : Colour, false, 1.1f, 0, 2.f);
        }
    };
    Draw(Simulation->Road(), FColor::Cyan);
    for (const auto& Path : Simulation->Roads()) Draw(Path, FColor::Cyan);
    for (const auto& Trip : Simulation->Trips()) Draw(Trip.Outbound, FColor::Green);
    if (GEngine)
        GEngine->AddOnScreenDebugMessage(43120, 1.2f, FColor::White,
            FString::Printf(TEXT("Živý svět: %d chodců, %d aut"), ActivePeople, ActiveCars));
}
