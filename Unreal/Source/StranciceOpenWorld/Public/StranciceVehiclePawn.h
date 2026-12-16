#pragma once

#include "CoreMinimal.h"
#include "UObject/SoftObjectPtr.h"
#include "WheeledVehiclePawn.h"
#include "StranciceVehiclePawn.generated.h"

class UAudioComponent;
class UCameraComponent;
class UChaosVehicleWheel;
class UMaterialInterface;
class UMaterialInstanceDynamic;
class UPhysicsAsset;
class USkeletalMesh;
class USoundWave;
class USpotLightComponent;
class UStaticMesh;
class UStaticMeshComponent;
class USpringArmComponent;
class UChaosWheeledVehicleMovementComponent;
class UPrimitiveComponent;
class AStranciceWorldAudio;
class AStranciceCharacter;
class USkeletalMeshComponent;

USTRUCT()
struct FStranciceFleetModel
{
	GENERATED_BODY()

	UPROPERTY() FString Title;
	UPROPERTY() TSoftObjectPtr<USkeletalMesh> Body;
	UPROPERTY() TSoftObjectPtr<UPhysicsAsset> Physics;
	UPROPERTY() TSoftClassPtr<UChaosVehicleWheel> FrontWheel;
	UPROPERTY() TSoftClassPtr<UChaosVehicleWheel> RearWheel;
	UPROPERTY() TArray<FVector> WheelCenters;
	UPROPERTY() FVector Dimensions = FVector(415, 176, 145);
	UPROPERTY() FVector DriverEye = FVector::ZeroVector;
	UPROPERTY() FVector DriverSeat = FVector::ZeroVector;
	UPROPERTY() FVector SeatedPelvis = FVector::ZeroVector;
};

UCLASS()
class STRANCICEOPENWORLD_API AStranciceVehiclePawn : public AWheeledVehiclePawn
{
	GENERATED_BODY()

public:
	explicit AStranciceVehiclePawn(const FObjectInitializer& ObjectInitializer);

	void Drive(float Throttle, float Steering, bool bHandbrake);
	void ClearDriveInput();
	void ToggleView();
	void ResetToParkedPose();
	bool FindSafeExit(float CapsuleRadius, float CapsuleHalfHeight, FVector& OutCapsuleLocation) const;

	UFUNCTION(BlueprintPure, Category = "Strancice|Vehicle")
	float GetSpeedKmh() const;

	UFUNCTION(BlueprintPure, Category = "Strancice|Vehicle")
	bool HasUsableVehicleSetup() const;

	UFUNCTION(BlueprintCallable, Category = "Strancice|Vehicle")
	bool SetVisualBody(USkeletalMesh* VisualMesh, UPhysicsAsset* ExistingPhysicsAsset);

	UFUNCTION(BlueprintCallable, Category = "Strancice|Vehicle")
	bool ConfigureCabinView(FVector EyeOnChassis, UMaterialInterface* Glass);

	bool HasCabinView() const { return bHasCabinView; }

	UFUNCTION(BlueprintCallable, Category = "Strancice|Import")
	bool ConfigureVehicleLoops(const TArray<USoundWave*>& Sounds);

	UFUNCTION(BlueprintCallable, Category = "Strancice|Import")
	bool RegisterFleetModel(FName Id, const FString& Title, USkeletalMesh* Body,
		TSubclassOf<UChaosVehicleWheel> FrontWheel, TSubclassOf<UChaosVehicleWheel> RearWheel,
		const TArray<FVector>& Centers, FVector Dimensions, FVector Eye, FVector Seat, FVector Pelvis);

	const TMap<FName, FStranciceFleetModel>& GetFleetModels() const { return FleetModels; }
	FName GetFleetModel() const { return FleetModel; }
	FString GetFleetTitle() const;
	bool SelectFleetModel(FName Id);
	bool HasFleetClearance(FName Id) const;
	void PlayDriverDoor();
	FName NearbyDoor(const FVector& Position) const;
	void PlayDoor(FName Door);
	float DoorAngle(FName Door) const;
	void SeatFleetDriver(const AStranciceCharacter* Character);

	void ConfigureLifeDamage(const TMap<FString, int32>& Prices);
	const TMap<FString, int32>& GetLifeCondition() const { return LifeCondition; }
	void RestoreLifeCondition(const TMap<FString, int32>& Condition);
	int32 GetLifeRepairCost() const;
	void RepairLifeCondition();
	void SetLifeHeadlights(bool bEnabled);
	bool AreLifeHeadlightsEnabled() const { return bLifeHeadlightsEnabled; }
	bool AreHeadlightsFunctional() const { return LifeCondition.FindRef(TEXT("lights")) >= 40; }
	int32 GetAverageLifeCondition() const;
	void SetLifeParkedPose(const FTransform& Pose);
	UFUNCTION(BlueprintCallable, Category = "Strancice|Import")
	void SetLifeSmokeMaterial(UMaterialInterface* Material) { LifeSmokeMaterial = Material; }

protected:
	virtual void OnConstruction(const FTransform& Transform) override;
	virtual void BeginPlay() override;
	virtual void PossessedBy(AController* NewController) override;
	virtual void UnPossessed() override;
	virtual void Tick(float DeltaSeconds) override;

private:
	void ApplyPrototypeAssets();
	UChaosWheeledVehicleMovementComponent* GetWheeledMovement() const;
	UFUNCTION()
	void OnLifeImpact(UPrimitiveComponent* Component, AActor* Other, UPrimitiveComponent* OtherComponent,
		FVector NormalImpulse, const FHitResult& Hit);
	void ApplyLifeVisuals();
	void UpdateLifeSmoke(float DeltaSeconds);
	UPROPERTY()
	TMap<FName, FStranciceFleetModel> FleetModels;
	UPROPERTY(Transient)
	FStranciceFleetModel LipaModel;
	FName FleetModel = TEXT("Lipa_16");
	FVector Dimensions = FVector(415, 176, 145);
	TMap<FName, double> DoorOpenedAt;
	double NextDriveCue = 0.;
	float PreviousThrottle = 0.f;
	TWeakObjectPtr<AStranciceWorldAudio> WorldAudio;
	UPROPERTY(Transient) TObjectPtr<USoundWave> LipaIdleLoop;
	UPROPERTY(Transient) TObjectPtr<USoundWave> LipaAsphaltLoop;
	TMap<FString, int32> LifeRepairPrices;
	TMap<FString, int32> LifeCondition;
	UPROPERTY(Transient)
	TObjectPtr<UMaterialInstanceDynamic> LifeGlass;
	UPROPERTY()
	TObjectPtr<UMaterialInterface> CabinGlass;
	UPROPERTY(VisibleAnywhere)
	TArray<TObjectPtr<USpotLightComponent>> LifeHeadlights;
	UPROPERTY()
	TObjectPtr<UMaterialInterface> LifeSmokeMaterial;
	UPROPERTY(Transient)
	TObjectPtr<UStaticMesh> LifeSmokeMesh;
	UPROPERTY(Transient)
	TArray<TObjectPtr<UStaticMeshComponent>> LifeSmoke;
	float SmokeTimer = 0.f;
	bool bLifeHeadlightsEnabled = false;
	bool bFleetBraking = false;
	double LastLifeImpact = -10.;
	UPROPERTY() TObjectPtr<USkeletalMeshComponent> FleetDriver;
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> FleetFrontLights;
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> FleetRearLights;

	UPROPERTY(VisibleAnywhere, Category = "Strancice|Vehicle")
	TObjectPtr<USpringArmComponent> CameraBoom;

	UPROPERTY(VisibleAnywhere, Category = "Strancice|Vehicle")
	TObjectPtr<UCameraComponent> DrivingCamera;

	UPROPERTY(VisibleAnywhere, Category = "Strancice|Vehicle")
	TObjectPtr<UCameraComponent> CabinCamera;

	UPROPERTY()
	bool bHasCabinView = false;

	UPROPERTY(VisibleAnywhere, Category = "Strancice|Vehicle")
	TObjectPtr<UAudioComponent> EngineAudio;

	UPROPERTY()
	TArray<TObjectPtr<UAudioComponent>> LayerAudio;

	float LayerVolumes[8] = {};
	float TireSurfaceUpdate = 0.f;
	int32 TireLayerIndex = 5;

	TOptional<FTransform> InitialParkedPose;
	float PedalInput = 0.0f;
	bool bFarChaseView = false;
};
