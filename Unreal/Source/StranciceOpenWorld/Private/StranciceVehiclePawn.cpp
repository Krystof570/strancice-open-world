#include "StranciceVehiclePawn.h"

#include "Camera/CameraComponent.h"
#include "ChaosWheeledVehicleMovementComponent.h"
#include "Components/AudioComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Curves/RichCurve.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/World.h"
#include "GameFramework/SpringArmComponent.h"
#include "PhysicsEngine/PhysicsAsset.h"
#include "Sound/SoundWave.h"
#include "StranciceVehicleAnimInstance.h"
#include "StranciceVehicleWheel.h"
#include "UObject/SoftObjectPtr.h"

namespace
{
	const FSoftObjectPath PrototypeMesh(TEXT("/Game/Strancice/Vehicles/SK_StrancicePrototype.SK_StrancicePrototype"));
	const FSoftObjectPath PrototypeEngineSound(TEXT("/Game/Strancice/Vehicles/SW_StrancicePrototypeEngine.SW_StrancicePrototypeEngine"));
	const FName ChassisBone(TEXT("chassis"));
	const FName WheelBones[] = { TEXT("wheel_fl"), TEXT("wheel_fr"), TEXT("wheel_rl"), TEXT("wheel_rr") };
	const FVector WheelCenters[] = {
		FVector(129, -79, 34), FVector(129, 79, 34), FVector(-129, -79, 34), FVector(-129, 79, 34)
	};
	constexpr float SafeExitMaximumKmh = 4.0f;
}

AStranciceVehiclePawn::AStranciceVehiclePawn(const FObjectInitializer& ObjectInitializer)
	: Super(ObjectInitializer)
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PostPhysics;
	AutoPossessAI = EAutoPossessAI::Disabled;

	GetMesh()->BodyInstance.bSimulatePhysics = true;
	GetMesh()->BodyInstance.bUseCCD = true;
	GetMesh()->SetCollisionResponseToChannel(ECC_Pawn, ECR_Block);
	GetMesh()->SetCollisionResponseToChannel(ECC_Visibility, ECR_Block);
	GetMesh()->SetAnimInstanceClass(UStranciceVehicleAnimInstance::StaticClass());

	auto* Movement = GetWheeledMovement();
	Movement->bReverseAsBrake = true;
	Movement->bThrottleAsBrake = true;
	Movement->Mass = 1230.0f;
	Movement->ChassisWidth = 176.0f;
	Movement->ChassisHeight = 145.0f;
	Movement->DragCoefficient = 0.32f;
	Movement->bEnableCenterOfMassOverride = true;
	Movement->CenterOfMassOverride = FVector(10.0, 0.0, 51.0);
	Movement->DifferentialSetup.DifferentialType = EVehicleDifferential::FrontWheelDrive;
	Movement->TransmissionSetup.FinalRatio = 3.85f;
	Movement->TransmissionSetup.ForwardGearRatios = { 3.50f, 1.91f, 1.28f, 0.94f, 0.76f };
	Movement->TransmissionSetup.ReverseGearRatios = { 3.15f };
	Movement->TransmissionSetup.ChangeUpRPM = 5200.0f;
	Movement->TransmissionSetup.ChangeDownRPM = 1650.0f;
	Movement->TransmissionSetup.GearChangeTime = 0.26f;

	Movement->EngineSetup.MaxTorque = 175.0f;
	Movement->EngineSetup.MaxRPM = 6500.0f;
	Movement->EngineSetup.EngineIdleRPM = 900.0f;
	FRichCurve* Torque = Movement->EngineSetup.TorqueCurve.GetRichCurve();
	Torque->Reset();
	Torque->AddKey(0.0f, 0.42f);
	Torque->AddKey(1300.0f, 0.65f);
	Torque->AddKey(3200.0f, 0.98f);
	Torque->AddKey(4350.0f, 1.0f);
	Torque->AddKey(5450.0f, 0.87f);
	Torque->AddKey(6500.0f, 0.62f);

	Movement->SteeringSetup.SteeringType = ESteeringType::Ackermann;
	// Chaos' steering curve is in miles per hour.
	FRichCurve* Steering = Movement->SteeringSetup.SteeringCurve.GetRichCurve();
	Steering->Reset();
	Steering->AddKey(0.0f, 1.0f);
	Steering->AddKey(14.0f, 0.79f);
	Steering->AddKey(30.0f, 0.49f);
	Steering->AddKey(50.0f, 0.30f);
	Steering->AddKey(80.0f, 0.19f);

	Movement->WheelSetups.Reset();
	for (int32 Index = 0; Index < UE_ARRAY_COUNT(WheelBones); ++Index)
	{
		FChaosWheelSetup& Wheel = Movement->WheelSetups.AddDefaulted_GetRef();
		Wheel.BoneName = WheelBones[Index];
		Wheel.WheelClass = Index < 2 ? UStranciceVehicleFrontWheel::StaticClass() : UStranciceVehicleRearWheel::StaticClass();
		Wheel.AdditionalOffset = FVector::ZeroVector;
	}

	CameraBoom = CreateDefaultSubobject<USpringArmComponent>(TEXT("VehicleCameraBoom"));
	CameraBoom->SetupAttachment(GetMesh());
	CameraBoom->SetRelativeLocation(FVector(0, 0, 150));
	CameraBoom->SetRelativeRotation(FRotator(-10, 0, 0));
	CameraBoom->TargetArmLength = 460.0f;
	CameraBoom->bInheritPitch = false;
	CameraBoom->bInheritRoll = false;
	CameraBoom->bDoCollisionTest = true;
	CameraBoom->ProbeSize = 14.0f;
	CameraBoom->bEnableCameraLag = true;
	CameraBoom->CameraLagSpeed = 11.0f;
	CameraBoom->CameraLagMaxDistance = 70.0f;
	CameraBoom->bEnableCameraRotationLag = true;
	CameraBoom->CameraRotationLagSpeed = 9.0f;

	DrivingCamera = CreateDefaultSubobject<UCameraComponent>(TEXT("VehicleCamera"));
	DrivingCamera->SetupAttachment(CameraBoom, USpringArmComponent::SocketName);
	DrivingCamera->SetFieldOfView(85.0f);

	CabinCamera = CreateDefaultSubobject<UCameraComponent>(TEXT("CabinCamera"));
	CabinCamera->SetupAttachment(GetMesh(), ChassisBone);
	CabinCamera->SetAutoActivate(false);
	CabinCamera->SetFieldOfView(85.0f);

	EngineAudio = CreateDefaultSubobject<UAudioComponent>(TEXT("EngineLoop"));
	EngineAudio->SetupAttachment(GetMesh());
	EngineAudio->SetRelativeLocation(FVector(144, 0, 65));
	EngineAudio->bAutoActivate = false;
	EngineAudio->SetVolumeMultiplier(0.18f);
}

void AStranciceVehiclePawn::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	ApplyPrototypeAssets();
}

void AStranciceVehiclePawn::ApplyPrototypeAssets()
{
	if (!GetMesh()->GetSkeletalMeshAsset())
	{
		if (auto* MeshAsset = Cast<USkeletalMesh>(PrototypeMesh.TryLoad()))
		{
			GetMesh()->SetSkeletalMeshAsset(MeshAsset);
			GetWheeledMovement()->RecreatePhysicsState();
		}
	}

	if (!EngineAudio->Sound)
	{
		if (auto* EngineLoop = Cast<USoundWave>(PrototypeEngineSound.TryLoad()))
		{
			EngineAudio->SetSound(EngineLoop);
		}
	}
}

void AStranciceVehiclePawn::BeginPlay()
{
	Super::BeginPlay();
	ApplyPrototypeAssets();
	if (!HasUsableVehicleSetup())
	{
		UE_LOG(LogTemp, Error, TEXT("%s: vehicle mesh, chassis physics asset or wheel axes are invalid. Run the vehicle import and check the map."), *GetName());
		return;
	}
	InitialParkedPose = GetActorTransform();
	GetWheeledMovement()->SetParked(GetController() == nullptr);
}

void AStranciceVehiclePawn::PossessedBy(AController* NewController)
{
	Super::PossessedBy(NewController);
	GetWheeledMovement()->SetParked(false);
	if (EngineAudio->Sound)
	{
		EngineAudio->Play();
	}
}

void AStranciceVehiclePawn::UnPossessed()
{
	ClearDriveInput();
	GetWheeledMovement()->SetParked(true);
	EngineAudio->Stop();
	Super::UnPossessed();
}

void AStranciceVehiclePawn::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (EngineAudio->IsPlaying())
	{
		const float RPM = GetWheeledMovement()->GetEngineRotationSpeed();
		const float Pitch = FMath::GetMappedRangeValueClamped(FVector2D(900.0, 6500.0), FVector2D(0.96, 2.85), RPM);
		EngineAudio->SetPitchMultiplier(Pitch);
		EngineAudio->SetVolumeMultiplier(0.18f + 0.14f * PedalInput);
	}
}

void AStranciceVehiclePawn::Drive(float Throttle, float Steering, bool bHandbrake)
{
	auto* Movement = GetWheeledMovement();
	PedalInput = FMath::Clamp(FMath::Abs(Throttle), 0.0f, 1.0f);
	Movement->SetThrottleInput(FMath::Clamp(Throttle, 0.0f, 1.0f));
	Movement->SetBrakeInput(FMath::Clamp(-Throttle, 0.0f, 1.0f));
	Movement->SetSteeringInput(FMath::Clamp(Steering, -1.0f, 1.0f));
	Movement->SetHandbrakeInput(bHandbrake);
}

void AStranciceVehiclePawn::ClearDriveInput()
{
	Drive(0.0f, 0.0f, false);
}

void AStranciceVehiclePawn::ResetToParkedPose()
{
	if (!InitialParkedPose.IsSet())
	{
		return;
	}

	ClearDriveInput();
	SetActorTransform(InitialParkedPose.GetValue(), false, nullptr, ETeleportType::TeleportPhysics);
	GetMesh()->SetAllPhysicsLinearVelocity(FVector::ZeroVector);
	GetMesh()->SetAllPhysicsAngularVelocityInRadians(FVector::ZeroVector);
	GetWheeledMovement()->ResetVehicle();
	GetWheeledMovement()->SetParked(GetController() == nullptr);
}

void AStranciceVehiclePawn::ToggleView()
{
	if (bHasCabinView)
	{
		const bool bShowCabin = !CabinCamera->IsActive();
		DrivingCamera->SetActive(!bShowCabin);
		CabinCamera->SetActive(bShowCabin);
		return;
	}
	bFarChaseView = !bFarChaseView;
	CameraBoom->TargetArmLength = bFarChaseView ? 650.0f : 460.0f;
	CameraBoom->SetRelativeLocation(FVector(0, 0, bFarChaseView ? 200 : 150));
}

bool AStranciceVehiclePawn::ConfigureCabinView(FVector EyeOnChassis, UMaterialInterface* Glass)
{
	const int32 GlassIndex = GetMesh()->GetMaterialIndex(TEXT("GlassDark"));
	if (!Glass || GlassIndex == INDEX_NONE)
	{
		return false;
	}
	Modify();
	CabinCamera->Modify();
	CabinCamera->SetRelativeLocation(EyeOnChassis);
	GetMesh()->Modify();
	GetMesh()->SetMaterial(GlassIndex, Glass);
	bHasCabinView = true;
	return true;
}

float AStranciceVehiclePawn::GetSpeedKmh() const
{
	return static_cast<float>(GetVelocity().Size2D() * 0.036);
}

bool AStranciceVehiclePawn::SetVisualBody(USkeletalMesh* VisualMesh, UPhysicsAsset* ExistingPhysicsAsset)
{
	if (!VisualMesh || !ExistingPhysicsAsset)
	{
		return false;
	}
	Modify();
	USkeletalMeshComponent* Mesh = GetMesh();
	Mesh->Modify();
	USkeletalMesh* PreviousMesh = Mesh->GetSkeletalMeshAsset();
	UPhysicsAsset* PreviousPhysics = Mesh->GetPhysicsAsset();
	Mesh->SetSkeletalMeshAsset(VisualMesh);
	Mesh->SetPhysicsAsset(ExistingPhysicsAsset, true);
	if (!HasUsableVehicleSetup())
	{
		Mesh->SetSkeletalMeshAsset(PreviousMesh);
		Mesh->SetPhysicsAsset(PreviousPhysics, true);
		GetWheeledMovement()->RecreatePhysicsState();
		return false;
	}
	GetWheeledMovement()->RecreatePhysicsState();
	return true;
}

bool AStranciceVehiclePawn::HasUsableVehicleSetup() const
{
	const USkeletalMesh* SkeletalMesh = GetMesh()->GetSkeletalMeshAsset();
	const UPhysicsAsset* PhysicsAsset = GetMesh()->GetPhysicsAsset();
	if (!SkeletalMesh || !PhysicsAsset || PhysicsAsset->FindBodyIndex(ChassisBone) == INDEX_NONE)
	{
		return false;
	}

	for (int32 Index = 0; Index < UE_ARRAY_COUNT(WheelBones); ++Index)
	{
		const int32 BoneIndex = GetMesh()->GetBoneIndex(WheelBones[Index]);
		if (BoneIndex == INDEX_NONE || !SkeletalMesh->GetComposedRefPoseMatrix(BoneIndex).GetOrigin().Equals(WheelCenters[Index], 1.0))
		{
			return false;
		}
	}

	// Chaos calculates the wheel offsets in the reference chassis body's frame.
	const FMatrix Chassis = SkeletalMesh->GetComposedRefPoseMatrix(ChassisBone);
	return Chassis.GetOrigin().IsNearlyZero(1.0)
		&& Chassis.GetScaledAxis(EAxis::X).Equals(FVector::ForwardVector, 0.01)
		&& Chassis.GetScaledAxis(EAxis::Y).Equals(FVector::RightVector, 0.01)
		&& Chassis.GetScaledAxis(EAxis::Z).Equals(FVector::UpVector, 0.01);
}

bool AStranciceVehiclePawn::FindSafeExit(float CapsuleRadius, float CapsuleHalfHeight, FVector& OutCapsuleLocation) const
{
	if (!GetWorld() || GetSpeedKmh() > SafeExitMaximumKmh || FVector::DotProduct(GetActorUpVector(), FVector::UpVector) < 0.7)
	{
		return false;
	}

	const FCollisionQueryParams PathQuery(SCENE_QUERY_STAT(StranciceVehicleExit), true, this);
	const FCollisionQueryParams SpawnQuery(SCENE_QUERY_STAT(StranciceVehicleExitCapsule), false);
	const FCollisionShape Capsule = FCollisionShape::MakeCapsule(CapsuleRadius, CapsuleHalfHeight);
	const FCollisionObjectQueryParams FloorObjects(ECC_WorldStatic);
	const FRotator Yaw(0.0, GetActorRotation().Yaw, 0.0);
	const FVector Origin = GetActorLocation();
	const double SideDistance = 114.0 + CapsuleRadius;
	const double EndDistance = 236.0 + CapsuleRadius;
	const FVector LocalCandidates[] = {
		FVector(22, -SideDistance, 0), FVector(22, SideDistance, 0),
		FVector(-86, -SideDistance, 0), FVector(-86, SideDistance, 0),
		FVector(-EndDistance, 0, 0), FVector(EndDistance, 0, 0),
	};

	for (const FVector& Local : LocalCandidates)
	{
		const FVector Candidate = Origin + Yaw.RotateVector(Local);
		FHitResult Floor;
		if (!GetWorld()->LineTraceSingleByObjectType(Floor, Candidate + FVector(0, 0, 110),
			Candidate - FVector(0, 0, 85), FloorObjects, PathQuery) || Floor.ImpactNormal.Z < 0.73)
		{
			continue;
		}
		const FVector Center = Floor.ImpactPoint + FVector(0, 0, CapsuleHalfHeight + 4.0f);
		if (GetWorld()->OverlapBlockingTestByChannel(Center, FQuat::Identity, ECC_Pawn, Capsule, SpawnQuery))
		{
			continue;
		}

		const FVector PathStart = FVector(Origin.X, Origin.Y, Center.Z);
		FHitResult Blocker;
		const FCollisionShape Clearance = FCollisionShape::MakeSphere(CapsuleRadius * 0.6f);
		if (GetWorld()->SweepSingleByChannel(Blocker, PathStart, Center, FQuat::Identity, ECC_Pawn, Clearance, PathQuery))
		{
			continue;
		}

		OutCapsuleLocation = Center;
		return true;
	}
	return false;
}

UChaosWheeledVehicleMovementComponent* AStranciceVehiclePawn::GetWheeledMovement() const
{
	return CastChecked<UChaosWheeledVehicleMovementComponent>(GetVehicleMovementComponent());
}
