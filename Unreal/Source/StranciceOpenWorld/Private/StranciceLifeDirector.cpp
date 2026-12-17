#include "StranciceLifeDirector.h"

#include "Camera/CameraComponent.h"
#include "Components/BoxComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SceneComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/StaticMesh.h"
#include "Engine/AssetManager.h"
#include "Engine/DirectionalLight.h"
#include "Engine/Engine.h"
#include "Engine/ExponentialHeightFog.h"
#include "Engine/PointLight.h"
#include "Engine/StreamableManager.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/GameUserSettings.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Life/LifeRules.h"
#include "Life/PoliceSystem.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "Serialization/JsonSerializer.h"
#include "StranciceCharacter.h"
#include "StranciceLifeSave.h"
#include "StranciceInformationPoint.h"
#include "StranciceLivingWorld.h"
#include "StrancicePlayerController.h"
#include "StranciceVehiclePawn.h"
#include "StranciceWorldAudio.h"
#include "StranciceTransitPreview.h"
#include "TimerManager.h"

namespace
{
const TCHAR* LifeSlot = TEXT("StranciceLifeV1");
const TCHAR* Weekdays[] = {TEXT("mon"), TEXT("tue"), TEXT("wed"), TEXT("thu"), TEXT("fri"), TEXT("sat"), TEXT("sun")};

Strancice::Life::WeatherState LifeWeather(double Minute)
{
    const TCHAR* CommandLine = FCommandLine::Get();
    if (FParse::Param(CommandLine, TEXT("WorkStorm"))) return Strancice::Life::LocalWeather(1440.);
    if (FParse::Param(CommandLine, TEXT("WorkRain"))) return Strancice::Life::LocalWeather(1080.);
    return Strancice::Life::LocalWeather(Minute);
}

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
    const auto Digit = [&Time](int32 Index) { return Time[Index] >= '0' && Time[Index] <= '9'; };
    if (Time.Len() != 5 || Time[2] != ':' || !Digit(0) || !Digit(1) || !Digit(3) || !Digit(4))
        return -1;
    const int32 Hour = (Time[0] - '0') * 10 + Time[1] - '0';
    const int32 Minute = (Time[3] - '0') * 10 + Time[4] - '0';
    return (Hour < 24 && Minute < 60) || (Hour == 24 && Minute == 0) ? Hour * 60 + Minute : -1;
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

FSoftObjectPath RoomAsset(const FString& Room, const FString& Suffix)
{
    const FString Name = Room + TEXT("_") + Suffix;
    return FSoftObjectPath(FString::Printf(TEXT("/Game/Strancice/Life/Rooms/%s/%s.%s"), *Room, *Name, *Name));
}

double LocalSpeedLimitKmh(const FVector& LocationCm)
{
    // Centre around Náměstí Emila Kolbena & ZŠ Emila Kolbena has a 30 km/h calm zone.
    const FVector2D CentreCm(90500.0, 94500.0);
    return FVector2D::DistSquared(FVector2D(LocationCm.X, LocationCm.Y), CentreCm) <= FMath::Square(12500.0)
        ? 30.0 : 50.0;
}
}

AStranciceLifeDirector::AStranciceLifeDirector()
{
    PrimaryActorTick.bCanEverTick = false;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Root")));
    SetActorEnableCollision(true);
}

AStranciceLifeDirector::~AStranciceLifeDirector() = default;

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

TSharedPtr<FJsonObject> AStranciceLifeDirector::FindSpawn(const FString& Id) const
{
    for (const auto& Value : Input.FindRef(TEXT("spawns"))->GetArrayField(TEXT("spawns")))
    {
        const auto Spawn = Value->AsObject();
        if (TextValue(Spawn, TEXT("id")) == Id)
            return Spawn;
    }
    return nullptr;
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
    if (!NewState || NewState->Version != 1 || !Strancice::Life::IsCalendarMinute(NewState->Minute)
        || (bContinue && (NewState->FootPosition.ContainsNaN() || NewState->Outside.ContainsNaN()
            || (NewState->bVehicleRecorded && NewState->VehiclePosition.ContainsNaN()))))
    {
        Message = FText::FromString(TEXT("Uloženou hru nelze načíst."));
        return false;
    }
    const bool bStationArrival = Id == TEXT("free_life_station");
    if (!bContinue) NewState->Scenario = bStationArrival ? TEXT("free_life") : Id;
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
        if (TextValue(Spawn, TEXT("kind")) != TEXT("character")) continue;
        const FString ScenarioId = TextValue(Spawn, TEXT("scenario"));
        const FString RoomId = ScenarioId == TEXT("student_15") ? TEXT("student_home")
            : ScenarioId == TEXT("adult_30") ? TEXT("adult_flat") : FString();
        if (!RoomId.IsEmpty())
        {
            const auto Place = RoomId == TEXT("adult_flat") && State->bMovedOut
                ? FindSpawn(TEXT("spawn-free-life")) : Spawn;
            Rooms.Add({RoomId, FString(), TextValue(Input.FindRef(RoomId), TEXT("title")),
                       ReadVector(Place->GetArrayField(TEXT("ue_cm"))), static_cast<float>(Place->GetNumberField(TEXT("yaw_ue_deg")))});
        }
    }
    for (const TCHAR* RoomId : {TEXT("classroom"), TEXT("grocery"), TEXT("waiting_room"), TEXT("garage")})
    {
        const auto Room = Input.FindRef(RoomId);
        const FString Location = TextValue(Room, TEXT("location_id"));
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
    SetWorkplace(State->Job);
    bool bPlaced = false;
    const FString Requested = bContinue ? State->Interior : Home();
    const FRoom* Room = Rooms.FindByPredicate([&](const FRoom& Entry) { return Entry.Id == Requested; });
    if (Room)
    {
        FVector HomeSpawn;
        bool bHaveHomeSpawn = false;
        if (!bContinue && Requested == Home())
        {
            if (const auto Spawn = FindSpawn(TextValue(Config, TEXT("spawn"))))
            {
                if (const auto Inside = Child(Spawn, TEXT("interior")))
                {
                    HomeSpawn = RoomUnits(ReadVector(Inside->GetArrayField(TEXT("local_pos_m"))));
                    bHaveHomeSpawn = true;
                }
            }
        }
        const FTransform SavedOutside = State->Outside;
        if (bContinue || bHaveHomeSpawn)
            bPlaced = Enter(Character, *Room, bHaveHomeSpawn ? &HomeSpawn : nullptr, Message);
        if (bContinue && bPlaced)
        {
            State->Outside = SavedOutside;
            MoveLifePawn(Character, State->FootPosition.GetLocation(), State->FootPosition.Rotator().Yaw);
        }
    }
    else if (Requested.IsEmpty())
    {
        if (bContinue)
        {
            const FVector Position = State->FootPosition.GetLocation();
            const float Yaw = State->FootPosition.Rotator().Yaw;
            bPlaced = FindOutdoorFoot(Character, Position, Yaw);
            // Moving the player to the stored position also moves the World Partition streaming source.
            // A remote cell can still be unloaded while the save menu is open.
            if (!bPlaced)
                bPlaced = MoveLifePawn(Character, Position, Yaw);
        }
        if (!bPlaced)
        {
            const FString SpawnId = bStationArrival ? TEXT("spawn-station-arrival") : TextValue(Config, TEXT("spawn"));
            if (const auto Spawn = FindSpawn(SpawnId))
            {
                auto Position = ReadVector(Spawn->GetArrayField(TEXT("ue_cm")));
                const float Yaw = Spawn->GetNumberField(TEXT("yaw_ue_deg"));
                bPlaced = FindOutdoorFoot(Character, Position, Yaw);
                // Landscape streaming may finish immediately after the initial teleport.
                if (!bPlaced)
                {
                    Position.Z = Spawn->GetNumberField(TEXT("capsule_center_ue_z_cm"));
                    bPlaced = MoveLifePawn(Character, Position, Yaw);
                }
            }
        }
    }
    if (!bPlaced)
    {
        State = OldState;
        Message = FText::FromString(TEXT("Startovní místo nebo interiér se nepodařilo načíst."));
        return false;
    }
    Character.SetResidentProfile(State->Scenario == TEXT("student_15") ? TEXT("Student_15") : TEXT("Player_30"));
    for (TActorIterator<AStranciceVehiclePawn> It(GetWorld()); It; ++It)
    {
        PlayerCar = *It;
        break;
    }
    if (PlayerCar.IsValid())
    {
        TMap<FString, int32> Prices;
        if (const auto Parts = Child(Input.FindRef(TEXT("damage")), TEXT("parts")))
        {
            for (const auto& Part : Parts->Values)
            {
                double Price = 0;
                if (Part.Value->AsObject()->TryGetNumberField(TEXT("repair_full_czk_game"), Price))
                    Prices.Add(Part.Key, FMath::Max(0, FMath::RoundToInt(Price)));
            }
        }
        PlayerCar->ConfigureLifeDamage(Prices);
        if (!bContinue)
        {
            FString Preset;
            if (!FParse::Value(FCommandLine::Get(), TEXT("WorkCar="), Preset)
                || !PlayerCar->SelectFleetModel(FName(*Preset)))
                PlayerCar->SelectFleetModel(TEXT("Lipa_16"));
            PlayerCar->RepairLifeCondition();
        }
    }
    if (bContinue && State->bVehicleRecorded && PlayerCar.IsValid())
    {
        PlayerCar->SelectFleetModel(State->VehicleModel);
        PlayerCar->SetActorTransform(State->VehiclePosition, false, nullptr, ETeleportType::TeleportPhysics);
        const FName Model = PlayerCar->GetFleetModel();
        if (const auto* Saved = State->FleetConditions.Find(Model))
            PlayerCar->RestoreLifeCondition(Saved->Parts);
        else if (Model == State->VehicleModel)
            PlayerCar->RestoreLifeCondition(State->VehicleCondition);
    }
    GetWorldTimerManager().SetTimer(TimeTimer, this, &AStranciceLifeDirector::AdvanceClock, 1.f, true);
    float TimeRate = 1.f;
    if (FParse::Value(FCommandLine::Get(), TEXT("LifeMinuteRate="), TimeRate) && FMath::IsFinite(TimeRate))
        WorldMinutesPerSecond = FMath::Clamp(TimeRate, .05f, 20.f);
    GetWorldTimerManager().ClearTimer(AdultCarTimer);
    if (!bContinue && State->Scenario == TEXT("adult_30"))
    {
        GetWorldTimerManager().SetTimer(AdultCarTimer, this, &AStranciceLifeDirector::PlaceAdultCar, 2.f, false);
    }
    for (TActorIterator<ADirectionalLight> It(GetWorld()); It; ++It)
    {
        Sun = *It;
        break;
    }
    for (TActorIterator<AStranciceWorldAudio> It(GetWorld()); It; ++It)
    {
        WorldAudio = *It;
        break;
    }
    for (TActorIterator<AExponentialHeightFog> It(GetWorld()); It; ++It)
    {
        Fog = *It;
        break;
    }
    if (!Fog.IsValid())
        Fog = GetWorld()->SpawnActor<AExponentialHeightFog>();
    StreetLights.Reset();
    for (TActorIterator<APointLight> It(GetWorld()); It; ++It)
        if (It->ActorHasTag(TEXT("LifeStreetLight")))
            StreetLights.Add(*It);
    WitnessSeconds = 0;
    LoadPoliceFromSave();
    UpdateDaylight();
    Save(&Character);
    Message = FText::FromString(TEXT("Životní scénář připraven."));
    return true;
}

void AStranciceLifeDirector::EndPlay(const EEndPlayReason::Type Reason)
{
    GetWorldTimerManager().ClearTimer(TimeTimer);
    GetWorldTimerManager().ClearTimer(AdultCarTimer);
    if (RoomStream) RoomStream->CancelHandle();
    Super::EndPlay(Reason);
}

bool AStranciceLifeDirector::Save(const AStranciceCharacter* Character)
{
    if (!State) return false;
    SyncPoliceToSave();
    if (Character) State->FootPosition = Character->GetLifeSaveTransform();
    State->Interior = ActiveRoom;
    if (const auto* Vehicle = PlayerCar.Get())
    {
        State->VehiclePosition = Vehicle->GetActorTransform();
        State->VehicleCondition = Vehicle->GetLifeCondition();
        State->VehicleModel = Vehicle->GetFleetModel();
        State->FleetConditions.FindOrAdd(State->VehicleModel).Parts = State->VehicleCondition;
        State->bVehicleRecorded = true;
    }
    return UGameplayStatics::SaveGameToSlot(State, LifeSlot, 0);
}

double AStranciceLifeDirector::WorldMinute() const { return State ? State->Minute : -1.; }

void AStranciceLifeDirector::AdvanceClock()
{
    AdvanceTo(State->Minute + WorldMinutesPerSecond);
    AssessDriver();
    UpdateDaylight();
}

void AStranciceLifeDirector::AdvanceTo(double Minute)
{
    if (!State || Minute <= State->Minute || !Strancice::Life::IsCalendarMinute(Minute)) return;
    const double Elapsed = Minute - State->Minute;
    State->Satiety = FMath::Max(0.f, State->Satiety - static_cast<float>(Elapsed * .07));
    State->Energy = FMath::Max(0.f, State->Energy - static_cast<float>(Elapsed * .065));
    State->Minute = Minute;
    const int32 Today = Strancice::Life::Day(static_cast<int32>(Minute));
    if (Today <= State->LastSettledDay + 1) return;
    const auto Config = Scenario();
    const auto Jobs = Input.FindRef(TEXT("jobs"));
    const int32 Payday = Jobs->GetIntegerField(TEXT("payday_day_of_month"));
    for (int32 Day = State->LastSettledDay + 1; Day < Today; ++Day)
    {
        if (!TextValue(Config, TEXT("school")).IsEmpty() && Day % 7 < 5 && State->AttendedDay != Day)
            ApplyEvent(TEXT("skipped_school"));
        if (State->Scenario == TEXT("student_15") && Day % 7 == 6)
            State->Money += Child(Input.FindRef(TEXT("economy")), TEXT("allowance"))->GetIntegerField(TEXT("czk_week"));
        const auto Job = Child(Child(Jobs, TEXT("jobs")), State->Job);
        const auto Shift = Child(Job, TEXT("shift"));
        if (Shift && State->PaidWorkDay != Day && Shift->GetArrayField(TEXT("days")).ContainsByPredicate(
            [Day](const auto& Value) { return Value->AsString() == DayName(Day); }))
            ApplyEvent(TEXT("missed_work"));
        if ((Day + 1) % 30 + 1 == Payday && State->UnpaidWages > 0)
        {
            State->Money += State->UnpaidWages;
            State->UnpaidWages = 0;
        }
        if ((Day + 1) % 30 == 0)
        {
            const auto Household = Child(Child(Input.FindRef(TEXT("households")), TEXT("households")),
                TextValue(Config, TEXT("household")));
            if (Household)
            {
                double Rent = 0, Utilities = 0;
                Household->TryGetNumberField(TEXT("rent_czk_month"), Rent);
                Household->TryGetNumberField(TEXT("utilities_czk_month"), Utilities);
                State->Money -= FMath::RoundToInt(Rent + Utilities);
            }
        }
        const auto Duties = Input.FindRef(TEXT("family_duties"));
        for (const auto& Entry : Duties->GetArrayField(TEXT("duties")))
        {
            const auto Duty = Entry->AsObject();
            const FString Id = TextValue(Duty, TEXT("id"));
            if (TextValue(Duty, TEXT("scenario")) != State->Scenario) continue;
            const auto& Days = Duty->GetArrayField(TEXT("days"));
            if (!Days.ContainsByPredicate([Day](const auto& V) { return V->AsString() == DayName(Day); })) continue;
            const int32 Completed = Id == TEXT("duty-homework") ? State->HomeworkDay
                : Id == TEXT("duty-shopping") ? State->ShoppingDutyDay
                : Id == TEXT("duty-bins") ? State->BinsDutyDay : State->HouseholdDutyDay;
            if (Completed == Day) continue;
            auto& Relation = State->Relationships.FindOrAdd(TextValue(Duty, TEXT("npc")));
            Relation.Trust = FMath::Clamp(Relation.Trust + Duty->GetNumberField(TEXT("penalty_trust")), 0., 100.);
            Relation.Memories.AddUnique(TEXT("missed_") + Id);
        }
        State->LastSettledDay = Day;
    }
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
    if (!State) return;
    PlayerCar = &Vehicle;
    if (State->Scenario == TEXT("student_15") && State->Flags.Contains(TEXT("grounded")))
    {
        if (auto* Controller = Cast<AStrancicePlayerController>(Vehicle.GetController()))
            Controller->LifeNotice(FText::FromString(TEXT("Máš domácí vězení · další kontrola zhorší následky.")));
    }
}

void AStranciceLifeDirector::LoadPoliceFromSave()
{
    using namespace Strancice::Life;
    Police = MakeUnique<PoliceSystem>();
    PatrolUnit CentrePatrol;
    CentrePatrol.Id = 1;
    CentrePatrol.Position = {922.0, 966.0};
    CentrePatrol.HomePosition = {922.0, 966.0};
    CentrePatrol.Route = {{922.0, 966.0}, {860.0, 913.0}, {908.0, 889.0}, {975.0, 920.0}};
    PatrolUnit EastPatrol;
    EastPatrol.Id = 2;
    EastPatrol.Position = {1015.0, 855.0};
    EastPatrol.HomePosition = {1015.0, 855.0};
    EastPatrol.Route = {{1015.0, 855.0}, {955.0, 835.0}, {885.0, 945.0}, {945.0, 995.0}};
    Police->ConfigurePatrols({CentrePatrol, EastPatrol});

    PoliceRecord Saved;
    Saved.Warnings = State->PoliceWarnings;
    Saved.Tickets = State->PoliceTickets;
    Saved.PenaltyPoints = State->PolicePoints;
    Saved.TotalFinesCzk = State->PoliceFinesCzk;
    Saved.LastStopMinute = State->PoliceLastStopMinute;
    Saved.WantedUntilMinute = State->WantedUntil >= 0 ? static_cast<double>(State->WantedUntil) : -1.0;
    Police->RestoreRecord(Saved);
    // V1 stores historical counters, not a complete in-progress incident.
    SyncPoliceToSave();
}

void AStranciceLifeDirector::SyncPoliceToSave()
{
    if (!State || !Police) return;
    const auto& Record = Police->Record();
    State->PoliceWarnings = Record.Warnings;
    State->PoliceTickets = Record.Tickets;
    State->PolicePoints = Record.PenaltyPoints;
    State->PoliceFinesCzk = Record.TotalFinesCzk;
    State->PoliceLastStopMinute = FMath::RoundToInt(Record.LastStopMinute);
    State->WantedUntil = Record.WantedUntilMinute >= 0.0 ? FMath::CeilToInt(Record.WantedUntilMinute) : -1;
}

Strancice::Life::VisibilityContext AStranciceLifeDirector::BuildPoliceVisibility(const AStranciceVehiclePawn* Vehicle) const
{
    const double Fraction = FMath::Fmod(State->Minute, 1440.) / 1440.;
    const double Elevation = 58. * FMath::Sin((Fraction - .25) * 2. * UE_PI);
    const double Daylight = FMath::Clamp((Elevation + 5.) / 24., 0., 1.);
    const auto Weather = LifeWeather(State->Minute);
    Strancice::Life::VisibilityContext Context;
    Context.FogDensity = Weather.Fog;
    Context.Sunlight = Daylight;
    Context.Rain = Weather.Rain;
    Context.bHeadlightsOn = Vehicle && Vehicle->AreLifeHeadlightsEnabled() && Vehicle->AreHeadlightsFunctional();
    Context.BaseSightMetres = 42.0;
    return Context;
}

void AStranciceLifeDirector::GatherPoliceWitnesses(const FVector& TargetCm, const AActor* IgnoreActor, double SightRangeMetres,
    std::vector<Strancice::Life::WitnessSource>& OutWitnesses, bool& bOutPedestrianClose) const
{
    OutWitnesses.clear();
    bOutPedestrianClose = false;
    const UWorld* World = GetWorld();
    if (!World) return;
    const FVector TargetEyes = TargetCm + FVector(0, 0, 90);
    const double SightCmSq = FMath::Square(SightRangeMetres * 100.0);

    const auto HasLOS = [&](const FVector& FromCm, const AActor* IgnoreSelf) -> bool
    {
        if (FVector::DistSquared(FromCm, TargetEyes) > SightCmSq) return false;
        FHitResult Hit;
        FCollisionQueryParams Query(SCENE_QUERY_STAT(StranciceLifeWitness), true, IgnoreSelf);
        if (IgnoreActor) Query.AddIgnoredActor(IgnoreActor);
        return !World->LineTraceSingleByChannel(Hit, FromCm, TargetEyes, ECC_Visibility, Query)
            || Hit.GetActor() == IgnoreActor;
    };

    if (Police)
    {
        for (const auto& Unit : Police->Patrols())
        {
            const FVector PatrolCm(Unit.Position.X * 100.0, Unit.Position.Y * 100.0, TargetCm.Z + 145.0);
            OutWitnesses.push_back({Unit.Id, Unit.Position, true, HasLOS(PatrolCm, nullptr)});
        }
    }

    for (TActorIterator<AStranciceInformationPoint> It(World); It; ++It)
    {
        if (!It->ActorHasTag(TEXT("LifePoliceWitness"))) continue;
        const FVector Eyes = It->GetActorLocation() + FVector(0, 0, 165);
        OutWitnesses.push_back({-1, {Eyes.X / 100.0, Eyes.Y / 100.0}, true, HasLOS(Eyes, *It)});
    }

    for (TActorIterator<AStranciceLivingWorld> It(World); It; ++It)
    {
        TArray<FVector> PedPositions;
        bool bClose = false;
        It->GatherNearbyWitnessLocations(TargetCm, static_cast<float>(SightRangeMetres), PedPositions, bClose);
        bOutPedestrianClose |= bClose;
        int32 CivId = 100;
        for (const FVector& PedCm : PedPositions)
        {
            const FVector Eyes = PedCm + FVector(0, 0, 155);
            OutWitnesses.push_back({CivId++, {PedCm.X / 100.0, PedCm.Y / 100.0}, false, HasLOS(Eyes, nullptr)});
        }
        break;
    }
}

void AStranciceLifeDirector::ApplyPoliceOutcome(const Strancice::Life::PoliceEventResult& Result, AStranciceVehiclePawn* Vehicle)
{
    if (!State) return;
    if (Result.bTriggerSiren)
    {
        if (auto* Audio = WorldAudio.Get())
        {
            const FVector SirenCm(Result.SirenPosition.X * 100.0, Result.SirenPosition.Y * 100.0,
                Vehicle ? Vehicle->GetActorLocation().Z : 0.0);
            Audio->PlayWitnessSiren(SirenCm);
        }
    }
    auto* Controller = Vehicle ? Cast<AStrancicePlayerController>(Vehicle->GetController()) : nullptr;
    if (!Controller)
        Controller = Cast<AStrancicePlayerController>(UGameplayStatics::GetPlayerController(this, 0));
    if (Controller && !Result.NoticeCs.empty())
        Controller->LifeNotice(FText::FromString(UTF8_TO_TCHAR(Result.NoticeCs.c_str())));

    if (Result.bStopResolved)
    {
        const FString EventName = UTF8_TO_TCHAR(Result.EventId.c_str());
        if (!EventName.IsEmpty())
        {
            ApplyEvent(EventName);
            double JsonFine = 0;
            if (const auto Rule = Child(Child(Input.FindRef(TEXT("consequences")), TEXT("events")), EventName))
                Rule->TryGetNumberField(TEXT("fine_czk_game"), JsonFine);
            const int32 ExtraFine = FMath::Max(0, Result.FineCzk - FMath::RoundToInt(JsonFine));
            State->Money -= ExtraFine;
        }
        if (Police && Police->Record().PenaltyPoints >= 12)
            State->Flags.AddUnique(TEXT("licence_suspended"));
        State->LastControlMinute = FMath::FloorToInt(State->Minute);
        if (Vehicle) Vehicle->ClearDriveInput();
        SyncPoliceToSave();
        Save(nullptr);
    }
    else if (Result.bDetectionChanged || Result.bStopInitiated || Result.bEscalatedToPursuit || Result.bEscaped)
    {
        SyncPoliceToSave();
        if (Result.bStopInitiated || Result.bEscalatedToPursuit)
            Save(nullptr);
    }
}

void AStranciceLifeDirector::RecordCollision(AStranciceVehiclePawn& Vehicle, double ImpactKmh,
    const FVector& ImpactPoint, const AActor* OtherActor)
{
    if (!State || !Police) return;
    if (!Cast<APlayerController>(Vehicle.GetController())) return;
    const auto Visibility = BuildPoliceVisibility(&Vehicle);
    std::vector<Strancice::Life::WitnessSource> Witnesses;
    bool bPedClose = false;
    GatherPoliceWitnesses(ImpactPoint, &Vehicle, Strancice::Life::EffectiveSightRangeMetres(Visibility),
        Witnesses, bPedClose);
    Strancice::Life::AccidentReport Report;
    Report.NowMinute = State->Minute;
    Report.Location = {ImpactPoint.X / 100.0, ImpactPoint.Y / 100.0};
    Report.ImpactKmh = ImpactKmh;
    Report.bHitPedestrianOrTraffic = bPedClose || (OtherActor && OtherActor->IsA<AStranciceCharacter>());
    Report.bPlayerDriving = true;
    ApplyPoliceOutcome(Police->ReportAccident(Report, Visibility, Witnesses), &Vehicle);
}

TArray<FVector> AStranciceLifeDirector::ActivePolicePatrolLocationsCm() const
{
    TArray<FVector> Result;
    if (!Police || !Police->IsStopOrPursuitActive()) return Result;
    const int32 Idx = Police->ActivePatrolIndex();
    const auto& Patrols = Police->Patrols();
    if (Idx >= 0 && Idx < static_cast<int32>(Patrols.size()))
    {
        const auto& Unit = Patrols[Idx];
        Result.Emplace(Unit.Position.X * 100.0, Unit.Position.Y * 100.0, 0.0);
    }
    return Result;
}

bool AStranciceLifeDirector::IsPolicePursuitOrStopActive() const
{
    return Police && Police->IsStopOrPursuitActive();
}

void AStranciceLifeDirector::AssessDriver()
{
    const auto Config = Scenario();
    if (!State || !Config || !Police)
    {
        WitnessSeconds = 0;
        return;
    }
    auto* Vehicle = PlayerCar.Get();
    const bool bPlayerDriving = Vehicle && Cast<APlayerController>(Vehicle->GetController());
    const APawn* PlayerPawn = UGameplayStatics::GetPlayerPawn(this, 0);
    const FVector LocationCm = bPlayerDriving ? Vehicle->GetActorLocation()
        : (PlayerPawn ? PlayerPawn->GetActorLocation() : FVector::ZeroVector);

    const auto Visibility = BuildPoliceVisibility(bPlayerDriving ? Vehicle : nullptr);
    std::vector<Strancice::Life::WitnessSource> Witnesses;
    bool bPedClose = false;
    GatherPoliceWitnesses(LocationCm, bPlayerDriving ? Vehicle : nullptr,
        Strancice::Life::EffectiveSightRangeMetres(Visibility), Witnesses, bPedClose);

    Strancice::Life::DriverTelemetry Telemetry;
    Telemetry.NowMinute = State->Minute;
    Telemetry.DtSeconds = 1.0;
    Telemetry.PlayerPosition = {LocationCm.X / 100.0, LocationCm.Y / 100.0};
    Telemetry.bInVehicle = bPlayerDriving;
    Telemetry.bHasLicence = Config->GetBoolField(TEXT("driving_licence")) && Police->Record().PenaltyPoints < 12;
    Telemetry.SpeedKmh = bPlayerDriving ? FMath::Abs(Vehicle->GetSpeedKmh()) : 0.0;
    Telemetry.SpeedLimitKmh = LocalSpeedLimitKmh(LocationCm);
    Telemetry.bNearPedestriansOrCrossing = bPedClose;
    Telemetry.bLightsDamagedOrOffAtNight = bPlayerDriving && Visibility.Sunlight < 0.25
        && (!Vehicle->AreLifeHeadlightsEnabled() || !Vehicle->AreHeadlightsFunctional());
    Telemetry.VehicleAvgCondition = bPlayerDriving ? Vehicle->GetAverageLifeCondition() : 100;

    ApplyPoliceOutcome(Police->Step(Telemetry, Visibility, Witnesses), bPlayerDriving ? Vehicle : nullptr);
    // Expiration or a cleared investigation may have no notification; keep the HUD/save snapshot current.
    SyncPoliceToSave();
}

void AStranciceLifeDirector::UpdateDaylight()
{
    if (!State) return;
    const double Fraction = FMath::Fmod(State->Minute, 1440.) / 1440.;
    const double Elevation = 58. * FMath::Sin((Fraction - .25) * 2. * UE_PI);
    const double Daylight = FMath::Clamp((Elevation + 5.) / 24., 0., 1.);
    const auto Weather = LifeWeather(State->Minute);
    const auto* Settings = GEngine ? GEngine->GetGameUserSettings() : nullptr;
    const bool bEffects = !Settings || Settings->GetVisualEffectQuality() > 0;
    if (auto* Light = Sun.Get())
    {
        Light->SetActorRotation(FRotator(-Elevation, Fraction * 360. - 90., 0.));
        if (auto* Component = Cast<UDirectionalLightComponent>(Light->GetLightComponent()))
        {
            Component->SetIntensity(FMath::Lerp(.12, 38000. * Weather.Sunlight, Daylight));
            Component->SetLightColor(FLinearColor(1.f, FMath::Lerp(.57, .95, Daylight), FMath::Lerp(.42, .90, Daylight)));
        }
    }
    if (auto* FogActor = Fog.Get())
        if (auto* Component = FogActor->FindComponentByClass<UExponentialHeightFogComponent>())
            Component->SetFogDensity(bEffects ? Weather.Fog : 0.);
    const float StreetIntensity = bEffects ? 1750.f * FMath::Clamp((4. - Elevation) / 8., 0., 1.) : 0.f;
    for (const auto& Entry : StreetLights)
        if (auto* Lamp = Entry.Get())
            if (auto* Component = Lamp->FindComponentByClass<UPointLightComponent>())
                Component->SetIntensity(StreetIntensity);
    if (auto* Car = PlayerCar.Get())
        Car->SetLifeHeadlights(bEffects && Elevation < 4.);
    if (auto* Audio = WorldAudio.Get())
        Audio->UpdateLifeMix(Elevation < 0., Weather.Wind, Weather.Rain, Weather.Kind == Strancice::Life::Weather::Thunder);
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
            && Point.Action != TEXT("sit") && Point.Action != TEXT("read")
            && !(Point.Action == TEXT("use") && Point.Id.StartsWith(TEXT("table_")) && ActiveRoom == Home()))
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
        return Cast<UStaticMesh>(RoomAsset(Room.Id, Suffix).TryLoad());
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
            else
            {
                ApplyEvent(TEXT("kept_curfew"));
                Message = FText::FromString(TEXT("Dorazil/a jsi včas. Rodiče jsou rádi, že jsi doma."));
            }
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
        if (Point->Action == TEXT("use")) return FText::FromString(TEXT("Splnit domácí povinnost"));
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
            Character.PlayResidentAction(TEXT("OpenDoor"));
            if (auto* Audio = WorldAudio.Get()) Audio->PlayCue(TEXT("Door_Open"), Point->Location, .35f);
            if (DoorLeaves.Contains(Point->Id) && !OpenDoors.Contains(Point->Id))
            {
                OpenDoor(Point->Id);
                Message = FText::FromString(TEXT("Dveře jsou otevřené. Stiskni znovu pro odchod."));
                return true;
            }
            if (Leave(Character, Message)) Save(&Character);
            return true;
        }
        const bool bCompleted = DoAction(*Point, Message);
        if (Point->Action == TEXT("sit") || (bCompleted && Point->Action == TEXT("study")))
            Character.PlayResidentAction(TEXT("Sit"), true);
        else if (bCompleted && (Point->Action == TEXT("customer") || Point->Action == TEXT("work")))
            Character.PlayResidentAction(TEXT("Talk"), true);
        if (bCompleted) Save(&Character);
        return true;
    }
    if (const auto* Room = NearbyRoom(Position))
    {
        Message = FText::FromString(StreamRoom(Character, *Room) ? TEXT("Načítám interiér…")
            : TEXT("Interiér není připravený. Vytvoř plný balík V0.6."));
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

bool AStranciceLifeDirector::StreamRoom(AStranciceCharacter& Character, const FRoom& Room)
{
    if (RoomStream) return true;
    const auto Definition = Input.FindRef(Room.Id);
    if (!Definition) return false;
    TArray<FSoftObjectPath> Paths{RoomAsset(Room.Id, TEXT("shell")), RoomAsset(Room.Id, TEXT("decor"))};
    for (const auto& Value : Definition->GetArrayField(TEXT("interaction_points")))
    {
        const auto Point = Value->AsObject();
        const FString Id = TextValue(Point, TEXT("id"));
        if (TextValue(Point, TEXT("action")) == TEXT("enter_exit") && Id.StartsWith(TEXT("door_")))
            Paths.Add(RoomAsset(Room.Id, Id + TEXT("_leaf")));
    }
    const FRoom Destination = Room;
    const TWeakObjectPtr<AStranciceCharacter> PendingCharacter(&Character);
    RoomStream = UAssetManager::GetStreamableManager().RequestAsyncLoad(Paths,
        FStreamableDelegate::CreateWeakLambda(this, [this, Destination, PendingCharacter]()
        {
            auto* Player = PendingCharacter.Get();
            if (State && Player && Player->GetController() && ActiveRoom.IsEmpty()
                && FVector::DistSquared2D(Player->GetActorLocation(), Destination.Anchor) <= FMath::Square(550.))
            {
                FText Message;
                const bool bEntered = Enter(*Player, Destination, nullptr, Message);
                if (bEntered) Save(Player);
                if (Message.IsEmpty() && !bEntered)
                    Message = FText::FromString(TEXT("Dveře nebo interiér se nepodařilo načíst."));
                if (auto* Controller = Cast<AStrancicePlayerController>(Player->GetController()))
                    Controller->LifeRoomReady(bEntered, Message);
            }
            RoomStream.Reset();
        }));
    return RoomStream.IsValid();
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
        State->Energy = 100.f;
        State->Flags.Remove(TEXT("grounded"));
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
        AcceptDuty(TEXT("duty-shopping"), State->ShoppingDutyDay);
        ApplyEvent(TEXT("bought_goods"));
        Message = FText::FromString(FString::Printf(TEXT("Koupen rohlík za %d Kč."), Price));
        return true;
    }
    if (Point.Action == TEXT("work") && ActiveRoom == TEXT("student_home"))
    {
        const bool bDone = AcceptDuty(TEXT("duty-homework"), State->HomeworkDay);
        Message = FText::FromString(bDone ? TEXT("Domácí úkol hotový.") : TEXT("Úkol je hotový, po termínu nebo dnes není zadaný."));
        return bDone;
    }
    if (Point.Action == TEXT("use") && Point.Id.StartsWith(TEXT("table_")) && ActiveRoom == Home())
    {
        const bool bDone = State->Scenario == TEXT("student_15") ? AcceptDuty(TEXT("duty-bins"), State->BinsDutyDay)
            : AcceptDuty(TEXT("duty-household"), State->HouseholdDutyDay);
        Message = FText::FromString(bDone ? TEXT("Domácí povinnost splněna.") : TEXT("Dnes tu není včasná domácí povinnost."));
        return bDone;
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
        State->UnpaidWages += Earnings;
        State->PaidWorkDay = Today;
        AdvanceTo(Today * MinutesPerDay + End);
        Message = FText::FromString(FString::Printf(TEXT("Směna hotová. K výplatě přibylo %d Kč."), Earnings));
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
    if (Police && Police->IsStopOrPursuitActive())
    {
        const bool bPursuit = Police->Record().Escalation == Strancice::Life::EscalationLevel::Pursuit;
        Destination += bPursuit ? TEXT(" · PČR: Pronásledování") : TEXT(" · PČR: Zastav ke kontrole");
    }
    return FText::FromString(FString::Printf(TEXT("Den %d · %02d:%02d · %d Kč%s"), Today + 1, Now / 60, Now % 60,
                                            State->Money, *Destination));
}

FText AStranciceLifeDirector::PhoneSummary() const
{
    if (!State) return FText::GetEmpty();
    FString Display = Status().ToString();
    Display += FString::Printf(TEXT("\nSytost %d %% · energie %d %%"), FMath::RoundToInt(State->Satiety),
                               FMath::RoundToInt(State->Energy));
    const auto Weather = LifeWeather(State->Minute).Kind;
    const TCHAR* Conditions = TEXT("jasno");
    switch (Weather)
    {
        case Strancice::Life::Weather::Mist: Conditions = TEXT("mlha"); break;
        case Strancice::Life::Weather::Cloud: Conditions = TEXT("oblačno"); break;
        case Strancice::Life::Weather::Rain: Conditions = TEXT("déšť"); break;
        case Strancice::Life::Weather::Thunder: Conditions = TEXT("bouřka"); break;
        default: break;
    }
    Display += FString::Printf(TEXT("\nPočasí · %s"), Conditions);
    if (Police)
    {
        const auto& Record = Police->Record();
        if (Police->IsStopOrPursuitActive())
            Display += Record.Escalation == Strancice::Life::EscalationLevel::Pursuit
                ? TEXT("\nPČR · probíhá pronásledování hlídkou")
                : TEXT("\nPČR · aktivní výzva k zastavení a kontrole");
        else if (State->WantedUntil > State->Minute)
            Display += TEXT("\nPČR · hlídka prověřuje oznámení");
        if (Record.PenaltyPoints > 0 || Record.TotalFinesCzk > 0 || Record.Warnings > 0)
            Display += FString::Printf(TEXT("\nKarta řidiče · %d/12 bodů · pokuty %d Kč · domluv %d"),
                Record.PenaltyPoints, Record.TotalFinesCzk, Record.Warnings);
    }
    else if (State->WantedUntil > State->Minute)
        Display += TEXT("\nHerní kontrola · aktivní výzva k zastavení");
    if (State->Flags.Contains(TEXT("grounded")))
        Display += TEXT("\nDomácí vězení · aktivní");
    bool bAnyService = false;
    for (TActorIterator<AStranciceTransitPreview> It(GetWorld()); It; ++It)
    {
        const FString Summary = It->ServiceSummary(State->Minute);
        if (Summary.IsEmpty()) continue;
        if (!bAnyService) Display += TEXT("\n\nDoprava");
        bAnyService = true;
        Display += TEXT("\n") + Summary;
    }
    if (BusFare() > 0) Display += FString::Printf(TEXT("\nAutobusové jízdenky %d"), State->BusTickets);
    if (State->Flags.Contains(TEXT("parents_called")))
        Display += TEXT("\n\nZpráva od rodičů · Ozvi se, volali nám z kontroly.");
    const auto NPCs = Child(Input.FindRef(TEXT("npcs")), TEXT("npcs"));
    const auto Reactions = Input.FindRef(TEXT("npc_reactions"));
    const auto Config = Scenario();
    TArray<FString> Contacts;
    State->Relationships.GetKeys(Contacts);
    Contacts.Sort();
    Display += TEXT("\n\nKontakty a vzpomínky");
    for (const FString& Id : Contacts)
    {
        const auto NPC = Child(NPCs, Id);
        const auto* Relation = State->Relationships.Find(Id);
        if (!NPC || !Relation) continue;
        const FString Name = TextValue(NPC, TEXT("name"));
        Display += FString::Printf(TEXT("\n%s · důvěra %d, nálada %d"), Name.IsEmpty() ? *Id : *Name,
            FMath::RoundToInt(Relation->Trust), FMath::RoundToInt(Relation->Mood));
        if (Relation->Memories.IsEmpty()) continue;
        for (const auto& Entry : Reactions->GetArrayField(TEXT("reactions")))
        {
            const auto Rule = Entry->AsObject();
            if (TextValue(Rule, TEXT("event")) == Relation->Memories.Last()
                && TextValue(Rule, TEXT("role")) == TextValue(NPC, TEXT("role"))
                && Relation->Trust >= Rule->GetNumberField(TEXT("trust_at_least")))
            {
                Display += TEXT("\n  „") + TextValue(Rule, TEXT("line")) + TEXT("“");
                break;
            }
        }
    }

    const TCHAR* Today = DayName(Strancice::Life::Day(static_cast<int32>(State->Minute)));
    const FString SchoolId = TextValue(Config, TEXT("school"));
    if (!SchoolId.IsEmpty())
    {
        const auto Lessons = Child(Child(Child(Input.FindRef(TEXT("school_schedule")), TEXT("schools")), SchoolId), TEXT("lessons"));
        const TArray<TSharedPtr<FJsonValue>>* TodayLessons = nullptr;
        if (Lessons && Lessons->TryGetArrayField(Today, TodayLessons) && !TodayLessons->IsEmpty())
        {
            Display += TEXT("\n\nDnešní rozvrh");
            for (const auto& Value : *TodayLessons)
            {
                const auto Lesson = Value->AsObject();
                Display += TEXT("\n") + TextValue(Lesson, TEXT("start")) + TEXT("  ") + TextValue(Lesson, TEXT("subject"));
            }
        }
    }
    const auto Job = Child(Child(Input.FindRef(TEXT("jobs")), TEXT("jobs")), State->Job);
    if (const auto Shift = Child(Job, TEXT("shift")))
        Display += TEXT("\n\nPráce · ") + TextValue(Job, TEXT("title")) + TEXT("\nSměna ")
            + TextValue(Shift, TEXT("start")) + TEXT("–") + TextValue(Shift, TEXT("end"))
            + FString::Printf(TEXT("\nK výplatě %d Kč"), State->UnpaidWages);
    if (!State->Inventory.IsEmpty())
    {
        Display += TEXT("\n\nNákupy");
        for (const auto& Item : State->Inventory)
            Display += FString::Printf(TEXT("\n%s × %d"), *Item.Key, Item.Value);
    }
    if (const auto* Vehicle = PlayerCar.Get())
    {
        const auto& Condition = Vehicle->GetLifeCondition();
        Display += FString::Printf(TEXT("\n\n%s · motor %d %% · brzdy %d %%\nOdhad opravy %d Kč"),
            *Vehicle->GetFleetTitle(), Condition.FindRef(TEXT("engine")), Condition.FindRef(TEXT("brakes")),
            Vehicle->GetLifeRepairCost());
    }
    return FText::FromString(Display);
}

int32 AStranciceLifeDirector::BusFare() const
{
    if (!State) return 0;
    const auto Expenses = Child(Input.FindRef(TEXT("economy")), TEXT("expenses_czk"));
    if (!Expenses) return 0;
    for (TActorIterator<AStranciceTransitPreview> It(GetWorld()); It; ++It)
        if (It->CanSellTickets()) return Expenses->GetIntegerField(TEXT("bus_ticket"));
    return 0;
}

bool AStranciceLifeDirector::BuyBusTicket(FText& Message)
{
    const int32 Price = BusFare();
    if (Price <= 0 || !State || State->BusTickets >= 20 || State->Money < Price)
    {
        Message = FText::FromString(TEXT("Jízdenku teď nelze koupit."));
        return false;
    }
    State->Money -= Price;
    ++State->BusTickets;
    Message = FText::FromString(TEXT("Autobusová jízdenka byla přidána do telefonu."));
    return true;
}

bool AStranciceLifeDirector::UseBusTicket(bool bConsume)
{
    if (!State || State->BusTickets <= 0) return false;
    if (bConsume)
    {
        --State->BusTickets;
        ApplyEvent(TEXT("used_transport"));
        Save(Cast<AStranciceCharacter>(UGameplayStatics::GetPlayerPawn(this, 0)));
    }
    return true;
}

TArray<TPair<FString, FString>> AStranciceLifeDirector::VehicleChoices() const
{
    TArray<TPair<FString, FString>> Choices;
    const auto* Vehicle = PlayerCar.Get();
    const auto* Character = Cast<AStranciceCharacter>(UGameplayStatics::GetPlayerPawn(this, 0));
    if (!State || !Vehicle || !Character || Character->IsRidingBicycle() || Character->IsInsideTransitPreview()
        || !ActiveRoom.IsEmpty() || Vehicle->GetController()
        || FVector::DistSquared(Character->GetActorLocation(), Vehicle->GetActorLocation()) > FMath::Square(420.))
        return Choices;
    if (Vehicle->GetFleetModel() != TEXT("Lipa_16"))
        Choices.Emplace(TEXT("Lipa_16"), TEXT("Lípa 1.6"));
    for (const auto& Pair : Vehicle->GetFleetModels())
        if (Pair.Key != Vehicle->GetFleetModel())
            Choices.Emplace(Pair.Key.ToString(), Pair.Value.Title);
    Choices.Sort([](const auto& A, const auto& B) { return A.Key < B.Key; });
    return Choices;
}

bool AStranciceLifeDirector::ChangeVehicle(FName Model, FText& Message)
{
    const bool bAvailable = VehicleChoices().ContainsByPredicate([Model](const auto& Choice) {
        return FName(*Choice.Key) == Model;
    });
    if (!bAvailable)
    {
        Message = FText::FromString(TEXT("Vůz lze vybrat jen pěšky u zaparkovaného auta."));
        return false;
    }
    if (!PlayerCar->HasFleetClearance(Model))
    {
        Message = FText::FromString(TEXT("Na přistavení tohoto vozu je potřeba víc místa."));
        return false;
    }
    State->FleetConditions.FindOrAdd(PlayerCar->GetFleetModel()).Parts = PlayerCar->GetLifeCondition();
    if (!PlayerCar->SelectFleetModel(Model))
    {
        Message = FText::FromString(TEXT("Zvolený vůz zatím nelze připravit."));
        return false;
    }
    if (const auto* Saved = State->FleetConditions.Find(Model))
        PlayerCar->RestoreLifeCondition(Saved->Parts);
    Message = FText::FromString(PlayerCar->GetFleetTitle());
    return true;
}

bool AStranciceLifeDirector::SetWorkplace(const FString& JobId)
{
    const auto Job = Child(Child(Input.FindRef(TEXT("jobs")), TEXT("jobs")), JobId);
    if (!Job) return false;
    const FString Location = TextValue(Job, TEXT("location_id"));
    for (const auto& Value : Input.FindRef(TEXT("anchors"))->GetArrayField(TEXT("anchors")))
    {
        const auto Anchor = Value->AsObject();
        if (TextValue(Anchor, TEXT("location_id")) != Location || TextValue(Anchor, TEXT("kind")) != TEXT("entrance"))
            continue;
        Rooms.RemoveAll([](const FRoom& R) { return R.Id == TEXT("workplace"); });
        Rooms.Add({TEXT("workplace"), Location, TextValue(Job, TEXT("title")),
                   ReadVector(Anchor->GetArrayField(TEXT("ue_cm"))), static_cast<float>(Anchor->GetNumberField(TEXT("yaw_ue_deg")))});
        State->Job = JobId;
        return true;
    }
    return false;
}

TArray<TPair<FString, FString>> AStranciceLifeDirector::JobChoices() const
{
    TArray<TPair<FString, FString>> Choices;
    if (!State || State->Scenario != TEXT("adult_30")) return Choices;
    const auto Jobs = Child(Input.FindRef(TEXT("jobs")), TEXT("jobs"));
    for (const auto& Pair : Jobs->Values)
    {
        if (State->Job == Pair.Key) continue;
        const FString Location = TextValue(Pair.Value->AsObject(), TEXT("location_id"));
        const bool bHasEntrance = Input.FindRef(TEXT("anchors"))->GetArrayField(TEXT("anchors")).ContainsByPredicate(
            [&Location](const auto& Value) {
                const auto Anchor = Value->AsObject();
                return TextValue(Anchor, TEXT("location_id")) == Location && TextValue(Anchor, TEXT("kind")) == TEXT("entrance");
            });
        if (bHasEntrance) Choices.Emplace(Pair.Key, TextValue(Pair.Value->AsObject(), TEXT("title")));
    }
    Choices.Sort([](const auto& A, const auto& B) { return A.Key < B.Key; });
    return Choices;
}

bool AStranciceLifeDirector::ChangeJob(const FString& Job, FText& Message)
{
    const bool bAvailable = JobChoices().ContainsByPredicate([&Job](const auto& Choice) { return Choice.Key == Job; });
    if (!bAvailable || ActiveRoom == TEXT("workplace") || !SetWorkplace(Job))
    {
        Message = FText::FromString(TEXT("Práci lze změnit mimo pracoviště, pokud má nové místo přístup."));
        return false;
    }
    Message = FText::FromString(TEXT("Práce změněna. Telefon ukazuje novou směnu."));
    return true;
}

bool AStranciceLifeDirector::EndPartnership(FText& Message)
{
    if (!State || State->Scenario != TEXT("adult_30") || !Scenario()->GetBoolField(TEXT("romance_enabled"))
        || State->Flags.Contains(TEXT("single")))
    {
        Message = FText::FromString(TEXT("Nemáš partnerský vztah, který by šlo ukončit."));
        return false;
    }
    ApplyEvent(TEXT("ended_partnership"));
    Message = FText::FromString(TEXT("Vztah skončil. Reakce se objeví ve zprávách."));
    return true;
}

bool AStranciceLifeDirector::MoveOut(FText& Message)
{
    if (!State || State->Scenario != TEXT("adult_30") || State->bMovedOut || !ActiveRoom.IsEmpty())
    {
        Message = FText::FromString(TEXT("Změnu fiktivního bydlení lze provést jednou a pouze venku."));
        return false;
    }
    FRoom* Apartment = Rooms.FindByPredicate([](const FRoom& R) { return R.Id == TEXT("adult_flat"); });
    const auto Alternate = FindSpawn(TEXT("spawn-free-life"));
    const auto Household = Child(Child(Input.FindRef(TEXT("households")), TEXT("households")),
        TextValue(Scenario(), TEXT("household")));
    const auto Terms = Child(Household, TEXT("moving_out"));
    if (!Apartment || !Alternate || !Terms || !Terms->GetBoolField(TEXT("allowed"))) return false;
    const int32 Deposit = Terms->GetIntegerField(TEXT("deposit_months")) * Household->GetIntegerField(TEXT("rent_czk_month"));
    if (Deposit < 0 || State->Money < Deposit)
    {
        Message = FText::FromString(FString::Printf(TEXT("Kauce za fiktivní byt je %d Kč."), Deposit));
        return false;
    }
    State->Money -= Deposit;
    State->bMovedOut = true;
    if (!State->Flags.Contains(TEXT("single"))) ApplyEvent(TEXT("ended_partnership"));
    Apartment->Anchor = ReadVector(Alternate->GetArrayField(TEXT("ue_cm")));
    Apartment->Yaw = Alternate->GetNumberField(TEXT("yaw_ue_deg"));
    Message = FText::FromString(TEXT("Bydlení přesunuto k veřejnému startovnímu bodu na náměstí. Interiér je fiktivní."));
    return true;
}

bool AStranciceLifeDirector::Eat(FText& Message)
{
    if (!State) return false;
    TArray<FString> Products;
    State->Inventory.GetKeys(Products);
    Products.Sort();
    const auto Items = Child(Input.FindRef(TEXT("shopping")), TEXT("items"));
    for (const FString& Product : Products)
    {
        auto* Count = State->Inventory.Find(Product);
        const auto Item = Child(Items, Product);
        if (!Count || *Count < 1 || !Item || Item->GetNumberField(TEXT("satiety")) <= 0) continue;
        State->Satiety = FMath::Min(100.f, State->Satiety + static_cast<float>(Item->GetNumberField(TEXT("satiety"))));
        if (--*Count == 0) State->Inventory.Remove(Product);
        Message = FText::FromString(TEXT("Použito z inventáře · ") + Product);
        return true;
    }
    Message = FText::FromString(TEXT("V inventáři není jídlo."));
    return false;
}

bool AStranciceLifeDirector::AcceptDuty(const FString& Id, int32& CompletedDay)
{
    const int32 Absolute = static_cast<int32>(State->Minute);
    const int32 Today = Strancice::Life::Day(Absolute);
    if (CompletedDay == Today) return false;
    for (const auto& Entry : Input.FindRef(TEXT("family_duties"))->GetArrayField(TEXT("duties")))
    {
        const auto Duty = Entry->AsObject();
        if (TextValue(Duty, TEXT("id")) != Id || TextValue(Duty, TEXT("scenario")) != State->Scenario) continue;
        if (!Duty->GetArrayField(TEXT("days")).ContainsByPredicate(
            [Today](const auto& V) { return V->AsString() == DayName(Today); })
            || Strancice::Life::MinuteOfDay(Absolute) > LifeMinute(TextValue(Duty, TEXT("deadline"))))
            return false;
        CompletedDay = Today;
        auto& Relation = State->Relationships.FindOrAdd(TextValue(Duty, TEXT("npc")));
        Relation.Trust = FMath::Clamp(Relation.Trust + Duty->GetNumberField(TEXT("reward_trust")), 0., 100.);
        if (Relation.Memories.Num() == 16) Relation.Memories.RemoveAt(0);
        Relation.Memories.Add(TEXT("completed_") + Id);
        return true;
    }
    return false;
}

void AStranciceLifeDirector::PlaceAdultCar()
{
    auto* Vehicle = PlayerCar.Get();
    const auto Spawn = FindSpawn(TEXT("spawn-default-car"));
    if (!Vehicle || Vehicle->GetController() || !Spawn || !State || State->Scenario != TEXT("adult_30")) return;
    const FVector Position = ReadVector(Spawn->GetArrayField(TEXT("ue_cm")));
    FHitResult Floor;
    const FCollisionQueryParams Query(SCENE_QUERY_STAT(StranciceAdultCar), true, Vehicle);
    if (!GetWorld()->LineTraceSingleByChannel(Floor, Position + FVector(0,0,180), Position - FVector(0,0,240),
        ECC_Visibility, Query) || Floor.Normal.Z < .7) return;
    const float Yaw = Spawn->GetNumberField(TEXT("yaw_ue_deg"));
    Vehicle->SetLifeParkedPose(FTransform(FRotator(0, Yaw, 0), Floor.ImpactPoint + FVector(0,0,9)));
    Save(nullptr);
}
