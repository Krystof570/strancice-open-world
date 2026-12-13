#pragma once

#include "CoreMinimal.h"
#include "WheeledVehiclePawn.h"
#include "StranciceVehiclePawn.generated.h"

class AStranciceCharacter;
class UStranciceWorkContent;
class UAudioComponent;
class UCameraComponent;
class UMaterialInterface;
class UMaterialInstanceDynamic;
class UPhysicsAsset;
class USkeletalMesh;
class USkeletalMeshComponent;
class USoundWave;
class USpotLightComponent;
class UStaticMesh;
class UStaticMeshComponent;
class USpringArmComponent;
class UChaosWheeledVehicleMovementComponent;
class UPrimitiveComponent;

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

    UFUNCTION(BlueprintCallable, Category = "Strancice|Import")
    bool ConfigureWorkVehicle(UStranciceWorkContent* Content, FName Model);

    bool UsesWorkBody() const { return WorkContent != nullptr; }
    void PlayWorkDoor(FName Door = TEXT("door_fl"));
    bool OpenClosestWorkDoor(const FVector& Position);
    void SeatWorkDriver(const AStranciceCharacter* Character);
    float WorkDoorAngle() const { return DoorAngle; }
    FName WorkDoorBone() const { return DoorBone; }

	bool HasCabinView() const { return bHasCabinView; }

	UFUNCTION(BlueprintCallable, Category = "Strancice|Import")
	bool ConfigureVehicleLoops(const TArray<USoundWave*>& Sounds);

	void ConfigureLifeDamage(const TMap<FString, int32>& Prices);
	const TMap<FString, int32>& GetLifeCondition() const { return LifeCondition; }
	void RestoreLifeCondition(const TMap<FString, int32>& Condition);
	int32 GetLifeRepairCost() const;
	void RepairLifeCondition();
	void SetLifeHeadlights(bool bEnabled);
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
    void PlayWorkCue(FName Cue, float Volume) const;

    UPROPERTY()
    TObjectPtr<UStranciceWorkContent> WorkContent;
    UPROPERTY()
    FName WorkModel;
    UPROPERTY()
    TObjectPtr<UAudioComponent> WorkTire;
    UPROPERTY()
    TObjectPtr<USkeletalMeshComponent> WorkDriver;
    UPROPERTY(Transient)
    TObjectPtr<UMaterialInstanceDynamic> WorkFrontLamp;
    UPROPERTY(Transient)
    TObjectPtr<UMaterialInstanceDynamic> WorkRearLamp;
    FName DoorBone = TEXT("door_fl");
    float DoorAngle = 0.f;
    float DoorHold = 0.f;
    bool bDoorClosingCue = false;
    bool bAcceleratorHeld = false;
    bool bBrakeHeld = false;
    double NextAccelerationCue = 0.;
    double NextBrakeCue = 0.;

	TMap<FString, int32> LifeRepairPrices;
	TMap<FString, int32> LifeCondition;
	UPROPERTY(Transient)
	TObjectPtr<UMaterialInstanceDynamic> LifeGlass;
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
	double LastLifeImpact = -10.;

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
