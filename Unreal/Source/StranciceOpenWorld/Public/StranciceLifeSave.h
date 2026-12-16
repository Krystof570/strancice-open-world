#pragma once

#include "CoreMinimal.h"
#include "GameFramework/SaveGame.h"
#include "StranciceLifeSave.generated.h"

USTRUCT()
struct FStranciceRelationship
{
    GENERATED_BODY()

    UPROPERTY(SaveGame) float Trust = 50;
    UPROPERTY(SaveGame) float Mood = 0;
    UPROPERTY(SaveGame) TArray<FString> Memories;
};

USTRUCT()
struct FStranciceFleetCondition
{
    GENERATED_BODY()

    UPROPERTY(SaveGame) TMap<FString, int32> Parts;
};

UCLASS()
class UStranciceLifeSave : public USaveGame
{
    GENERATED_BODY()

public:
    UPROPERTY(SaveGame) int32 Version = 1;
    UPROPERTY(SaveGame) FString Scenario;
    UPROPERTY(SaveGame) FString Job;
    UPROPERTY(SaveGame) int32 Money = 0;
    UPROPERTY(SaveGame) int32 UnpaidWages = 0;
    UPROPERTY(SaveGame) int32 BusTickets = 0;
    UPROPERTY(SaveGame) float Satiety = 100.f;
    UPROPERTY(SaveGame) float Energy = 100.f;
    UPROPERTY(SaveGame) double Minute = 7 * 60 + 50;
    UPROPERTY(SaveGame) int32 AwaySince = -1;
    UPROPERTY(SaveGame) int32 AttendedDay = -1;
    UPROPERTY(SaveGame) int32 PaidWorkDay = -1;
    UPROPERTY(SaveGame) int32 LastSettledDay = -1;
    UPROPERTY(SaveGame) int32 WantedUntil = -1;
    UPROPERTY(SaveGame) int32 LastControlMinute = -1;
    UPROPERTY(SaveGame) int32 PoliceWarnings = 0;
    UPROPERTY(SaveGame) int32 PoliceTickets = 0;
    UPROPERTY(SaveGame) int32 PolicePoints = 0;
    UPROPERTY(SaveGame) int32 PoliceFinesCzk = 0;
    UPROPERTY(SaveGame) int32 PoliceLastStopMinute = -1000;
    UPROPERTY(SaveGame) int32 HomeworkDay = -1;
    UPROPERTY(SaveGame) int32 ShoppingDay = -1;
    UPROPERTY(SaveGame) int32 ShoppingDutyDay = -1;
    UPROPERTY(SaveGame) int32 HouseholdDutyDay = -1;
    UPROPERTY(SaveGame) int32 BinsDutyDay = -1;
    UPROPERTY(SaveGame) int32 ReturnedDay = -1;
    UPROPERTY(SaveGame) TMap<FString, int32> Inventory;
    UPROPERTY(SaveGame) TMap<FString, FStranciceRelationship> Relationships;
    UPROPERTY(SaveGame) TArray<FString> Flags;
    UPROPERTY(SaveGame) FString Interior;
    UPROPERTY(SaveGame) FTransform FootPosition;
    UPROPERTY(SaveGame) FTransform Outside;
    UPROPERTY(SaveGame) bool bVehicleRecorded = false;
    UPROPERTY(SaveGame) bool bMovedOut = false;
    UPROPERTY(SaveGame) FTransform VehiclePosition;
    UPROPERTY(SaveGame) TMap<FString, int32> VehicleCondition;
    UPROPERTY(SaveGame) FName VehicleModel = TEXT("Lipa_16");
    UPROPERTY(SaveGame) TMap<FName, FStranciceFleetCondition> FleetConditions;
};
