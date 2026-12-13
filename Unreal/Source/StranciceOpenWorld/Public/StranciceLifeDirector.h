#pragma once

#include "CoreMinimal.h"
#include "Engine/TimerHandle.h"
#include "GameFramework/Actor.h"
#include "StranciceLifeDirector.generated.h"

class AStranciceCharacter;
class AStranciceVehiclePawn;
class UActorComponent;
class UStaticMeshComponent;
class UStranciceLifeSave;
class FJsonObject;

UCLASS()
class AStranciceLifeDirector : public AActor
{
    GENERATED_BODY()

public:
    AStranciceLifeDirector();

    bool Start(AStranciceCharacter& Character, const FString& Scenario, bool bContinue, FText& Message);
    bool Save(const AStranciceCharacter* Character);
    bool HasSave() const;
    bool IsPlaying() const { return State != nullptr; }
    double WorldMinute() const;
    FText Status() const;
    FText Interaction(const AStranciceCharacter& Character) const;
    bool Interact(AStranciceCharacter& Character, FText& Message);
    void RecordDrive(AStranciceVehiclePawn& Vehicle);
    void ReportObservedUnlicensedDrive(AStranciceVehiclePawn& Vehicle);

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
    FVector RoomOrigin = FVector::ZeroVector;
    FString ActiveRoom;
    TSet<FString> OpenDoors;

    bool LoadInput();
    void AdvanceClock();
    void AdvanceTo(int32 Minute);
    void ApplyEvent(const FString& Event, float Scale = 1.f);
    TSharedPtr<FJsonObject> Scenario() const;
    FString Home() const;
    const FRoom* NearbyRoom(const FVector& Position) const;
    const FPoint* NearbyPoint(const FVector& Position) const;
    bool Enter(AStranciceCharacter& Character, const FRoom& Room, const FVector* HomeSpawn, FText& Message);
    bool Leave(AStranciceCharacter& Character, FText& Message);
    void ClearRoom();
    void OpenDoor(const FString& Id);
    bool DoAction(const FPoint& Point, FText& Message);
};
