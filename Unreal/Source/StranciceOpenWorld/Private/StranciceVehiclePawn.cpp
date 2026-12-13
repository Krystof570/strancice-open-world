#include "StranciceVehiclePawn.h"

#include "StranciceCharacter.h"
#include "StranciceWorkContent.h"
#include "Animation/AnimSequence.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

#include "Camera/CameraComponent.h"
#include "ChaosWheeledVehicleMovementComponent.h"
#include "Components/AudioComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Curves/RichCurve.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "GameFramework/SpringArmComponent.h"
#include "GameFramework/GameUserSettings.h"
#include "Life/LifeRules.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "PhysicsEngine/PhysicsAsset.h"
#include "Sound/SoundWave.h"
#include "StranciceVehicleAnimInstance.h"
#include "StranciceVehicleWheel.h"
#include "UObject/SoftObjectPtr.h"
#include "UObject/ConstructorHelpers.h"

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
    WorkTire = CreateDefaultSubobject<UAudioComponent>(TEXT("WorkRoadLoop"));
    WorkTire->SetupAttachment(GetMesh());
    WorkTire->bAutoActivate = false;
    WorkDriver = CreateDefaultSubobject<USkeletalMeshComponent>(TEXT("WorkDriver"));
    WorkDriver->SetupAttachment(GetMesh());
    WorkDriver->SetHiddenInGame(true);
    WorkDriver->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	static ConstructorHelpers::FObjectFinder<UStaticMesh> SmokeSphere(TEXT("/Engine/BasicShapes/Sphere.Sphere"));
	LifeSmokeMesh = SmokeSphere.Object;
	for (int32 Side = 0; Side < 2; ++Side)
	{
		auto* Light = CreateDefaultSubobject<USpotLightComponent>(Side == 0 ? TEXT("LifeHeadlightLeft") : TEXT("LifeHeadlightRight"));
		Light->SetupAttachment(GetMesh());
		Light->SetMobility(EComponentMobility::Movable);
		Light->SetRelativeLocation(FVector(205, Side == 0 ? -63 : 63, 54));
		Light->SetRelativeRotation(FRotator(-8, 0, 0));
		Light->SetOuterConeAngle(28.f);
		Light->SetAttenuationRadius(1550.f);
		Light->SetCastShadows(false);
		Light->SetVisibility(false);
		LifeHeadlights.Add(Light);
	}
	for (int32 Index = 0; Index < UE_ARRAY_COUNT(LayerVolumes); ++Index)
	{
		UAudioComponent* Layer = CreateDefaultSubobject<UAudioComponent>(*FString::Printf(TEXT("LipaLoop%d"), Index));
		Layer->SetupAttachment(GetMesh());
		Layer->bAutoActivate = false;
		Layer->SetVolumeMultiplier(0.f);
		LayerAudio.Add(Layer);
	}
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
    if (WorkContent)
    {
        FString Override;
        if (FParse::Value(FCommandLine::Get(), TEXT("WorkCar="), Override)
            && !ConfigureWorkVehicle(WorkContent, FName(*Override)))
        {
            UE_LOG(LogTemp, Warning, TEXT("WorkCar %s is unavailable. Keeping the map vehicle."), *Override);
        }
        const int32 Front=GetMesh()->GetMaterialIndex(TEXT("Headlight"));
        const int32 Rear=GetMesh()->GetMaterialIndex(TEXT("Taillight"));
        if (Front!=INDEX_NONE) WorkFrontLamp=GetMesh()->CreateDynamicMaterialInstance(Front);
        if (Rear!=INDEX_NONE) WorkRearLamp=GetMesh()->CreateDynamicMaterialInstance(Rear);
        SetLifeHeadlights(false);
    }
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
    if (WorkContent)
    {
        PlayWorkCue(TEXT("Car_Start"), .35f);
        EngineAudio->Play();
        WorkTire->Play();
    }
	else if (LayerAudio[0]->Sound)
	{
		for (UAudioComponent* Layer : LayerAudio)
		{
			Layer->Play();
		}
	}
	else if (EngineAudio->Sound)
	{
		EngineAudio->Play();
	}
}

void AStranciceVehiclePawn::UnPossessed()
{
	ClearDriveInput();
	GetWheeledMovement()->SetParked(true);
	EngineAudio->Stop();
    WorkTire->Stop();
    SeatWorkDriver(nullptr);
    bAcceleratorHeld = bBrakeHeld = false;
	for (UAudioComponent* Layer : LayerAudio)
	{
		Layer->Stop();
	}
	Super::UnPossessed();
}

void AStranciceVehiclePawn::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (!LifeCondition.IsEmpty()) UpdateLifeSmoke(DeltaSeconds);
    if (WorkContent)
    {
        DoorHold = FMath::Max(0.f, DoorHold - DeltaSeconds);
        DoorAngle = FMath::FInterpTo(DoorAngle, DoorHold > 0.f ? 66.f : 0.f, DeltaSeconds, 8.f);
        if (bDoorClosingCue && DoorHold <= 0.f && DoorAngle <= 8.f)
        {
            bDoorClosingCue = false;
            PlayWorkCue(TEXT("Door_Close"), .36f);
        }
        const float Speed = GetSpeedKmh();
        if (WorkTire->IsPlaying())
        {
            WorkTire->SetVolumeMultiplier(FMath::GetMappedRangeValueClamped(
                FVector2D(4.,65.),FVector2D(0.,.20),Speed));
            WorkTire->SetPitchMultiplier(FMath::Clamp(Speed / 48.f,.65f,1.35f));
        }
    }
	if (EngineAudio->IsPlaying())
	{
		const float RPM = GetWheeledMovement()->GetEngineRotationSpeed();
		const float Pitch = FMath::GetMappedRangeValueClamped(FVector2D(900.0, 6500.0), FVector2D(0.96, 2.85), RPM);
		EngineAudio->SetPitchMultiplier(Pitch);
		EngineAudio->SetVolumeMultiplier(0.18f + 0.14f * PedalInput);
	}
	if (!GetController() || !LayerAudio[0]->Sound)
	{
		return;
	}
	const float RPM = GetWheeledMovement()->GetEngineRotationSpeed();
	const float Speed = GetSpeedKmh();
	const float RPMCenters[] = {825.f, 1700.f, 3025.f, 4925.f};
	int32 Band = 0;
	while (Band < 2 && RPM > RPMCenters[Band + 1])
	{
		++Band;
	}
	const float Blend = FMath::GetMappedRangeValueClamped(FVector2D(RPMCenters[Band], RPMCenters[Band + 1]),
		FVector2D(0, 1), RPM);
	const bool bCabin = CabinCamera->IsActive();
	const float Motor = (0.18f + 0.14f * PedalInput) * (bCabin ? 0.25f : 1.f);
	float Target[8] = {};
	Target[Band] = Motor * (1.f - Blend);
	Target[Band + 1] = Motor * Blend;
	Target[4] = bCabin ? 0.15f + 0.1f * PedalInput : 0.f;
	TireSurfaceUpdate -= DeltaSeconds;
	if (TireSurfaceUpdate <= 0.f)
	{
		TireSurfaceUpdate = 0.2f;
		const FCollisionQueryParams Query(SCENE_QUERY_STAT(StranciceTireSound), true, this);
		FHitResult Hit;
		const FVector Point = GetActorLocation();
		if (GetWorld()->LineTraceSingleByChannel(Hit, Point + FVector(0, 0, 30),
			Point - FVector(0, 0, 200), ECC_Visibility, Query) && Hit.GetActor())
		{
			const AActor* Surface = Hit.GetActor();
			TireLayerIndex = Surface->ActorHasTag(TEXT("StranciceSurface.Wet")) ? 6
				: Surface->ActorHasTag(TEXT("StranciceSurface.Asphalt")) ? 5 : 7;
		}
	}
	Target[TireLayerIndex] = FMath::GetMappedRangeValueClamped(FVector2D(5, 65), FVector2D(0, 0.22f), Speed);
	for (int32 Index = 0; Index < LayerAudio.Num(); ++Index)
	{
		LayerVolumes[Index] = FMath::FInterpTo(LayerVolumes[Index], Target[Index], DeltaSeconds, 8.f);
		LayerAudio[Index]->SetVolumeMultiplier(LayerVolumes[Index]);
		const float Pitch = Index < 4 ? FMath::Clamp(RPM / RPMCenters[Index], 0.7f, 1.65f)
			: Index == 4 ? FMath::Clamp(RPM / 2725.f, 0.65f, 1.55f)
			: FMath::Clamp(Speed / 65.f, 0.62f, 1.35f);
		LayerAudio[Index]->SetPitchMultiplier(Pitch);
	}
}

bool AStranciceVehiclePawn::ConfigureVehicleLoops(const TArray<USoundWave*>& Sounds)
{
	if (Sounds.Num() != LayerAudio.Num() || Sounds.ContainsByPredicate([](const USoundWave* Sound)
	{
		return !Sound || Sound->NumChannels != 1;
	}))
	{
		return false;
	}
	Modify();
	for (int32 Index = 0; Index < Sounds.Num(); ++Index)
	{
		LayerAudio[Index]->Modify();
		LayerAudio[Index]->SetSound(Sounds[Index]);
	}
	return true;
}

void AStranciceVehiclePawn::Drive(float Throttle, float Steering, bool bHandbrake)
{
	auto* Movement = GetWheeledMovement();
	PedalInput = FMath::Clamp(FMath::Abs(Throttle), 0.0f, 1.0f);
	const auto Condition = [this](const TCHAR* Part) {
		const int32* Value = LifeCondition.Find(Part);
		return Value ? *Value / 100.f : 1.f;
	};
	Movement->SetThrottleInput(FMath::Clamp(Throttle, 0.0f, 1.0f) * FMath::Lerp(.15f, 1.f, Condition(TEXT("engine"))));
	Movement->SetBrakeInput(FMath::Clamp(-Throttle, 0.0f, 1.0f) * FMath::Lerp(.30f, 1.f, Condition(TEXT("brakes"))));
	Movement->SetSteeringInput(FMath::Clamp(Steering, -1.0f, 1.0f) * FMath::Lerp(.55f, 1.f, Condition(TEXT("wheels"))));
	Movement->SetHandbrakeInput(bHandbrake);
    if (WorkContent && GetController())
    {
        const double Now = GetWorld()->GetTimeSeconds();
        if (Throttle > .7f && !bAcceleratorHeld && Now >= NextAccelerationCue)
        {
            PlayWorkCue(TEXT("Car_Acceleration"), .12f);
            NextAccelerationCue = Now + 4.;
        }
        if (Throttle < -.5f && !bBrakeHeld && GetSpeedKmh() > 15.f && Now >= NextBrakeCue)
        {
            PlayWorkCue(TEXT("Car_Brake"), .38f);
            NextBrakeCue = Now + 2.5;
        }
        bAcceleratorHeld = Throttle > .7f;
        bBrakeHeld = Throttle < -.5f;
        if (WorkRearLamp)
            WorkRearLamp->SetScalarParameterValue(TEXT("WorkLight"),
                LifeCondition.FindRef(TEXT("lights")) < 40 && LifeCondition.Contains(TEXT("lights"))
                ? 0.f : (bBrakeHeld ? 1.7f : (bLifeHeadlightsEnabled ? .7f : .07f)));
    }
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
        WorkDriver->SetHiddenInGame(bShowCabin || !GetController() || !WorkDriver->GetSkeletalMeshAsset());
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

    const FStranciceWorkVehicle* Model = WorkContent ? WorkContent->Vehicles.Find(WorkModel) : nullptr;
    if (Model && Model->WheelCenters.Num() != UE_ARRAY_COUNT(WheelBones))
        return false;
	for (int32 Index = 0; Index < UE_ARRAY_COUNT(WheelBones); ++Index)
	{
        const FVector Expected = Model ? Model->WheelCenters[Index] : WheelCenters[Index];
		const int32 BoneIndex = GetMesh()->GetBoneIndex(WheelBones[Index]);
		if (BoneIndex == INDEX_NONE || !SkeletalMesh->GetComposedRefPoseMatrix(BoneIndex).GetOrigin().Equals(Expected, 1.0))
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
    const auto* Model = WorkContent ? WorkContent->Vehicles.Find(WorkModel) : nullptr;
    const double SideDistance = (Model ? Model->BodySize.Y * .5 + 29. : 114.) + CapsuleRadius;
    const double EndDistance = (Model ? Model->BodySize.X * .5 + 24. : 236.) + CapsuleRadius;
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

void AStranciceVehiclePawn::ConfigureLifeDamage(const TMap<FString, int32>& Prices)
{
    LifeRepairPrices = Prices;
    for (const auto& Pair : Prices)
        if (!LifeCondition.Contains(Pair.Key)) LifeCondition.Add(Pair.Key, 100);
    if (!Prices.IsEmpty())
    {
        GetMesh()->SetNotifyRigidBodyCollision(true);
        GetMesh()->OnComponentHit.AddUniqueDynamic(this, &AStranciceVehiclePawn::OnLifeImpact);
        const int32 Slot = GetMesh()->GetMaterialIndex(TEXT("GlassDark"));
        if (Slot != INDEX_NONE && !LifeGlass)
            LifeGlass = GetMesh()->CreateDynamicMaterialInstance(Slot);
    }
}

void AStranciceVehiclePawn::RestoreLifeCondition(const TMap<FString, int32>& Condition)
{
    for (const auto& Pair : Condition)
        if (LifeRepairPrices.Contains(Pair.Key) || Pair.Key.StartsWith(TEXT("dmg_")))
            LifeCondition.Add(Pair.Key, FMath::Clamp(Pair.Value, 0, 100));
    ApplyLifeVisuals();
}

int32 AStranciceVehiclePawn::GetLifeRepairCost() const
{
    int32 Cost = 0;
    for (const auto& Pair : LifeRepairPrices)
        Cost += Strancice::Life::RepairPrice(LifeCondition.FindRef(Pair.Key), Pair.Value);
    return Cost;
}

void AStranciceVehiclePawn::RepairLifeCondition()
{
    for (auto& Pair : LifeCondition) Pair.Value = 100;
    ApplyLifeVisuals();
}

void AStranciceVehiclePawn::SetLifeParkedPose(const FTransform& Pose)
{
    InitialParkedPose = Pose;
    ResetToParkedPose();
}

void AStranciceVehiclePawn::OnLifeImpact(UPrimitiveComponent*, AActor* Other, UPrimitiveComponent*,
    FVector NormalImpulse, const FHitResult& Hit)
{
    if (!Other || Other == this || LifeRepairPrices.IsEmpty()) return;
    const double Now = GetWorld()->GetTimeSeconds();
    const double DeltaKmh = NormalImpulse.Size() / FMath::Max(1., static_cast<double>(GetMesh()->GetMass())) * .036;
    const int32 Loss = Strancice::Life::DamageLoss(DeltaKmh);
    if (Loss == 0 || Now - LastLifeImpact < .25) return;
    LastLifeImpact = Now;
    PlayWorkCue(Loss >= 28 ? TEXT("Body_Impact_Hard") : TEXT("Body_Impact_Soft"), .55f);
    const auto* Model = WorkContent ? WorkContent->Vehicles.Find(WorkModel) : nullptr;
    const FVector Local = GetActorTransform().InverseTransformPosition(Hit.ImpactPoint);
    const auto Damage = [this, DeltaKmh](const FString& Part, double Weight)
    {
        if (int32* Condition = LifeCondition.Find(Part))
            *Condition = FMath::Max(0, *Condition - Strancice::Life::DamageLoss(DeltaKmh, Weight));
    };
    const auto Morph = [this, Loss](const FString& Name)
    {
        if (!LifeCondition.Contains(Name)) LifeCondition.Add(Name, 100);
        int32& Condition = LifeCondition.FindChecked(Name);
        Condition = FMath::Max(0, Condition - Loss);
    };
    if (Local.Z > (Model ? Model->BodySize.Z * .87 : 128.))
    {
        Damage(TEXT("roof"), 1.0);
        Damage(TEXT("glass"), .35);
        Morph(TEXT("dmg_roof"));
    }
    else if (FMath::Abs(Local.Y) > (Model ? Model->BodySize.Y * .37 : 65.)
        && FMath::Abs(Local.X) < (Model ? Model->BodySize.X * .44 : 196.))
    {
        const FString Side = Local.Y < 0. ? TEXT("l") : TEXT("r");
        const FString Axle = Local.X >= 0. ? TEXT("f") : TEXT("r");
        const bool bWheelArea = FMath::Abs(Local.X) > (Model ? Model->BodySize.X * .24 : 102.);
        Damage(bWheelArea ? TEXT("fenders") : TEXT("doors"), 1.0);
        Morph((bWheelArea ? FString(TEXT("dmg_fender_")) : FString(TEXT("dmg_door_"))) + Axle + Side);
        if (bWheelArea)
        {
            Damage(TEXT("wheels"), .65);
            Damage(TEXT("suspension"), .35);
        }
    }
    else if (Local.X >= 0.)
    {
        Damage(TEXT("front_bumper"), 1.0);
        Damage(TEXT("hood"), .35);
        Damage(TEXT("engine"), .35);
        Damage(TEXT("brakes"), .35);
        Damage(TEXT("lights"), .35);
        if (Local.Z > 72.) Damage(TEXT("glass"), .35);
        Morph(TEXT("dmg_front_bumper"));
        if (Local.Z > 58.) Morph(TEXT("dmg_hood"));
    }
    else
    {
        Damage(TEXT("rear_bumper"), 1.0);
        Damage(TEXT("lights"), .35);
        Morph(TEXT("dmg_rear_bumper"));
    }
    ApplyLifeVisuals();
}

void AStranciceVehiclePawn::ApplyLifeVisuals()
{
    for (const auto& Pair : LifeCondition)
        if (Pair.Key.StartsWith(TEXT("dmg_")))
        {
            const float Weight = Pair.Value >= 75 ? 0.f : Pair.Value >= 50 ? .35f : Pair.Value >= 25 ? .70f : 1.f;
            GetMesh()->SetMorphTarget(FName(*Pair.Key), Weight);
        }
    if (LifeGlass)
        LifeGlass->SetScalarParameterValue(TEXT("LifeCrackAmount"),
            FMath::GetMappedRangeValueClamped(FVector2D(60., 0.), FVector2D(0., .82),
                static_cast<double>(LifeCondition.FindRef(TEXT("glass")))));
    SetLifeHeadlights(bLifeHeadlightsEnabled);
    if (LifeCondition.Contains(TEXT("wheels")) && LifeCondition.Contains(TEXT("suspension")))
    {
        auto* Movement = GetWheeledMovement();
        const float WheelHealth = LifeCondition.FindRef(TEXT("wheels")) / 100.f;
        const float SpringHealth = LifeCondition.FindRef(TEXT("suspension")) / 100.f;
        for (int32 Index = 0; Index < Movement->WheelSetups.Num(); ++Index)
        {
            Movement->SetWheelFrictionMultiplier(Index, FMath::Lerp(.55f, 1.f, WheelHealth));
            Movement->SetSuspensionParams(310.f * FMath::Lerp(.55f, 1.f, SpringHealth),
                .68f, 55.f * FMath::Lerp(.55f, 1.f, SpringHealth), 11.f, 12.f, Index);
        }
    }
}

void AStranciceVehiclePawn::SetLifeHeadlights(bool bEnabled)
{
    bLifeHeadlightsEnabled = bEnabled;
    const int32* SavedHealth = LifeCondition.Find(TEXT("lights"));
    const int32 Health = SavedHealth ? *SavedHealth : 100;
    if (WorkFrontLamp)
        WorkFrontLamp->SetScalarParameterValue(TEXT("WorkLight"), bEnabled && Health >= 40 ? Health * .025f : 0.f);
    if (WorkRearLamp)
        WorkRearLamp->SetScalarParameterValue(TEXT("WorkLight"),
            Health<40 ? 0.f : (bBrakeHeld ? 1.7f : (bEnabled ? .7f : .07f)));
    for (const auto& Light : LifeHeadlights)
    {
        Light->SetVisibility(bEnabled && Health >= 40);
        if (bEnabled && Health >= 40)
            Light->SetIntensity(1100.f * (Health / 100.f));
    }
}

void AStranciceVehiclePawn::UpdateLifeSmoke(float DeltaSeconds)
{
    SmokeTimer -= DeltaSeconds;
    if (SmokeTimer > 0) return;
    SmokeTimer = .15f;
    const auto* Settings = GEngine ? GEngine->GetGameUserSettings() : nullptr;
    const int32 Health = LifeCondition.FindRef(TEXT("engine"));
    const bool bSmoke = Health < 40 && LifeSmokeMesh && LifeSmokeMaterial
        && (!Settings || Settings->GetVisualEffectQuality() > 0);
    if (bSmoke && LifeSmoke.IsEmpty())
    {
        for (int32 Index = 0; Index < 3; ++Index)
        {
            auto* Puff = NewObject<UStaticMeshComponent>(this);
            Puff->SetupAttachment(GetMesh());
            Puff->SetStaticMesh(LifeSmokeMesh);
            Puff->SetMaterial(0, LifeSmokeMaterial);
            Puff->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            Puff->SetCastShadow(false);
            AddInstanceComponent(Puff);
            Puff->RegisterComponent();
            LifeSmoke.Add(Puff);
        }
    }
    for (int32 I = 0; I < LifeSmoke.Num(); ++I)
    {
        auto* Puff = LifeSmoke[I].Get();
        Puff->SetVisibility(bSmoke);
        if (!bSmoke) continue;
        const double Phase = FMath::Fmod(GetWorld()->GetTimeSeconds() * .65 + I / 3., 1.);
        Puff->SetRelativeLocation(FVector(155 - Phase * (50 + GetSpeedKmh()), FMath::Sin(Phase * 5 + I) * 12,
                                         91 + Phase * 134));
        Puff->SetRelativeScale3D(FVector((Health < 15 ? .35 : .20) + Phase * .55));
    }
}

bool AStranciceVehiclePawn::ConfigureWorkVehicle(UStranciceWorkContent* Content, FName Model)
{
    const FStranciceWorkVehicle* Spec = Content ? Content->Vehicles.Find(Model) : nullptr;
    if (!Spec || !Spec->Body || !Spec->Body->GetPhysicsAsset() || !Content->VehicleGlass
        || !Spec->FrontWheel || !Spec->RearWheel || Spec->WheelCenters.Num() != 4)
    {
        return false;
    }
    const auto PreviousContent = WorkContent;
    const FName PreviousModel = WorkModel;
    auto* Movement = GetWheeledMovement();
    const auto PreviousWheels = Movement->WheelSetups;
    Modify();
    Movement->Modify();
    WorkContent = Content;
    WorkModel = Model;
    for (int32 I = 0; I < Movement->WheelSetups.Num(); ++I)
    {
        Movement->WheelSetups[I].WheelClass = I < 2 ? Spec->FrontWheel : Spec->RearWheel;
    }
    if (!SetVisualBody(Spec->Body, Spec->Body->GetPhysicsAsset()))
    {
        WorkContent = PreviousContent;
        WorkModel = PreviousModel;
        Movement->WheelSetups = PreviousWheels;
        Movement->RecreatePhysicsState();
        return false;
    }
    Movement->ChassisWidth = Spec->BodySize.Y;
    Movement->ChassisHeight = Spec->BodySize.Z;
    Movement->CenterOfMassOverride.Z = Spec->BodySize.Z * .35;
    Movement->RecreatePhysicsState();
    ConfigureCabinView(Spec->DriverEye, Content->VehicleGlass);
    EngineAudio->SetSound(Content->Sound(TEXT("Car_Idle")));
    WorkTire->SetSound(Content->Sound(TEXT("Car_Asphalt_Roll")));
    WorkTire->SetVolumeMultiplier(0.f);
    for (int32 Side = 0; Side < LifeHeadlights.Num(); ++Side)
        LifeHeadlights[Side]->SetRelativeLocation(FVector(Spec->BodySize.X * .49,
            Spec->BodySize.Y * (Side == 0 ? -.38 : .38), Spec->BodySize.Z * .43));
    return true;
}

void AStranciceVehiclePawn::PlayWorkCue(FName Cue, float Volume) const
{
    if (WorkContent)
        if (auto* Sound = WorkContent->Sound(Cue))
            UGameplayStatics::PlaySoundAtLocation(this, Sound, GetActorLocation(), Volume);
}

void AStranciceVehiclePawn::PlayWorkDoor(FName Door)
{
    if (!WorkContent)
        return;
    if (Door!=DoorBone)
        DoorAngle=0.f;
    if (DoorHold<=0.f || Door!=DoorBone)
        PlayWorkCue(TEXT("Door_Open"),.36f);
    DoorBone=Door;
    DoorHold=1.25f;
    bDoorClosingCue=true;
}

bool AStranciceVehiclePawn::OpenClosestWorkDoor(const FVector& Position)
{
    if (!WorkContent || GetController() || GetSpeedKmh()>SafeExitMaximumKmh)
        return false;
    const FVector Local=GetActorTransform().InverseTransformPosition(Position);
    if (FMath::Abs(Local.Y)<70. || FMath::Abs(Local.Y)>230. || FMath::Abs(Local.X)>145.)
        return false;
    const bool bFront=Local.X>-24. || WorkModel==TEXT("Jiskra_City");
    const bool bLeft=Local.Y<0.;
    PlayWorkDoor(bFront ? (bLeft ? TEXT("door_fl") : TEXT("door_fr"))
                        : (bLeft ? TEXT("door_rl") : TEXT("door_rr")));
    return true;
}

void AStranciceVehiclePawn::SeatWorkDriver(const AStranciceCharacter* Character)
{
    const auto* Spec = WorkContent ? WorkContent->Vehicles.Find(WorkModel) : nullptr;
    if (!Character || !Spec || !Character->GetMesh()->GetSkeletalMeshAsset())
    {
        WorkDriver->SetHiddenInGame(true);
        WorkDriver->SetSkeletalMeshAsset(nullptr);
        return;
    }
    const double Scale = Character->GetMesh()->GetRelativeScale3D().Z;
    WorkDriver->SetSkeletalMeshAsset(Character->GetMesh()->GetSkeletalMeshAsset());
    WorkDriver->SetRelativeScale3D(FVector(Scale));
    WorkDriver->SetRelativeLocation(Spec->DriverSeat - WorkContent->SeatedPelvis * Scale);
    WorkDriver->SetHiddenInGame(CabinCamera->IsActive());
    if (auto* Sit = WorkContent->Animation(TEXT("Sit")))
        WorkDriver->PlayAnimation(Sit, true);
}
