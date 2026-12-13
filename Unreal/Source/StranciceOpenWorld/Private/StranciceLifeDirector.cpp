#include "StranciceLifeDirector.h"

#include "Camera/CameraComponent.h"
#include "Components/BoxComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SceneComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Life/LifeRules.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonSerializer.h"
#include "StranciceCharacter.h"
#include "StranciceLifeSave.h"
#include "StranciceVehiclePawn.h"
#include "TimerManager.h"

namespace
{
const TCHAR* LifeSlot = TEXT("StranciceLifeV1");
const TCHAR* Weekdays[] = {TEXT("mon"), TEXT("tue"), TEXT("wed"), TEXT("thu"), TEXT("fri"), TEXT("sat"), TEXT("sun")};

TSharedPtr<FJsonObject> LoadLifeFile(const FString& Relative)
{
    FString Text;
    const auto Staged = FPaths::Combine(FPaths::ProjectContentDir(), TEXT("LifeInput"), Relative);
    const auto Source = FPaths::Combine(FPaths::ProjectDir(), TEXT(".."), Relative);
    TSharedPtr<FJsonObject> Result;
    if (FFileHelper::LoadFileToString(Text, *Staged) || FFileHelper::LoadFileToString(Text, *Source))
        FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Result);
    return Result;
}

TSharedPtr<FJsonObject> Child(const TSharedPtr<FJsonObject>& Object, const FString& Key)
{
    const TSharedPtr<FJsonObject>* Result = nullptr;
    return Object && Object->TryGetObjectField(Key, Result) ? *Result : nullptr;
}

FString TextValue(const TSharedPtr<FJsonObject>& Object, const TCHAR* Key)
{
    FString Text;
    if (Object) Object->TryGetStringField(Key, Text);
    return Text;
}

int32 LifeMinute(const FString& Time)
{
    FString Hours, Minutes;
    if (!Time.Split(TEXT(":"), &Hours, &Minutes) || !Hours.IsNumeric() || !Minutes.IsNumeric())
        return -1;
    return FCString::Atoi(*Hours) * 60 + FCString::Atoi(*Minutes);
}

const TCHAR* DayName(int32 Day) { return Weekdays[Day % UE_ARRAY_COUNT(Weekdays)]; }

FVector ReadVector(const TArray<TSharedPtr<FJsonValue>>& Array)
{
    return Array.Num() == 3 ? FVector(Array[0]->AsNumber(), Array[1]->AsNumber(), Array[2]->AsNumber()) : FVector::ZeroVector;
}

FVector RoomUnits(FVector Metres) { return FVector(Metres.X, -Metres.Y, Metres.Z) * 100.; }

bool MoveLifePawn(AStranciceCharacter& Character, FVector Location, float Yaw)
{
    if (!Character.TeleportTo(Location, FRotator(0, Yaw, 0), false, false))
        return false;
    Character.GetCharacterMovement()->StopMovementImmediately();
    if (AController* Controller = Character.GetController())
        Controller->SetControlRotation(FRotator(0, Yaw, 0));
    return true;
}

bool FindOutdoorFoot(AStranciceCharacter& Character, FVector Anchor, float Yaw)
{
    const float Radius = Character.GetCapsuleComponent()->GetScaledCapsuleRadius();
    const float HalfHeight = Character.GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
    FCollisionQueryParams Query(SCENE_QUERY_STAT(StranciceLifeExit), false, &Character);
    const FVector Offset(0, 0, HalfHeight + 4);
    const FVector2D Directions[] = {{0, 0}, {1, 0}, {-1, 0}, {0, 1}, {0, -1}, {1, 1}, {-1, -1}, {-1, 1}, {1, -1}};
    for (double Reach : {90., 175., 260.})
    {
        for (const FVector2D& Direction : Directions)
        {
            const FVector Candidate = Anchor + FVector(Direction.X * Reach, Direction.Y * Reach, 0);
            FHitResult Floor;
            if (Character.GetWorld()->LineTraceSingleByChannel(Floor, Candidate + FVector(0, 0, 160),
                    Candidate - FVector(0, 0, 350), ECC_Visibility, Query)
                && Floor.Normal.Z > .65
                && !Character.GetWorld()->OverlapBlockingTestByChannel(Floor.ImpactPoint + Offset, FQuat::Identity,
                    ECC_Pawn, FCollisionShape::MakeCapsule(Radius, HalfHeight), Query)
                && MoveLifePawn(Character, Floor.ImpactPoint + Offset, Yaw))
                return true;
        }
    }
    return false;
}

FString RoomFile(const FString& Room)
{
    return FString::Printf(TEXT("Assets/StranciceLife/Interiors/%s/%s.json"), *Room, *Room);
}
}

AStranciceLifeDirector::AStranciceLifeDirector()
{
    PrimaryActorTick.bCanEverTick = false;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Root")));
    SetActorEnableCollision(true);
}

bool AStranciceLifeDirector::LoadInput()
{
    if (!Input.IsEmpty()) return true;
    const TCHAR* Files[] = {TEXT("scenarios"), TEXT("households"), TEXT("school_schedule"), TEXT("jobs"),
        TEXT("opening_hours"), TEXT("shopping"), TEXT("economy"), TEXT("family_duties"),
        TEXT("npcs"), TEXT("consequences"), TEXT("relationships"), TEXT("npc_reactions")};
    TMap<FString, TSharedPtr<FJsonObject>> Loaded;
    for (const TCHAR* File : Files)
    {
        auto Object = LoadLifeFile(FString::Printf(TEXT("Data/LifeSim/%s.json"), File));
        if (!Object) return false;
        Loaded.Add(File, Object);
    }
    for (const TCHAR* File : {TEXT("spawns"), TEXT("anchors"), TEXT("locations")})
    {
        auto Object = LoadLifeFile(FString::Printf(TEXT("Geo/RealLocations/%s.json"),
            FCString::Strcmp(File, TEXT("spawns")) == 0 ? TEXT("spawn_points") : File));
        if (!Object) return false;
        Loaded.Add(File, Object);
    }
    for (const TCHAR* Id : {TEXT("student_home"), TEXT("adult_flat"), TEXT("classroom"), TEXT("grocery"),
                              TEXT("waiting_room"), TEXT("workplace"), TEXT("garage")})
    {
        auto Object = LoadLifeFile(RoomFile(Id));
        if (!Object) return false;
        Loaded.Add(Id, Object);
    }
    if (auto Damage = LoadLifeFile(TEXT("Assets/StranciceLife/Damage/damage.json")))
        Loaded.Add(TEXT("damage"), Damage);
    Input = MoveTemp(Loaded);
    return true;
}

TSharedPtr<FJsonObject> AStranciceLifeDirector::Scenario() const
{
    return State ? Child(Child(Input.FindRef(TEXT("scenarios")), TEXT("scenarios")), State->Scenario) : nullptr;
}

FString AStranciceLifeDirector::Home() const
{
    const auto Household = TextValue(Scenario(), TEXT("household"));
    return TextValue(Child(Child(Input.FindRef(TEXT("households")), TEXT("households")), Household), TEXT("interior"));
}

bool AStranciceLifeDirector::HasSave() const
{
    return UGameplayStatics::DoesSaveGameExist(LifeSlot, 0);
}

bool AStranciceLifeDirector::Start(AStranciceCharacter& Character, const FString& Id, bool bContinue, FText& Message)
{
    if (!LoadInput())
    {
        Message = FText::FromString(TEXT("Chybí zdrojová data života."));
        return false;
    }
    auto* NewState = bContinue ? Cast<UStranciceLifeSave>(UGameplayStatics::LoadGameFromSlot(LifeSlot, 0))
        : Cast<UStranciceLifeSave>(UGameplayStatics::CreateSaveGameObject(UStranciceLifeSave::StaticClass()));
    if (!NewState || NewState->Version != 1)
    {
        Message = FText::FromString(TEXT("Uloženou hru nelze načíst."));
        return false;
    }
    if (!bContinue) NewState->Scenario = Id;
    UStranciceLifeSave* OldState = State;
    State = NewState;
    const auto Config = Scenario();
    if (!Config)
    {
        State = OldState;
        Message = FText::FromString(TEXT("Neznámý životní scénář."));
        return false;
    }
    if (!bContinue)
    {
        State->Money = Config->GetIntegerField(TEXT("money_czk"));
        State->Job = TextValue(Config, TEXT("job"));
        const auto NPCs = Child(Input.FindRef(TEXT("npcs")), TEXT("npcs"));
        for (const auto& Pair : NPCs->Values)
            State->Relationships.FindOrAdd(Pair.Key).Trust = Pair.Value->AsObject()->GetNumberField(TEXT("trust"));
    }

    Rooms.Reset();
    for (const auto& Value : Input[TEXT("spawns")]->GetArrayField(TEXT("spawns")))
    {
        const auto Spawn = Value->AsObject();
        const FString ScenarioId = TextValue(Spawn, TEXT("scenario"));
        const FString RoomId = ScenarioId == TEXT("student_15") ? TEXT("student_home")
            : ScenarioId == TEXT("adult_30") ? TEXT("adult_flat") : FString();
        if (!RoomId.IsEmpty())
            Rooms.Add({RoomId, FString(), TextValue(Input.FindRef(RoomId), TEXT("title")),
                       ReadVector(Spawn->GetArrayField(TEXT("ue_cm"))), static_cast<float>(Spawn->GetNumberField(TEXT("yaw_ue_deg")))});
    }
    const auto Job = Child(Child(Input.FindRef(TEXT("jobs")), TEXT("jobs")), State->Job);
    for (const TCHAR* RoomId : {TEXT("classroom"), TEXT("grocery"), TEXT("waiting_room"), TEXT("workplace"), TEXT("garage")})
    {
        const auto Room = Input.FindRef(RoomId);
        const FString Location = FString(RoomId) == TEXT("workplace") ? TextValue(Job, TEXT("location_id"))
                                                                         : TextValue(Room, TEXT("location_id"));
        if (Location.IsEmpty()) continue;
        for (const auto& Value : Input[TEXT("anchors")]->GetArrayField(TEXT("anchors")))
        {
            const auto Anchor = Value->AsObject();
            if (TextValue(Anchor, TEXT("location_id")) == Location && TextValue(Anchor, TEXT("kind")) == TEXT("entrance"))
            {
                Rooms.Add({RoomId, Location, TextValue(Room, TEXT("title")), ReadVector(Anchor->GetArrayField(TEXT("ue_cm"))),
                           static_cast<float>(Anchor->GetNumberField(TEXT("yaw_ue_deg")))});
                break;
            }
        }
    }
    bool bPlaced = false;
    const FString Requested = bContinue ? State->Interior : Home();
    const FRoom* Room = Rooms.FindByPredicate([&](const FRoom& Entry) { return Entry.Id == Requested; });
    if (Room)
    {
        FVector HomeSpawn;
        bool bHaveHomeSpawn = false;
        if (!bContinue && Requested == Home())
        {
            const auto& Spawns = Input[TEXT("spawns")]->GetArrayField(TEXT("spawns"));
            for (const auto& Value : Spawns)
            {
                const auto Spawn = Value->AsObject();
                if (TextValue(Spawn, TEXT("id")) != TextValue(Config, TEXT("spawn"))) continue;
                if (const auto Inside = Child(Spawn, TEXT("interior")))
                {
                    HomeSpawn = RoomUnits(ReadVector(Inside->GetArrayField(TEXT("local_pos_m"))));
                    bHaveHomeSpawn = true;
                }
            }
        }
        if (bContinue || bHaveHomeSpawn)
            bPlaced = Enter(Character, *Room, bHaveHomeSpawn ? &HomeSpawn : nullptr, Message);
        if (bContinue && bPlaced)
            MoveLifePawn(Character, State->FootPosition.GetLocation(), State->FootPosition.Rotator().Yaw);
    }
    else if (Requested.IsEmpty())
    {
        if (bContinue)
            bPlaced = FindOutdoorFoot(Character, State->FootPosition.GetLocation(), State->FootPosition.Rotator().Yaw);
        if (!bPlaced)
        {
            for (const auto& Value : Input[TEXT("spawns")]->GetArrayField(TEXT("spawns")))
            {
                const auto Spawn = Value->AsObject();
                if (TextValue(Spawn, TEXT("id")) != TextValue(Config, TEXT("spawn"))) continue;
                auto Position = ReadVector(Spawn->GetArrayField(TEXT("ue_cm")));
                const float Yaw = Spawn->GetNumberField(TEXT("yaw_ue_deg"));
                bPlaced = FindOutdoorFoot(Character, Position, Yaw);
                // Landscape streaming may finish immediately after the initial teleport.
                if (!bPlaced)
                {
                    Position.Z = Spawn->GetNumberField(TEXT("capsule_center_ue_z_cm"));
                    bPlaced = MoveLifePawn(Character, Position, Yaw);
                }
                break;
            }
        }
    }
    if (!bPlaced)
    {
        State = OldState;
        Message = FText::FromString(TEXT("Startovní místo nebo interiér se nepodařilo načíst."));
        return false;
    }
    for (TActorIterator<AStranciceVehiclePawn> It(GetWorld()); It; ++It)
    {
        PlayerCar = *It;
        break;
    }
    if (PlayerCar.IsValid())
    {
        TMap<FString, int32> Prices;
        if (const auto Parts = Child(Input.FindRef(TEXT("damage")), TEXT("parts")))
            for (const auto& Part : Parts->Values)
                Prices.Add(Part.Key, Part.Value->AsObject()->GetIntegerField(TEXT("repair_full_czk_game")));
        PlayerCar->ConfigureLifeDamage(Prices);
        if (!bContinue) PlayerCar->RepairLifeCondition();
    }
    if (bContinue && State->bVehicleRecorded && PlayerCar.IsValid())
    {
        PlayerCar->SetActorTransform(State->VehiclePosition, false, nullptr, ETeleportType::TeleportPhysics);
        PlayerCar->RestoreLifeCondition(State->VehicleCondition);
    }
    GetWorldTimerManager().SetTimer(TimeTimer, this, &AStranciceLifeDirector::AdvanceClock, 1.f, true);
    Save(&Character);
    Message = FText::FromString(TEXT("Životní scénář připraven."));
    return true;
}

void AStranciceLifeDirector::EndPlay(const EEndPlayReason::Type Reason)
{
    GetWorldTimerManager().ClearTimer(TimeTimer);
    Super::EndPlay(Reason);
}

bool AStranciceLifeDirector::Save(const AStranciceCharacter* Character)
{
    if (!State) return false;
    if (Character) State->FootPosition = Character->GetActorTransform();
    State->Interior = ActiveRoom;
    if (const auto* Vehicle = PlayerCar.Get())
    {
        State->VehiclePosition = Vehicle->GetActorTransform();
        State->VehicleCondition = Vehicle->GetLifeCondition();
        State->bVehicleRecorded = true;
    }
    return UGameplayStatics::SaveGameToSlot(State, LifeSlot, 0);
}

double AStranciceLifeDirector::WorldMinute() const { return State ? State->Minute : -1.; }

void AStranciceLifeDirector::AdvanceClock()
{
    State->Minute += .05; // Three game minutes per real minute.
    const int32 Today = Strancice::Life::Day(static_cast<int32>(State->Minute));
    if (Today <= State->LastSettledDay + 1) return;
    AdvanceTo(static_cast<int32>(State->Minute));
}

void AStranciceLifeDirector::AdvanceTo(int32 Minute)
{
    if (!State) return;
    const int32 Today = Strancice::Life::Day(Minute);
    const auto Config = Scenario();
    for (int32 Day = State->LastSettledDay + 1; Day < Today; ++Day)
    {
        if (!TextValue(Config, TEXT("school")).IsEmpty() && Day % 7 < 5 && State->AttendedDay != Day)
            ApplyEvent(TEXT("skipped_school"));
        if (State->Scenario == TEXT("student_15") && Day % 7 == 6)
            State->Money += Child(Input.FindRef(TEXT("economy")), TEXT("allowance"))->GetIntegerField(TEXT("czk_week"));
        if (!State->Job.IsEmpty() && Day % 7 < 5 && State->PaidWorkDay != Day)
            ApplyEvent(TEXT("missed_work"));
        const auto Dutes = Input.FindRef(TEXT("family_duties"));
        for (const auto& Entry : Dutes->GetArrayField(TEXT("duties")))
        {
            const auto Duty = Entry->AsObject();
            const FString Id = TextValue(Duty, TEXT("id"));
            if (TextValue(Duty, TEXT("scenario")) != State->Scenario
                || (Id != TEXT("duty-homework") && Id != TEXT("duty-shopping")))
                continue;
            const auto& Days = Duty->GetArrayField(TEXT("days"));
            if (!Days.ContainsByPredicate([Day](const auto& V) { return V->AsString() == DayName(Day); })) continue;
            if ((Id == TEXT("duty-homework") ? State->HomeworkDay : State->ShoppingDay) == Day) continue;
            auto& Relation = State->Relationships.FindOrAdd(TextValue(Duty, TEXT("npc")));
            Relation.Trust = FMath::Clamp(Relation.Trust + Duty->GetNumberField(TEXT("penalty_trust")), 0., 100.);
            Relation.Memories.AddUnique(TEXT("missed_") + Id);
        }
        State->LastSettledDay = Day;
    }
    State->Minute = FMath::Max(State->Minute, static_cast<double>(Minute));
}

void AStranciceLifeDirector::ApplyEvent(const FString& Event, float Scale)
{
    const auto Rule = Child(Child(Input.FindRef(TEXT("consequences")), TEXT("events")), Event);
    if (!Rule) return;
    const auto NPCs = Child(Input.FindRef(TEXT("npcs")), TEXT("npcs"));
    const auto Model = Child(Child(Input.FindRef(TEXT("relationships")), TEXT("model")), TEXT("repeat_multiplier"));
    if (const auto Changes = Child(Rule, TEXT("npcs")))
    {
        for (const auto& Pair : Changes->Values)
        {
            const auto& Delta = Pair.Value->AsArray();
            if (Delta.Num() != 2) continue;
            auto& Relation = State->Relationships.FindOrAdd(Pair.Key);
            int32 Repeats = 0;
            for (const FString& Memory : Relation.Memories) Repeats += Memory == Event;
            const double Temper = Delta[0]->AsNumber() < 0 && Child(NPCs, Pair.Key)
                ? Child(NPCs, Pair.Key)->GetNumberField(TEXT("temper")) : 1.;
            const double RepeatScale = Model ? FMath::Min(1. + Repeats * Model->GetNumberField(TEXT("per_recent_memory")),
                Model->GetNumberField(TEXT("max"))) : 1.;
            Relation.Trust = FMath::Clamp(Relation.Trust + Delta[0]->AsNumber() * Scale * Temper * RepeatScale, 0., 100.);
            Relation.Mood = FMath::Clamp(Relation.Mood + Delta[1]->AsNumber() * Scale * Temper * RepeatScale, -100., 100.);
            if (Relation.Memories.Num() == 16) Relation.Memories.RemoveAt(0);
            Relation.Memories.Add(Event);
        }
    }
    const TArray<TSharedPtr<FJsonValue>>* Flags = nullptr;
    if (Rule->TryGetArrayField(TEXT("flags"), Flags))
        for (const auto& Flag : *Flags) State->Flags.AddUnique(Flag->AsString());
    double Fine = 0;
    if (Rule->TryGetNumberField(TEXT("fine_czk_game"), Fine))
        State->Money -= static_cast<int32>(Fine);
}

void AStranciceLifeDirector::RecordDrive(AStranciceVehiclePawn& Vehicle)
{
    if (State)
        PlayerCar = &Vehicle;
}

void AStranciceLifeDirector::ReportObservedUnlicensedDrive(AStranciceVehiclePawn& Vehicle)
{
    if (State && Scenario() && !Scenario()->GetBoolField(TEXT("driving_licence"))
        && PlayerCar.Get() == &Vehicle && !State->Flags.Contains(TEXT("police_stop")))
    {
        ApplyEvent(TEXT("driving_without_licence_detected"));
        Save(nullptr);
    }
}

const AStranciceLifeDirector::FRoom* AStranciceLifeDirector::NearbyRoom(const FVector& Position) const
{
    const FString OwnHome = Home();
    const FRoom* Best = nullptr;
    double Dist = FMath::Square(365.);
    for (const auto& Room : Rooms)
    {
        if (Room.Location.IsEmpty() && Room.Id != OwnHome) continue;
        const double Distance = FVector::DistSquared2D(Room.Anchor, Position);
        if (Distance < Dist && FMath::Abs(Room.Anchor.Z - Position.Z) < 280)
        {
            Dist = Distance;
            Best = &Room;
        }
    }
    return Best;
}

const AStranciceLifeDirector::FPoint* AStranciceLifeDirector::NearbyPoint(const FVector& Position) const
{
    const FPoint* Best = nullptr;
    double Dist = FMath::Square(165.);
    for (const auto& Point : RoomPoints)
    {
        // Restrict the pilot to actions wired to game state.
        if (Point.Action != TEXT("enter_exit") && Point.Action != TEXT("study") && Point.Action != TEXT("customer")
            && Point.Action != TEXT("sleep") && Point.Action != TEXT("work") && Point.Action != TEXT("repair")
            && Point.Action != TEXT("sit") && Point.Action != TEXT("read"))
            continue;
        const double Distance = FVector::DistSquared2D(Point.Location, Position);
        if (Distance < Dist)
        {
            Dist = Distance;
            Best = &Point;
        }
    }
    return Best;
}

void AStranciceLifeDirector::ClearRoom()
{
    for (const auto& Component : RoomComponents)
        if (Component) Component->DestroyComponent();
    RoomComponents.Reset();
    RoomPoints.Reset();
    DoorLeaves.Reset();
    OpenDoors.Reset();
    ActiveRoom.Reset();
}

bool AStranciceLifeDirector::Enter(AStranciceCharacter& Character, const FRoom& Room, const FVector* HomeSpawn, FText& Message)
{
    const auto Definition = Input.FindRef(Room.Id);
    const auto LoadMesh = [&Room](const FString& Suffix)
    {
        const FString Name = Room.Id + TEXT("_") + Suffix;
        const FString Path = FString::Printf(TEXT("/Game/Strancice/Life/Rooms/%s/%s.%s"), *Room.Id, *Name, *Name);
        return Cast<UStaticMesh>(FSoftObjectPath(Path).TryLoad());
    };
    UStaticMesh* Shell = LoadMesh(TEXT("shell"));
    UStaticMesh* Decor = LoadMesh(TEXT("decor"));
    if (!Definition || !Shell || !Decor) return false;

    const auto& Points = Definition->GetArrayField(TEXT("interaction_points"));
    const auto* Entry = Points.FindByPredicate([](const auto& Value) {
        return TextValue(Value->AsObject(), TEXT("action")) == TEXT("enter_exit");
    });
    if (!Entry) return false;
    const auto Gateway = (*Entry)->AsObject();
    FString DoorId = TextValue(Gateway, TEXT("id"));
    FString DoorKind, DoorSide;
    DoorId.Split(TEXT("_"), &DoorKind, &DoorSide);
    if (DoorSide.IsEmpty()) return false;
    const FString Side = DoorSide.Left(1);
    const FVector Inside = Side == TEXT("S") ? FVector(0, 1, 0) : Side == TEXT("N") ? FVector(0, -1, 0)
        : Side == TEXT("W") ? FVector(1, 0, 0) : FVector(-1, 0, 0);
    const FVector EntryLocal = ReadVector(Gateway->GetArrayField(TEXT("pos")));

    ClearRoom();
    RoomOrigin = Room.Anchor - FVector(0, 0, 2650);
    ActiveRoom = Room.Id;
    const auto MeshPart = [this](UStaticMesh* Mesh, FVector Position, bool bBlocking)
    {
        auto* Component = NewObject<UStaticMeshComponent>(this);
        Component->SetupAttachment(GetRootComponent());
        Component->SetMobility(EComponentMobility::Movable);
        Component->SetStaticMesh(Mesh);
        Component->SetWorldLocation(Position);
        Component->SetCollisionProfileName(bBlocking ? TEXT("BlockAll") : TEXT("NoCollision"));
        AddInstanceComponent(Component);
        Component->RegisterComponent();
        RoomComponents.Add(Component);
        return Component;
    };
    MeshPart(Shell, RoomOrigin, true);
    MeshPart(Decor, RoomOrigin, false);
    const auto Collider = [this](FVector Position, FVector Extent)
    {
        auto* Box = NewObject<UBoxComponent>(this);
        Box->SetupAttachment(GetRootComponent());
        Box->SetBoxExtent(Extent);
        Box->SetWorldLocation(Position);
        Box->SetCollisionProfileName(TEXT("BlockAll"));
        AddInstanceComponent(Box);
        Box->RegisterComponent();
        RoomComponents.Add(Box);
    };
    for (const auto& Value : Definition->GetArrayField(TEXT("colliders")))
    {
        const auto Box = Value->AsObject();
        Collider(RoomOrigin + RoomUnits(ReadVector(Box->GetArrayField(TEXT("center")))),
                 ReadVector(Box->GetArrayField(TEXT("size"))) * 50.);
    }

    for (const auto& Value : Points)
    {
        const auto Item = Value->AsObject();
        const FString Id = TextValue(Item, TEXT("id"));
        const FString Action = TextValue(Item, TEXT("action"));
        const FVector Position = ReadVector(Item->GetArrayField(TEXT("pos")));
        RoomPoints.Add({Id, Action, RoomOrigin + RoomUnits(Position)});
        if (Action != TEXT("enter_exit")) continue;
        FString Kind, Axis;
        Id.Split(TEXT("_"), &Kind, &Axis);
        if (Axis.Len() < 2) continue;
        const FString Wall = Axis.Left(1);
        const auto Openings = Child(Definition, TEXT("openings"));
        const auto& Apertures = Openings->GetArrayField(Wall);
        const int32 Index = FCString::Atoi(*Axis.Mid(1));
        if (!Apertures.IsValidIndex(Index)) continue;
        const double Width = Apertures[Index]->AsArray()[1]->AsNumber();
        const bool bAlongX = Wall == TEXT("S") || Wall == TEXT("N");
        const FVector Inward = Wall == TEXT("S") ? FVector(0, 1, 0) : Wall == TEXT("N") ? FVector(0, -1, 0)
            : Wall == TEXT("W") ? FVector(1, 0, 0) : FVector(-1, 0, 0);
        // Keep the doorway usable while the room's exterior lives at a separate elevation.
        const FVector BarrierExtent = bAlongX ? FVector(Width * 50, 8, 118) : FVector(8, Width * 50, 118);
        Collider(RoomOrigin + RoomUnits(Position - Inward * .42) + FVector(0, 0, 118), BarrierExtent);
        if (Kind != TEXT("door")) continue;
        if (auto* Leaf = LoadMesh(Id + TEXT("_leaf")))
        {
            const FVector Along = bAlongX ? FVector(1, 0, 0) : FVector(0, 1, 0);
            const FVector Hinge = Position - Along * ((Width - .08) * .5);
            DoorLeaves.Add(Id, MeshPart(Leaf, RoomOrigin + RoomUnits(Hinge), true));
        }
    }
    for (const auto& Value : Definition->GetArrayField(TEXT("lights")))
    {
        const auto Data = Value->AsObject();
        auto* Light = NewObject<UPointLightComponent>(this);
        Light->SetupAttachment(GetRootComponent());
        Light->SetMobility(EComponentMobility::Movable);
        Light->SetWorldLocation(RoomOrigin + RoomUnits(ReadVector(Data->GetArrayField(TEXT("pos")))) - FVector(0, 0, 20));
        Light->SetIntensity(Data->GetNumberField(TEXT("suggested_lumen")) * .20);
        Light->SetLightColor(FLinearColor(1.f, .84f, .67f));
        Light->SetAttenuationRadius(410);
        Light->SetCastShadows(false);
        AddInstanceComponent(Light);
        Light->RegisterComponent();
        RoomComponents.Add(Light);
    }
    OpenDoor(DoorId);
    const FVector Feet = HomeSpawn ? *HomeSpawn : RoomUnits(EntryLocal + Inside * 1.15);
    const FVector Target = RoomOrigin + Feet + FVector(0, 0, Character.GetCapsuleComponent()->GetScaledCapsuleHalfHeight() + 4);
    const FVector Heading = RoomUnits(Inside).GetSafeNormal();
    const float Yaw = FMath::RadiansToDegrees(FMath::Atan2(Heading.Y, Heading.X));
    const FTransform LastPosition = Character.GetActorTransform();
    if (!MoveLifePawn(Character, Target, Yaw))
    {
        ClearRoom();
        return false;
    }
    State->Outside = FTransform(FRotator(0, Room.Yaw, 0), Room.Anchor);
    if (FVector::DistSquared2D(LastPosition.GetLocation(), Room.Anchor) < FMath::Square(500.))
        State->Outside = LastPosition;
    if (Room.Id == Home() && State->AwaySince >= 0)
    {
        const int32 Now = static_cast<int32>(State->Minute);
        const int32 Curfew = LifeMinute(TextValue(Scenario(), TEXT("curfew")));
        if (Curfew >= 0)
        {
            const int32 Late = Strancice::Life::LateReturn(State->AwaySince, Now, Curfew);
            if (Late > 0)
            {
                const auto Rule = Child(Child(Input.FindRef(TEXT("consequences")), TEXT("events")), TEXT("came_home_late"));
                ApplyEvent(TEXT("came_home_late"), FMath::Min(FMath::CeilToInt(Late / 30.), Rule->GetIntegerField(TEXT("max_scale"))));
                Message = FText::FromString(TEXT("Dorazil/a jsi po večerce. Rodiče si to zapamatovali."));
            }
            else ApplyEvent(TEXT("kept_curfew"));
        }
        State->ReturnedDay = Strancice::Life::Day(Now);
        State->AwaySince = -1;
    }
    if (Message.IsEmpty()) Message = FText::FromString(Room.Title);
    return true;
}

void AStranciceLifeDirector::OpenDoor(const FString& Id)
{
    if (auto* Component = DoorLeaves.Find(Id))
    {
        const bool bClockwise = Id.StartsWith(TEXT("door_W")) || Id.StartsWith(TEXT("door_N"));
        (*Component)->SetWorldRotation(FRotator(0, bClockwise ? 86.f : -86.f, 0));
        (*Component)->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        OpenDoors.Add(Id);
    }
}

bool AStranciceLifeDirector::Leave(AStranciceCharacter& Character, FText& Message)
{
    if (!FindOutdoorFoot(Character, State->Outside.GetLocation(), State->Outside.Rotator().Yaw))
    {
        Message = FText::FromString(TEXT("U vstupu se zatím nenašel volný povrch. Zkus to znovu."));
        return true;
    }
    if (ActiveRoom == Home() && State->AwaySince < 0)
        State->AwaySince = static_cast<int32>(State->Minute);
    ClearRoom();
    Message = FText::FromString(TEXT("Jsi venku."));
    return true;
}

FText AStranciceLifeDirector::Interaction(const AStranciceCharacter& Character) const
{
    if (!State) return FText::GetEmpty();
    const auto Position = Character.GetActorLocation();
    if (const auto* Point = NearbyPoint(Position); !ActiveRoom.IsEmpty() && Point)
    {
        if (Point->Action == TEXT("enter_exit")) return FText::FromString(TEXT("Dveře / vyjít"));
        if (Point->Action == TEXT("study")) return FText::FromString(TEXT("Zúčastnit se hodiny"));
        if (Point->Action == TEXT("customer")) return FText::FromString(TEXT("Koupit rohlík"));
        if (Point->Action == TEXT("sleep")) return FText::FromString(TEXT("Spát do rána"));
        if (Point->Action == TEXT("repair")) return FText::FromString(TEXT("Opravit auto"));
        if (Point->Action == TEXT("work")) return FText::FromString(TEXT("Pracovat u stolu"));
        return FText::FromString(TEXT("Použít místo"));
    }
    if (ActiveRoom.IsEmpty())
        if (const auto* Room = NearbyRoom(Position)) return FText::FromString(TEXT("Vstoupit · ") + Room->Title);
    return FText::GetEmpty();
}

bool AStranciceLifeDirector::Interact(AStranciceCharacter& Character, FText& Message)
{
    if (!State) return false;
    const auto Position = Character.GetActorLocation();
    if (!ActiveRoom.IsEmpty())
    {
        const auto* Point = NearbyPoint(Position);
        if (!Point) return false;
        if (Point->Action == TEXT("enter_exit"))
        {
            if (DoorLeaves.Contains(Point->Id) && !OpenDoors.Contains(Point->Id))
            {
                OpenDoor(Point->Id);
                Message = FText::FromString(TEXT("Dveře jsou otevřené. Stiskni znovu pro odchod."));
                return true;
            }
            if (Leave(Character, Message)) Save(&Character);
            return true;
        }
        if (DoAction(*Point, Message)) Save(&Character);
        return true;
    }
    if (const auto* Room = NearbyRoom(Position))
    {
        if (Enter(Character, *Room, nullptr, Message)) Save(&Character);
        if (Message.IsEmpty()) Message = FText::FromString(TEXT("Interiér není připravený. Vytvoř plný balík V0.6."));
        return true;
    }

    const TSharedPtr<FJsonObject> Locations = Input.FindRef(TEXT("locations"));
    for (const auto& Value : Input[TEXT("anchors")]->GetArrayField(TEXT("anchors")))
    {
        const auto Anchor = Value->AsObject();
        if (FVector::DistSquared(Position, ReadVector(Anchor->GetArrayField(TEXT("ue_cm")))) > FMath::Square(200.))
            continue;
        const FString Id = TextValue(Anchor, TEXT("location_id"));
        for (const auto& Item : Locations->GetArrayField(TEXT("locations")))
        {
            const auto Place = Item->AsObject();
            if (TextValue(Place, TEXT("id")) != Id) continue;
            Message = FText::FromString(TextValue(Place, TEXT("name")) + TEXT(" · navržený interakční bod"));
            return true;
        }
    }
    return false;
}

bool AStranciceLifeDirector::DoAction(const FPoint& Point, FText& Message)
{
    using namespace Strancice::Life;
    const int32 Absolute = static_cast<int32>(State->Minute);
    const int32 Today = Day(Absolute);
    const int32 Now = MinuteOfDay(Absolute);
    const auto Config = Scenario();
    if (Point.Action == TEXT("sleep") && ActiveRoom == Home())
    {
        AdvanceTo((Today + 1) * MinutesPerDay + 7 * 60);
        Message = FText::FromString(TEXT("Odpočinek do 07:00 následujícího dne."));
        return true;
    }
    if (Point.Action == TEXT("study") && ActiveRoom == TEXT("classroom") && !TextValue(Config, TEXT("school")).IsEmpty())
    {
        const auto School = Child(Child(Input.FindRef(TEXT("school_schedule")), TEXT("schools")), TextValue(Config, TEXT("school")));
        const auto Lessons = Child(School, TEXT("lessons"));
        const TArray<TSharedPtr<FJsonValue>>* TodayLessons = nullptr;
        if (Lessons && Lessons->TryGetArrayField(DayName(Today), TodayLessons))
        {
            for (const auto& Value : *TodayLessons)
            {
                const auto Lesson = Value->AsObject();
                const int32 Start = LifeMinute(TextValue(Lesson, TEXT("start")));
                const int32 End = LifeMinute(TextValue(Lesson, TEXT("end")));
                if (Start < 0 || End <= Now) continue;
                State->AttendedDay = Today;
                AdvanceTo(Today * MinutesPerDay + End);
                Message = FText::FromString(TEXT("Absolvováno · ") + TextValue(Lesson, TEXT("subject")));
                return true;
            }
        }
        Message = FText::FromString(TEXT("Dnes už není žádná hodina."));
        return false;
    }
    if (Point.Action == TEXT("customer") && ActiveRoom == TEXT("grocery"))
    {
        const auto Room = Rooms.FindByPredicate([this](const FRoom& R) { return R.Id == ActiveRoom; });
        const auto Hours = Child(Child(Child(Input.FindRef(TEXT("opening_hours")), TEXT("places")),
            Room->Location), TEXT("weekly"));
        const auto* Windows = Hours ? &Hours->GetArrayField(DayName(Today)) : nullptr;
        if (!Windows || !Windows->ContainsByPredicate([Now](const auto& Window) {
            const auto& Range = Window->AsArray();
            return Range.Num() == 2 && WithinOpeningHours(Now, LifeMinute(Range[0]->AsString()), LifeMinute(Range[1]->AsString()));
        }))
        {
            Message = FText::FromString(TEXT("Pokladna je podle herní otevírací doby zavřená."));
            return false;
        }
        const auto Shopping = Input.FindRef(TEXT("shopping"));
        const auto Shop = Child(Child(Shopping, TEXT("shops")), Room->Location);
        const FString Product = TEXT("rohlík");
        const auto Item = Child(Child(Shopping, TEXT("items")), Product);
        if (!Shop || !Item || !Shop->GetArrayField(TEXT("sells")).ContainsByPredicate([&](const auto& V) {
            return V->AsString() == Product;
        })) return false;
        const int32 Price = Item->GetIntegerField(TEXT("price_czk"));
        if (Price < 0 || State->Money < Price || Config->GetIntegerField(TEXT("age")) < Item->GetIntegerField(TEXT("min_age")))
        {
            Message = FText::FromString(TEXT("Nákup nelze dokončit."));
            return false;
        }
        State->Money -= Price;
        State->Inventory.FindOrAdd(Product)++;
        State->ShoppingDay = Today;
        ApplyEvent(TEXT("bought_goods"));
        Message = FText::FromString(FString::Printf(TEXT("Koupen rohlík za %d Kč."), Price));
        return true;
    }
    if (Point.Action == TEXT("work") && ActiveRoom == TEXT("student_home"))
    {
        State->HomeworkDay = Today;
        Message = FText::FromString(TEXT("Domácí úkol hotový."));
        return true;
    }
    if (Point.Action == TEXT("work") && ActiveRoom == TEXT("workplace"))
    {
        const auto Jobs = Input.FindRef(TEXT("jobs"));
        const auto Job = Child(Child(Jobs, TEXT("jobs")), State->Job);
        const auto Shift = Child(Job, TEXT("shift"));
        if (!Shift || State->PaidWorkDay == Today) return false;
        const int32 Start = LifeMinute(TextValue(Shift, TEXT("start")));
        const int32 End = LifeMinute(TextValue(Shift, TEXT("end")));
        if (End <= Now || !Shift->GetArrayField(TEXT("days")).ContainsByPredicate([Today](const auto& V) {
            return V->AsString() == DayName(Today);
        }))
        {
            Message = FText::FromString(TEXT("Dnes už nemáš pracovní směnu."));
            return false;
        }
        const int32 Minutes = FMath::Max(0, End - FMath::Max(Now, Start) - Shift->GetIntegerField(TEXT("unpaid_break_min")));
        const int32 Earnings = FMath::RoundToInt(Minutes / 60. * Job->GetNumberField(TEXT("wage_czk_hour"))
                                                * Jobs->GetNumberField(TEXT("net_pay_factor")));
        State->Money += Earnings;
        State->PaidWorkDay = Today;
        AdvanceTo(Today * MinutesPerDay + End);
        Message = FText::FromString(FString::Printf(TEXT("Směna hotová. Příjem %d Kč."), Earnings));
        return true;
    }
    if (Point.Action == TEXT("repair") && ActiveRoom == TEXT("garage") && PlayerCar.IsValid())
    {
        const auto Garage = Rooms.FindByPredicate([](const FRoom& R) { return R.Id == TEXT("garage"); });
        if (!Garage || FVector::Dist2D(PlayerCar->GetActorLocation(), Garage->Anchor) > 2500)
        {
            Message = FText::FromString(TEXT("Nejdřív zaparkuj auto u autoservisu."));
            return false;
        }
        const int32 Cost = PlayerCar->GetLifeRepairCost();
        if (!Cost || State->Money < Cost)
        {
            Message = FText::FromString(Cost ? TEXT("Na opravu nemáš dost peněz.") : TEXT("Auto opravu nepotřebuje."));
            return false;
        }
        State->Money -= Cost;
        PlayerCar->RepairLifeCondition();
        Message = FText::FromString(FString::Printf(TEXT("Auto opraveno za %d Kč."), Cost));
        return true;
    }
    Message = FText::FromString(TEXT("Místo je dostupné. Tato činnost zatím nemění stav hry."));
    return false;
}

FText AStranciceLifeDirector::Status() const
{
    if (!State) return FText::GetEmpty();
    const int32 Absolute = static_cast<int32>(State->Minute);
    const int32 Today = Strancice::Life::Day(Absolute);
    const int32 Now = Strancice::Life::MinuteOfDay(Absolute);
    FString Goal;
    if (State->Scenario == TEXT("student_15"))
    {
        if (Today % 7 < 5 && State->AttendedDay != Today) Goal = TEXT("classroom");
        else if (State->ShoppingDay != Today) Goal = TEXT("grocery");
        else if (State->ReturnedDay != Today) Goal = Home();
    }
    else if (!State->Job.IsEmpty() && State->PaidWorkDay != Today) Goal = TEXT("workplace");

    FString Destination;
    if (const auto* Room = Rooms.FindByPredicate([&Goal](const FRoom& R) { return R.Id == Goal; }))
    {
        const APawn* Pawn = GetWorld()->GetFirstPlayerController() ? GetWorld()->GetFirstPlayerController()->GetPawn() : nullptr;
        const FVector Delta = Pawn ? Room->Anchor - Pawn->GetActorLocation() : FVector::ZeroVector;
        const TCHAR* Direction = FMath::Abs(Delta.X) > FMath::Abs(Delta.Y)
            ? (Delta.X >= 0 ? TEXT("východ") : TEXT("západ")) : (Delta.Y >= 0 ? TEXT("jih") : TEXT("sever"));
        Destination = FString::Printf(TEXT(" · Cíl: %s (%d m, %s)"), *Room->Title,
                                      FMath::RoundToInt(Delta.Size2D() / 100), Direction);
    }
    return FText::FromString(FString::Printf(TEXT("Den %d · %02d:%02d · %d Kč%s"), Today + 1, Now / 60, Now % 60,
                                            State->Money, *Destination));
}
