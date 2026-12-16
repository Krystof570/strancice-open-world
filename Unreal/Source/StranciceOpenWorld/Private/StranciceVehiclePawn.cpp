#include "StranciceVehiclePawn.h"

#include "Camera/CameraComponent.h"
#include "Animation/AnimSequence.h"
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
#include "EngineUtils.h"
#include "GameFramework/SpringArmComponent.h"
#include "GameFramework/GameUserSettings.h"
#include "Life/LifeRules.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "PhysicsEngine/PhysicsAsset.h"
#include "Sound/SoundWave.h"
#include "StranciceVehicleAnimInstance.h"
#include "StranciceCharacter.h"
#include "StranciceLifeDirector.h"
#include "StranciceVehicleWheel.h"
#include "StranciceWorldAudio.h"
#include "TimerManager.h"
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

	FleetDriver = CreateDefaultSubobject<USkeletalMeshComponent>(TEXT("FleetDriver"));
	FleetDriver->SetupAttachment(GetMesh(), ChassisBone);
	FleetDriver->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	FleetDriver->SetHiddenInGame(true);
	FleetDriver->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::OnlyTickPoseWhenRendered;

	EngineAudio = CreateDefaultSubobject<UAudioComponent>(TEXT("EngineLoop"));
	EngineAudio->SetupAttachment(GetMesh());
	EngineAudio->SetRelativeLocation(FVector(144, 0, 65));
	EngineAudio->bAutoActivate = false;
	EngineAudio->SetVolumeMultiplier(0.18f);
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
	if (!HasUsableVehicleSetup())
	{
		UE_LOG(LogTemp, Error, TEXT("%s: vehicle mesh, chassis physics asset or wheel axes are invalid. Run the vehicle import and check the map."), *GetName());
		return;
	}
	InitialParkedPose = GetActorTransform();
	LipaModel.Title = TEXT("Lípa 1.6");
	LipaModel.Body = GetMesh()->GetSkeletalMeshAsset();
	LipaModel.Physics = GetMesh()->GetPhysicsAsset();
	LipaModel.FrontWheel = GetWheeledMovement()->WheelSetups[0].WheelClass.Get();
	LipaModel.RearWheel = GetWheeledMovement()->WheelSetups[2].WheelClass.Get();
	LipaModel.WheelCenters.Append(WheelCenters, UE_ARRAY_COUNT(WheelCenters));
	LipaModel.DriverEye = CabinCamera->GetRelativeLocation();
	LipaIdleLoop = Cast<USoundWave>(LayerAudio[0]->Sound);
	LipaAsphaltLoop = Cast<USoundWave>(LayerAudio[5]->Sound);
	for (TActorIterator<AStranciceWorldAudio> It(GetWorld()); It; ++It)
	{
		WorldAudio = *It;
		break;
	}
	GetWheeledMovement()->SetParked(GetController() == nullptr);
	FString Requested;
	const TCHAR* CommandLine = FCommandLine::Get();
	if (FParse::Param(CommandLine, TEXT("NoLife"))
		&& FParse::Value(CommandLine, TEXT("WorkCar="), Requested))
		SelectFleetModel(FName(*Requested));
}

void AStranciceVehiclePawn::PossessedBy(AController* NewController)
{
	Super::PossessedBy(NewController);
	GetWheeledMovement()->SetParked(false);
	if (auto* Audio = WorldAudio.Get()) Audio->PlayCue(TEXT("Car_Start"), GetActorLocation(), .44f);
	if (LayerAudio[0]->Sound)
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
	SeatFleetDriver(nullptr);
	GetWheeledMovement()->SetParked(true);
	EngineAudio->Stop();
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

bool AStranciceVehiclePawn::RegisterFleetModel(FName Id, const FString& Title, USkeletalMesh* Body,
	TSubclassOf<UChaosVehicleWheel> FrontWheel, TSubclassOf<UChaosVehicleWheel> RearWheel,
	const TArray<FVector>& Centers, FVector Bounds, FVector Eye, FVector Seat, FVector Pelvis)
{
	if (Id.IsNone() || Id == TEXT("Lipa_16") || Title.IsEmpty() || !Body || !Body->GetPhysicsAsset()
		|| !FrontWheel || !RearWheel || Centers.Num() != UE_ARRAY_COUNT(WheelBones)
		|| Bounds.GetMin() <= 0. || Bounds.ContainsNaN() || Eye.ContainsNaN()
		|| Seat.ContainsNaN() || Pelvis.ContainsNaN())
		return false;
	for (int32 Index = 0; Index < Centers.Num(); ++Index)
	{
		const int32 Bone = Body->GetRefSkeleton().FindBoneIndex(WheelBones[Index]);
		if (Bone == INDEX_NONE || !Body->GetComposedRefPoseMatrix(Bone).GetOrigin().Equals(Centers[Index], 1.0))
			return false;
	}
	const FMatrix Chassis = Body->GetComposedRefPoseMatrix(ChassisBone);
	if (!Chassis.GetOrigin().IsNearlyZero(1.0) || !Chassis.GetScaledAxis(EAxis::X).Equals(FVector::ForwardVector, .01)
		|| !Chassis.GetScaledAxis(EAxis::Y).Equals(FVector::RightVector, .01)
		|| !Chassis.GetScaledAxis(EAxis::Z).Equals(FVector::UpVector, .01))
		return false;
	Modify();
	auto& Model = FleetModels.FindOrAdd(Id);
	Model.Title = Title;
	Model.Body = Body;
	Model.Physics = Body->GetPhysicsAsset();
	Model.FrontWheel = FrontWheel.Get();
	Model.RearWheel = RearWheel.Get();
	Model.WheelCenters = Centers;
	Model.Dimensions = Bounds;
	Model.DriverEye = Eye;
	Model.DriverSeat = Seat;
	Model.SeatedPelvis = Pelvis;
	return true;
}

FString AStranciceVehiclePawn::GetFleetTitle() const
{
	const auto* Model = FleetModels.Find(FleetModel);
	return Model ? Model->Title : TEXT("Lípa 1.6");
}

bool AStranciceVehiclePawn::SelectFleetModel(FName Id)
{
	if (Id == FleetModel) return true;
	const auto* Model = Id == TEXT("Lipa_16") ? &LipaModel : FleetModels.Find(Id);
	if (!Model || GetController() || GetSpeedKmh() > SafeExitMaximumKmh)
		return false;
	auto* Body = Model->Body.LoadSynchronous();
	auto* Physics = Model->Physics.LoadSynchronous();
	auto* FrontWheel = Model->FrontWheel.LoadSynchronous();
	auto* RearWheel = Model->RearWheel.LoadSynchronous();
	if (!Body || !Physics || !FrontWheel || !RearWheel)
		return false;

	auto* Mesh = GetMesh();
	auto* Movement = GetWheeledMovement();
	const int32 PreviousMaterials = Mesh->GetNumMaterials();
	for (int32 Index = 0; Index < PreviousMaterials; ++Index)
		Mesh->SetMaterial(Index, nullptr);
	Mesh->SetSkeletalMeshAsset(Body);
	Mesh->SetPhysicsAsset(Physics, true);
	LifeGlass = nullptr;
	FleetModel = Id;
	DoorOpenedAt.Reset();
	Dimensions = Model->Dimensions;
	TArray<AActor*> Attached;
	GetAttachedActors(Attached);
	for (AActor* Part : Attached)
		if (Part && Part->ActorHasTag(TEXT("LipaCabin")))
			Part->SetActorHiddenInGame(Id != TEXT("Lipa_16"));
	Movement->ChassisWidth = Dimensions.Y;
	Movement->ChassisHeight = Dimensions.Z;
	Movement->CenterOfMassOverride.Z = Dimensions.Z * .35;
	for (int32 Index = 0; Index < Movement->WheelSetups.Num(); ++Index)
		Movement->WheelSetups[Index].WheelClass = Index < 2 ? FrontWheel : RearWheel;
	Movement->RecreatePhysicsState();
	Movement->SetParked(true);
	if (CabinGlass) ConfigureCabinView(Model->DriverEye, CabinGlass);
	FleetFrontLights = nullptr;
	FleetRearLights = nullptr;
	bFleetBraking = false;
	if (Id != TEXT("Lipa_16"))
	{
		const int32 Front = Mesh->GetMaterialIndex(TEXT("Headlight"));
		const int32 Rear = Mesh->GetMaterialIndex(TEXT("Taillight"));
		if (Front != INDEX_NONE) FleetFrontLights = Mesh->CreateDynamicMaterialInstance(Front);
		if (Rear != INDEX_NONE) FleetRearLights = Mesh->CreateDynamicMaterialInstance(Rear);
	}
	if (const auto* Audio = WorldAudio.Get())
	{
		if (auto* Loop = Id == TEXT("Lipa_16") ? LipaIdleLoop.Get() : Audio->FindCue(TEXT("Car_Idle")))
			LayerAudio[0]->SetSound(Loop);
		if (auto* Loop = Id == TEXT("Lipa_16") ? LipaAsphaltLoop.Get() : Audio->FindCue(TEXT("Car_Asphalt_Roll")))
			LayerAudio[5]->SetSound(Loop);
	}
	LifeCondition.Reset();
	ConfigureLifeDamage(LifeRepairPrices);
	ApplyLifeVisuals();

	for (int32 Index = 0; Index < LifeHeadlights.Num(); ++Index)
	{
		const double Side = Index == 0 ? -1 : 1;
		LifeHeadlights[Index]->SetRelativeLocation(
			FVector(Dimensions.X * .49, Side * Dimensions.Y * .35, Dimensions.Z * .37));
	}
	return true;
}

void AStranciceVehiclePawn::SeatFleetDriver(const AStranciceCharacter* Character)
{
	const auto* Model = FleetModels.Find(FleetModel);
	auto* Sequence = Character ? Character->ResidentAnimation(TEXT("Sit")) : nullptr;
	if (!Character || !Model || !Sequence || !Character->GetMesh()->GetSkeletalMeshAsset())
	{
		FleetDriver->SetHiddenInGame(true);
		FleetDriver->SetSkeletalMeshAsset(nullptr);
		return;
	}
	const double Scale = Character->GetMesh()->GetRelativeScale3D().Z;
	FleetDriver->SetSkeletalMeshAsset(Character->GetMesh()->GetSkeletalMeshAsset());
	FleetDriver->SetRelativeScale3D(FVector(Scale));
	FleetDriver->SetRelativeLocation(Model->DriverSeat - Model->SeatedPelvis * Scale);
	FleetDriver->SetHiddenInGame(CabinCamera->IsActive());
	FleetDriver->PlayAnimation(Sequence, true);
}

bool AStranciceVehiclePawn::HasFleetClearance(FName Id) const
{
	const auto* Model = Id == TEXT("Lipa_16") ? &LipaModel : FleetModels.Find(Id);
	if (!Model || !GetWorld()) return false;
	const FVector Extents = Model->Dimensions * .5;
	const FVector Center = GetActorLocation() + FVector(0, 0, Extents.Z + 16.);
	const FCollisionQueryParams Query(SCENE_QUERY_STAT(StranciceFleetClearance), false, this);
	return !GetWorld()->OverlapBlockingTestByChannel(Center, GetActorQuat(), ECC_Pawn,
		FCollisionShape::MakeBox(Extents), Query);
}

void AStranciceVehiclePawn::PlayDriverDoor()
{
	PlayDoor(TEXT("door_fl"));
}

FName AStranciceVehiclePawn::NearbyDoor(const FVector& Position) const
{
	if (GetController() || GetSpeedKmh() > SafeExitMaximumKmh) return NAME_None;
	double Nearest = FMath::Square(155.);
	FName Result;
	for (const FName Door : {FName(TEXT("door_fl")), FName(TEXT("door_fr")),
			FName(TEXT("door_rl")), FName(TEXT("door_rr"))})
	{
		const int32 Index = GetMesh()->GetBoneIndex(Door);
		if (Index == INDEX_NONE) continue;
		const double Distance = FVector::DistSquared(Position, GetMesh()->GetBoneLocation(Door));
		if (Distance < Nearest)
		{
			Nearest = Distance;
			Result = Door;
		}
	}
	return Result;
}

void AStranciceVehiclePawn::PlayDoor(FName Door)
{
	DoorOpenedAt.Add(Door, GetWorld()->GetTimeSeconds());
	if (auto* Audio = WorldAudio.Get())
	{
		const FVector Position = GetMesh()->GetBoneIndex(Door) == INDEX_NONE
			? GetActorLocation() : GetMesh()->GetBoneLocation(Door);
		Audio->PlayCue(TEXT("Door_Open"), Position, .5f);
		FTimerHandle CloseCue;
		GetWorldTimerManager().SetTimer(CloseCue, FTimerDelegate::CreateWeakLambda(this, [this, Position]()
		{
			if (auto* Sound = WorldAudio.Get()) Sound->PlayCue(TEXT("Door_Close"), Position, .45f);
		}), 1.1f, false);
	}
}

float AStranciceVehiclePawn::DoorAngle(FName Door) const
{
	const double* Opened = DoorOpenedAt.Find(Door);
	if (!Opened || !GetWorld()) return 0.f;
	const double Time = (GetWorld()->GetTimeSeconds() - *Opened) / 1.2;
	const float Direction = Door == TEXT("door_fl") || Door == TEXT("door_rl") ? -1.f : 1.f;
	return Time >= 0. && Time < 1. ? Direction * 66.f * FMath::Sin(UE_PI * Time) : 0.f;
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
	const bool bBrake = Throttle < -.15f || bHandbrake;
	if (bBrake != bFleetBraking)
	{
		bFleetBraking = bBrake;
		if (FleetRearLights) SetLifeHeadlights(bLifeHeadlightsEnabled);
	}
	if (auto* Audio = WorldAudio.Get(); Audio && GetController() && NextDriveCue < GetWorld()->GetTimeSeconds())
	{
		FName Cue;
		if (Throttle > .7f && PreviousThrottle <= .7f) Cue = TEXT("Car_Acceleration");
		else if (Throttle < -.6f && PreviousThrottle >= -.6f && GetSpeedKmh() > 26.f) Cue = TEXT("Car_Brake");
		if (!Cue.IsNone())
		{
			Audio->PlayCue(Cue, GetActorLocation(), .32f);
			NextDriveCue = GetWorld()->GetTimeSeconds() + 4.;
		}
	}
	PreviousThrottle = Throttle;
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
		FleetDriver->SetHiddenInGame(bShowCabin || !FleetDriver->GetSkeletalMeshAsset());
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
	CabinGlass = Glass;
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
		const auto* Model = FleetModels.Find(FleetModel);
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
	const double SideDistance = Dimensions.Y * .5 + 26.0 + CapsuleRadius;
	const double EndDistance = Dimensions.X * .5 + 28.5 + CapsuleRadius;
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
    if (&LifeRepairPrices != &Prices) LifeRepairPrices = Prices;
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

int32 AStranciceVehiclePawn::GetAverageLifeCondition() const
{
    const TCHAR* CoreParts[] = {TEXT("engine"), TEXT("brakes"), TEXT("wheels"), TEXT("suspension"), TEXT("lights"), TEXT("glass")};
    int32 Sum = 0;
    int32 Count = 0;
    for (const TCHAR* Part : CoreParts)
    {
        if (const int32* Value = LifeCondition.Find(Part))
        {
            Sum += *Value;
            ++Count;
        }
    }
    return Count > 0 ? Sum / Count : 100;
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
    if (auto* Audio = WorldAudio.Get())
        Audio->PlayCue(Loss >= 42 ? TEXT("Body_Impact_Hard") : TEXT("Body_Impact_Soft"), Hit.ImpactPoint, .68f);
    const FVector Local = GetActorTransform().InverseTransformPosition(Hit.ImpactPoint)
        * FVector(415, 176, 145) / Dimensions;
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
    if (Local.Z > 128.)
    {
        Damage(TEXT("roof"), 1.0);
        Damage(TEXT("glass"), .35);
        Morph(TEXT("dmg_roof"));
    }
    else if (FMath::Abs(Local.Y) > 65. && FMath::Abs(Local.X) < 196.)
    {
        const FString Side = Local.Y < 0. ? TEXT("l") : TEXT("r");
        const FString Axle = Local.X >= 0. ? TEXT("f") : TEXT("r");
        const bool bWheelArea = FMath::Abs(Local.X) > 102.;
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
    if (GetWorld())
    {
        for (TActorIterator<AStranciceLifeDirector> It(GetWorld()); It; ++It)
        {
            It->RecordCollision(*this, DeltaKmh, Hit.ImpactPoint, Other);
            break;
        }
    }
}

void AStranciceVehiclePawn::ApplyLifeVisuals()
{
    for (const auto& Pair : LifeCondition)
        if (Pair.Key.StartsWith(TEXT("dmg_")))
            GetMesh()->SetMorphTarget(FName(*Pair.Key), (100.f - Pair.Value) / 100.f);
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
    const int32 Health = LifeCondition.FindRef(TEXT("lights"));
    const float Power = Health >= 40 ? Health / 100.f : 0.f;
    if (FleetFrontLights) FleetFrontLights->SetScalarParameterValue(TEXT("WorkLight"), bEnabled ? 2.f * Power : 0.f);
    if (FleetRearLights) FleetRearLights->SetScalarParameterValue(TEXT("WorkLight"),
        Power * (bFleetBraking ? 3.f : bEnabled ? .65f : 0.f));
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
