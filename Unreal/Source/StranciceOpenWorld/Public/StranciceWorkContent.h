#pragma once

#include "CoreMinimal.h"
#include "Engine/DataAsset.h"
#include "StranciceWorkContent.generated.h"

class UAnimSequence;
class UChaosVehicleWheel;
class UMaterialInterface;
class USkeletalMesh;
class USoundWave;
class UStaticMesh;

USTRUCT()
struct FStranciceWorkVehicle
{
    GENERATED_BODY()

    UPROPERTY(EditAnywhere)
    TObjectPtr<USkeletalMesh> Body;

    UPROPERTY(EditAnywhere)
    TObjectPtr<UStaticMesh> Traffic;

    UPROPERTY(EditAnywhere)
    TArray<FVector> WheelCenters;

    UPROPERTY(EditAnywhere)
    FVector BodySize = FVector::ZeroVector;

    UPROPERTY(EditAnywhere)
    FVector DriverEye = FVector::ZeroVector;

    UPROPERTY(EditAnywhere)
    float WheelRadius = 0.f;

    UPROPERTY(EditAnywhere)
    float WheelWidth = 0.f;

    UPROPERTY(EditAnywhere)
    FVector DriverSeat = FVector::ZeroVector;

    UPROPERTY(EditAnywhere)
    TSubclassOf<UChaosVehicleWheel> FrontWheel;

    UPROPERTY(EditAnywhere)
    TSubclassOf<UChaosVehicleWheel> RearWheel;
};

UCLASS()
class STRANCICEOPENWORLD_API UStranciceWorkContent : public UDataAsset
{
    GENERATED_BODY()

public:
    static UStranciceWorkContent* Load();

    UPROPERTY(EditAnywhere)
    TMap<FName, FStranciceWorkVehicle> Vehicles;

    UPROPERTY(EditAnywhere)
    TMap<FName, TObjectPtr<USkeletalMesh>> Residents;

    UPROPERTY(EditAnywhere)
    TMap<FName, float> ResidentScales;

    UPROPERTY(EditAnywhere)
    TMap<FName, TObjectPtr<UAnimSequence>> Animations;

    UPROPERTY(EditAnywhere)
    TMap<FName, TObjectPtr<USoundWave>> Sounds;

    UPROPERTY(EditAnywhere)
    TMap<FName, TObjectPtr<UStaticMesh>> TransportParts;

    UPROPERTY(EditAnywhere)
    TMap<FName, FVector> TransportPivots;

    UPROPERTY(EditAnywhere)
    TArray<FTransform> VltavaAssembly;

    UPROPERTY(EditAnywhere)
    int32 RailGaugeMm = 0;

    UPROPERTY(EditAnywhere)
    TMap<FName, TObjectPtr<UStaticMesh>> Props;

    UPROPERTY(EditAnywhere)
    TObjectPtr<UMaterialInterface> VehicleGlass;

    UPROPERTY(EditAnywhere)
    FVector SeatedPelvis = FVector::ZeroVector;

    USoundWave* Sound(FName Name) const;
    UAnimSequence* Animation(FName Name) const;
};
