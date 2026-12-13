#include "StranciceLivingWorld.h"

#include "Animation/AnimSequence.h"
#include "Animation/AnimSingleNodeInstance.h"
#include "Components/SkeletalMeshComponent.h"
#include "StranciceCharacter.h"
#include "StranciceWorkContent.h"
#include "StranciceWorldAudio.h"

#include "Components/InstancedStaticMeshComponent.h"
#include "Components/SceneComponent.h"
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
#include "TimerManager.h"
#include "UObject/ConstructorHelpers.h"

namespace
{
using namespace Strancice::Living;
constexpr int32 Styles = 6;
const FName CarModels[Styles] = {TEXT("Jiskra_City"),TEXT("Morava_Touring"),TEXT("Vela_Executive"),
    TEXT("Boreal_Cross"),TEXT("Atlas_Cargo"),TEXT("Mlyn_Classic")};
const FName ResidentModels[] = {TEXT("Walker_01"),TEXT("Walker_02"),TEXT("Walker_03"),TEXT("Teacher"),
    TEXT("Mother"),TEXT("Father"),TEXT("Shopkeeper"),TEXT("Partner"),TEXT("Police"),
    TEXT("Student_15"),TEXT("Player_30")};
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
        CarBodies.Add(MakePart(*FString::Printf(TEXT("Traffic%d"), I), Cube.Object));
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
    double Schema=0.;
    if (!Root->TryGetNumberField(TEXT("schema"),Schema) || Schema != 1. || !Root->TryGetArrayField(TEXT("lanes"), Lanes)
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
        double Speed=0.;
        const TArray<TSharedPtr<FJsonValue>>* Points=nullptr;
        if (!Lane->TryGetNumberField(TEXT("speed_kmh"),Speed) || !FMath::IsFinite(Speed) || Speed<=0.
            || !Lane->TryGetArrayField(TEXT("points"),Points) || Points->Num()<2)
            return false;
        const double Limit=Speed/3.6;
        for (const auto& Value : *Points)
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
        const TArray<TSharedPtr<FJsonValue>>* Array=nullptr;
        double A=0.,B=0.;
        FString Crossing;
        if (!Value || !Value->TryGetArray(Array) || Array->Num()!=4 || !(*Array)[0]->TryGetNumber(A)
            || !(*Array)[1]->TryGetNumber(B) || !(*Array)[3]->TryGetString(Crossing)
            || !FMath::IsFinite(A) || !FMath::IsFinite(B) || A<0. || B<0. || A>=Nodes.size() || B>=Nodes.size()
            || FMath::FloorToDouble(A)!=A || FMath::FloorToDouble(B)!=B)
            return false;
        Point P;
        const bool bPortal = ReadPoint((*Array)[2], P);
        Edges.push_back({static_cast<std::size_t>(A), static_cast<std::size_t>(B), P, bPortal, !Crossing.IsEmpty()});
    }

    TMap<FString, int32> Stops;
    for (const auto& Value : *Sites)
    {
        const auto Site = Value->AsObject();
        if (!Site) return false;
        FString Id;
        double Node=0.;
        if (!Site->TryGetStringField(TEXT("id"),Id) || Id.IsEmpty() || Stops.Contains(Id)
            || !Site->TryGetNumberField(TEXT("walk_node"),Node) || !FMath::IsFinite(Node)
            || Node<0. || Node>=Nodes.size() || FMath::FloorToDouble(Node)!=Node)
            return false;
        Stops.Add(Id,static_cast<int32>(Node));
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
        double Depart=0.,Return=0.;
        if (!Resident->TryGetNumberField(TEXT("depart"),Depart)
            || !Resident->TryGetNumberField(TEXT("return_at"),Return)
            || !FMath::IsFinite(Depart) || !FMath::IsFinite(Return) || Depart<0. || Return<0.
            || Depart>=1440. || Return>=1440.)
            return false;
        Trips.push_back({MoveTemp(Out), MoveTemp(Back), Depart, Return});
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
    const Configuration Config{
        bEnablePedestrians && !FParse::Param(CommandLine, TEXT("NoPedestrians")) ? PedestrianCount : 0,
        bEnableTraffic && !FParse::Param(CommandLine, TEXT("NoTraffic")) ? CarCount : 0,
        static_cast<unsigned>(Seed), FMath::Clamp(SimulationRadiusMetres, 20.f, 500.f),
        FMath::Clamp(StartMinute, 0.f, 1439.f)};
    Simulation = MakeUnique<Strancice::Living::Simulation>(
        Route(MoveTemp(Road)), MoveTemp(Trips), Route(MoveTemp(Parking)), Config);
    return true;
}

void AStranciceLivingWorld::BeginPlay()
{
    Super::BeginPlay();
    if (FParse::Param(FCommandLine::Get(),TEXT("NoLivingWorld")))
        return;
    if (!ReadPilotRoutes())
    {
        UE_LOG(LogTemp, Warning, TEXT("Living World disabled on this map because route validation failed"));
        return;
    }
    for (TActorIterator<AStranciceVehiclePawn> It(GetWorld()); It; ++It)
        PlayerVehicles.Add(*It);

    bDebug = FParse::Param(FCommandLine::Get(), TEXT("LivingWorldDebug"));
    if (Simulation->People().empty() && Simulation->Cars().empty() && !bDebug)
        return;
    if (GetWorld()->GetMapName().Contains(TEXT("L_Strancice_CompleteWorld")))
        WorkContent = UStranciceWorkContent::Load();
    if (WorkContent)
    {
        for (int32 I=0; I<Styles; ++I)
            if (const auto* Model=WorkContent->Vehicles.Find(CarModels[I]))
                CarBodies[I]->SetStaticMesh(Model->Traffic);
        for (std::size_t I=0; I<Simulation->People().size(); ++I)
        {
            const FName Id=ResidentModels[I % UE_ARRAY_COUNT(ResidentModels)];
            auto* Component=NewObject<USkeletalMeshComponent>(this);
            Component->SetSkeletalMeshAsset(WorkContent->Residents.FindRef(Id));
            Component->SetupAttachment(GetRootComponent());
            Component->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            Component->SetCanEverAffectNavigation(false);
            Component->SetCastShadow(false);
            Component->bEnableUpdateRateOptimizations=true;
            Component->SetVisibility(false);
            Component->RegisterComponent();
            Residents.Add(Component);
            ResidentAnimation.Add(NAME_None);
            ResidentTalkingUntil.Add(0.);
        }
        for (TActorIterator<AStranciceWorldAudio> It(GetWorld()); It; ++It)
        {
            WorkAudio=*It;
            break;
        }
    }

    const auto Colour = [](UInstancedStaticMeshComponent& Part, FLinearColor Tint)
    {
        if (auto* Material = Part.CreateDynamicMaterialInstance(0))
            Material->SetVectorParameterValue(TEXT("Color"), Tint);
    };
    for (int32 I = 0; I < Styles; ++I)
    {
        Colour(*PedestrianBodies[I], Colours[I]);
        if (!WorkContent) Colour(*CarBodies[I], Colours[(I + 2) % Styles]);
    }
    Colour(*Heads, FLinearColor(.51f, .37f, .30f));
    GetWorldTimerManager().SetTimer(SimulationTimer, this, &AStranciceLivingWorld::UpdateSimulation,
                                   Strancice::Living::Simulation::StepSeconds, true);
}

void AStranciceLivingWorld::EndPlay(const EEndPlayReason::Type Reason)
{
    GetWorldTimerManager().ClearTimer(SimulationTimer);
    Super::EndPlay(Reason);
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
    if (const auto* LifePlayer = Cast<AStrancicePlayerController>(Controller))
        Simulation->SetWorldMinute(LifePlayer->LifeWorldMinute());
    Simulation->Step(Position, External);
    UpdatePresentation();
}

void AStranciceLivingWorld::UpdatePresentation()
{
    TArray<FTransform> People[Styles], Traffic[Styles], Faces;
    int32 ActivePeople = 0, ActiveCars = 0;
    const double Now=GetWorld()->GetTimeSeconds();
    int32 Index=0;
    for (const auto& Walker : Simulation->People())
    {
        if (Residents.IsValidIndex(Index))
        {
            auto* Mesh=Residents[Index].Get();
            const FName Id=ResidentModels[Index % UE_ARRAY_COUNT(ResidentModels)];
            Mesh->SetVisibility(Walker.Active);
            Mesh->SetComponentTickEnabled(Walker.Active);
            if (Walker.Active)
            {
                Mesh->SetWorldTransform(Transform(Walker.Position,Walker.Forward,0.,
                    FVector(WorkContent->ResidentScales.FindRef(Id)),true));
                const FName Clip=Now<ResidentTalkingUntil[Index] ? TEXT("Talk") :
                    Walker.Speed>.12 ? TEXT("Walk") : TEXT("Idle");
                if (Clip!=ResidentAnimation[Index])
                {
                    if (auto* Animation=WorkContent->Animation(Clip))
                        Mesh->PlayAnimation(Animation,true);
                    ResidentAnimation[Index]=Clip;
                }
                if (auto* Anim=Mesh->GetSingleNodeInstance())
                    Anim->SetPlayRate(Clip==TEXT("Walk") ? FMath::Clamp(Walker.Speed/1.35,.65,1.45) : 1.);
            }
        }
        else
        {
            const double Sway = Walker.Speed > 0 ? 2.8 * FMath::Sin(Walker.Along * 9.) : 0.;
            const float Height = .90f + .038f * Walker.Style;
            People[Walker.Style].Add(Transform(Walker.Position, Walker.Forward, 78 * Height + Sway,
                                               FVector(.34, .40, 1.44) * Height, Walker.Active));
            Faces.Add(Transform(Walker.Position, Walker.Forward, 157 * Height + Sway,
                                FVector(.25, .23, .27) * Height, Walker.Active));
        }
        ++Index;
        ActivePeople += Walker.Active ? 1 : 0;
    }
    const auto* Player = GetWorld()->GetFirstPlayerController();
    const APawn* Listener = Player ? Player->GetPawn() : nullptr;
    for (const auto& Car : Simulation->Cars())
    {
        const bool bRealMesh = WorkContent && WorkContent->Vehicles.Contains(CarModels[Car.Style]);
        Traffic[Car.Style].Add(Transform(Car.Position, Car.Forward,bRealMesh ? 0. : 54.,
            bRealMesh ? FVector(1.) : FVector(3.64 + .14 * Car.Style, 1.72, .94),Car.Active));
        if (Car.Active && Car.Speed>6.5 && Now>=NextPassSound && Listener && WorkAudio.IsValid()
            && FVector::DistSquared(Listener->GetActorLocation(),ToUE(Car.Position))<FMath::Square(1650.))
        {
            WorkAudio->PlayWorkCue(TEXT("Car_Pass"),ToUE(Car.Position),.28f);
            NextPassSound=Now+8.;
        }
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
    for (const auto& Trip : Simulation->Trips()) Draw(Trip.Outbound, FColor::Green);
    if (GEngine)
        GEngine->AddOnScreenDebugMessage(43120, 1.2f, FColor::White,
            FString::Printf(TEXT("Živý svět: %d chodců, %d aut"), ActivePeople, ActiveCars));
}

bool AStranciceLivingWorld::TalkToResident(AStranciceCharacter& Character)
{
    int32 Best=INDEX_NONE;
    double Distance=FMath::Square(185.);
    for (int32 I=0; I<Residents.Num(); ++I)
    {
        const auto* Resident=Residents[I].Get();
        if (!Resident->IsVisible())
            continue;
        const FVector Target=Resident->GetComponentLocation()+FVector(0,0,85);
        const double Separation=FVector::DistSquared(Character.GetActorLocation(),Target);
        FHitResult Hit;
        const FCollisionQueryParams Query(SCENE_QUERY_STAT(WorkResidentTalk),true,&Character);
        if (Separation<Distance && !GetWorld()->LineTraceSingleByChannel(Hit,Character.GetActorLocation(),
            Target,ECC_Visibility,Query))
        {
            Best=I;
            Distance=Separation;
        }
    }
    if (Best==INDEX_NONE)
        return false;
    const float Duration=Character.PlayWorkAction(TEXT("Talk"));
    if (Duration<=0.f)
        return false;
    ResidentTalkingUntil[Best]=GetWorld()->GetTimeSeconds()+Duration;
    return true;
}
