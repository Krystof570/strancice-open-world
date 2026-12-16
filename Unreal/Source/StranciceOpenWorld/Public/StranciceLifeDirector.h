#pragma once

#include "CoreMinimal.h"
#include <vector>
#include "Engine/TimerHandle.h"
#include "GameFramework/Actor.h"
#include "StranciceLifeDirector.generated.h"

class AStranciceCharacter;
class AStranciceVehiclePawn;
class AStranciceWorldAudio;
class ADirectionalLight;
class AExponentialHeightFog;
class APointLight;
class UActorComponent;
class UStaticMeshComponent;
class UStranciceLifeSave;
class FJsonObject;
struct FStreamableHandle;
namespace Strancice::Life
{
class PoliceSystem;
struct PoliceEventResult;
struct VisibilityContext;
struct WitnessSource;
}

UCLASS()
class AStranciceLifeDirector : public AActor
{
    GENERATED_BODY()

public:
    AStranciceLifeDirector();
    virtual ~AStranciceLifeDirector() override;

    bool Start(AStranciceCharacter& Character, const FString& Scenario, bool bContinue, FText& Message);
    bool Save(const AStranciceCharacter* Character);
    bool HasSave() const;
    bool IsPlaying() const { return State != nullptr; }
    double WorldMinute() const;
    FText Status() const;
    FText PhoneSummary() const;
    TArray<TPair<FString, FString>> JobChoices() const;
    TArray<TPair<FString, FString>> VehicleChoices() const;
    bool ChangeVehicle(FName Model, FText& Message);
    bool ChangeJob(const FString& Job, FText& Message);
    bool EndPartnership(FText& Message);
    bool MoveOut(FText& Message);
    bool Eat(FText& Message);
    int32 BusFare() const;
    bool BuyBusTicket(FText& Message);
    bool UseBusTicket(bool bConsume);
    FText Interaction(const AStranciceCharacter& Character) const;
    bool Interact(AStranciceCharacter& Character, FText& Message);
    void RecordDrive(AStranciceVehiclePawn& Vehicle);
    void RecordCollision(AStranciceVehiclePawn& Vehicle, double ImpactKmh, const FVector& ImpactPoint, const AActor* OtherActor);
    TArray<FVector> ActivePolicePatrolLocationsCm() const;
    bool IsPolicePursuitOrStopActive() const;

protected:
    virtual void EndPlay(const EEndPlayReason::Type Reason) override;

private:
    struct FPoint
    {
        FString Id, Action;
        FVector Location;
    };
    struct FRoom
    {
        FString Id, Location, Title;
        FVector Anchor;
        float Yaw = 0.f;
    };

    UPROPERTY(Transient) TObjectPtr<UStranciceLifeSave> State;
    UPROPERTY(Transient) TArray<TObjectPtr<UActorComponent>> RoomComponents;
    UPROPERTY(Transient) TMap<FString, TObjectPtr<UStaticMeshComponent>> DoorLeaves;
    TWeakObjectPtr<AStranciceVehiclePawn> PlayerCar;
    TMap<FString, TSharedPtr<FJsonObject>> Input;
    TArray<FRoom> Rooms;
    TArray<FPoint> RoomPoints;
    FTimerHandle TimeTimer;
    FTimerHandle AdultCarTimer;
    FVector RoomOrigin = FVector::ZeroVector;
    FString ActiveRoom;
    TSet<FString> OpenDoors;

    bool LoadInput();
    void AdvanceClock();
    void AssessDriver();
    void UpdateDaylight();
    void AdvanceTo(double Minute);
    void ApplyEvent(const FString& Event, float Scale = 1.f);
    TSharedPtr<FJsonObject> Scenario() const;
    FString Home() const;
    bool AcceptDuty(const FString& Duty, int32& CompletedDay);
    TSharedPtr<FJsonObject> FindSpawn(const FString& Id) const;
    bool SetWorkplace(const FString& Job);
    void PlaceAdultCar();
    const FRoom* NearbyRoom(const FVector& Position) const;
    const FPoint* NearbyPoint(const FVector& Position) const;
    bool Enter(AStranciceCharacter& Character, const FRoom& Room, const FVector* HomeSpawn, FText& Message);
    bool StreamRoom(AStranciceCharacter& Character, const FRoom& Room);
    bool Leave(AStranciceCharacter& Character, FText& Message);
    void ClearRoom();
    void OpenDoor(const FString& Id);
    bool DoAction(const FPoint& Point, FText& Message);
    void LoadPoliceFromSave();
    void SyncPoliceToSave();
    Strancice::Life::VisibilityContext BuildPoliceVisibility(const AStranciceVehiclePawn* Vehicle) const;
    void GatherPoliceWitnesses(const FVector& TargetCm, const AActor* IgnoreActor, double SightRangeMetres,
        std::vector<Strancice::Life::WitnessSource>& OutWitnesses, bool& bOutPedestrianClose) const;
    void ApplyPoliceOutcome(const Strancice::Life::PoliceEventResult& Result, AStranciceVehiclePawn* Vehicle);
    TWeakObjectPtr<ADirectionalLight> Sun;
    TWeakObjectPtr<AStranciceWorldAudio> WorldAudio;
    TWeakObjectPtr<AExponentialHeightFog> Fog;
    TArray<TWeakObjectPtr<APointLight>> StreetLights;
    TSharedPtr<FStreamableHandle> RoomStream;
    TUniquePtr<Strancice::Life::PoliceSystem> Police;
    int32 WitnessSeconds = 0;
    float WorldMinutesPerSecond = 1.f;
};
