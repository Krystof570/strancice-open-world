#include "StranciceCharacter.h"

#include "Animation/AnimSequence.h"
#include "Animation/AnimSingleNodeInstance.h"
#include "StranciceWorkContent.h"

#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "StrancicePlayerVisual.h"
#include "Engine/StaticMesh.h"
#include "EngineUtils.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/Controller.h"
#include "GameFramework/SpringArmComponent.h"
#include "UObject/ConstructorHelpers.h"
#include "StranciceWorldAudio.h"

namespace
{
constexpr float WalkSpeed = 195.0f;
constexpr float RunSpeed = 420.0f;
constexpr float SprintSpeed = 620.0f;
}

AStranciceCharacter::AStranciceCharacter()
{
	PrimaryActorTick.bCanEverTick = true;
	GetCapsuleComponent()->InitCapsuleSize(34.0f, 89.0f);
	bUseControllerRotationYaw = false;

	UCharacterMovementComponent* Movement = GetCharacterMovement();
	Movement->bOrientRotationToMovement = true;
	Movement->RotationRate = FRotator(0.0f, 500.0f, 0.0f);
	Movement->MaxAcceleration = 1850.0f;
	Movement->GroundFriction = 7.0f;
	Movement->BrakingDecelerationWalking = 1500.0f;
	Movement->JumpZVelocity = 410.0f;
	Movement->AirControl = 0.26f;
	Movement->MaxStepHeight = 42.0f;
	Movement->SetWalkableFloorAngle(46.0f);
	UpdateDesiredSpeed();

	CameraArm = CreateDefaultSubobject<USpringArmComponent>(TEXT("ThirdPersonArm"));
	CameraArm->SetupAttachment(GetRootComponent());
	CameraArm->SetRelativeLocation(FVector(0, 0, 42));
	CameraArm->SocketOffset = FVector(0, 34, 20);
	CameraArm->TargetArmLength = 335.0f;
	CameraArm->ProbeSize = 14.0f;
	CameraArm->ProbeChannel = ECC_Camera;
	CameraArm->bDoCollisionTest = true;
	CameraArm->bUsePawnControlRotation = true;

	ThirdPersonCamera = CreateDefaultSubobject<UCameraComponent>(TEXT("ThirdPersonCamera"));
	ThirdPersonCamera->SetupAttachment(CameraArm, USpringArmComponent::SocketName);
	ThirdPersonCamera->bAutoActivate = true;

	FirstPersonCamera = CreateDefaultSubobject<UCameraComponent>(TEXT("FirstPersonCamera"));
	FirstPersonCamera->SetupAttachment(GetRootComponent());
	FirstPersonCamera->SetRelativeLocation(FVector(0, 0, 65));
	FirstPersonCamera->bUsePawnControlRotation = true;
	FirstPersonCamera->bAutoActivate = false;

	// Articulated fallback for a checkout that has no licensed character mesh yet.
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Sphere(TEXT("/Engine/BasicShapes/Sphere.Sphere"));
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Cylinder(TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
	const auto AddPart = [this](const FName Name, UStaticMesh* Mesh, USceneComponent* Parent,
		const FVector& Location, const FVector& Scale)
	{
		UStaticMeshComponent* Part = CreateDefaultSubobject<UStaticMeshComponent>(Name);
		Part->SetupAttachment(Parent);
		Part->SetRelativeLocation(Location);
		Part->SetRelativeScale3D(Scale);
		Part->SetStaticMesh(Mesh);
		Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		VisibleParts.Add(Part);
	};
	AddPart(TEXT("Torso"), Sphere.Object, GetRootComponent(), FVector(0, 0, 33), FVector(0.26, 0.44, 0.57));
	AddPart(TEXT("Head"), Sphere.Object, GetRootComponent(), FVector(0, 0, 67), FVector(0.21, 0.21, 0.24));
	for (int32 Side = 0; Side < 2; ++Side)
	{
		const float Sign = Side == 0 ? -1.0f : 1.0f;
		USceneComponent* Arm = CreateDefaultSubobject<USceneComponent>(Side == 0 ? TEXT("LeftShoulder") : TEXT("RightShoulder"));
		Arm->SetupAttachment(GetRootComponent());
		Arm->SetRelativeLocation(FVector(0, Sign * 25, 45));
		Arms.Add(Arm);
		AddPart(Side == 0 ? TEXT("LeftArm") : TEXT("RightArm"), Cylinder.Object, Arm,
			FVector(0, 0, -26), FVector(0.12, 0.13, 0.56));
		USceneComponent* Leg = CreateDefaultSubobject<USceneComponent>(Side == 0 ? TEXT("LeftHip") : TEXT("RightHip"));
		Leg->SetupAttachment(GetRootComponent());
		Leg->SetRelativeLocation(FVector(0, Sign * 11, 6));
		Legs.Add(Leg);
		AddPart(Side == 0 ? TEXT("LeftLeg") : TEXT("RightLeg"), Cylinder.Object, Leg,
			FVector(0, 0, -44), FVector(0.17, 0.15, 0.87));
		AddPart(Side == 0 ? TEXT("LeftFoot") : TEXT("RightFoot"), Sphere.Object, Leg,
			FVector(7, 0, -87), FVector(0.27, 0.16, 0.12));
	}
}

void AStranciceCharacter::BeginPlay()
{
	Super::BeginPlay();
	for (TActorIterator<AStrancicePlayerVisual> It(GetWorld()); It; ++It)
	{
        if (It->WorkContent)
        {
            WorkContent = It->WorkContent;
            SetWorkResident(false);
            break;
        }
		if (It->Body && It->RetargetedAnimation)
		{
			GetMesh()->SetSkeletalMeshAsset(It->Body);
			GetMesh()->SetAnimInstanceClass(It->RetargetedAnimation);
			GetMesh()->SetRelativeLocation(FVector(0, 0, -GetCapsuleComponent()->GetUnscaledCapsuleHalfHeight()));
			GetMesh()->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			break;
		}
	}
	SetFirstPerson(bFirstPerson);
	PreviousFootLocation = GetActorLocation();
	for (TActorIterator<AStranciceWorldAudio> It(GetWorld()); It; ++It)
	{
		WorldAudio = *It;
		break;
	}
}

void AStranciceCharacter::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	const float Speed = GetVelocity().Size2D();
	const bool bOnGround = GetCharacterMovement()->IsMovingOnGround();
	UpdateFootsteps(Speed, bOnGround);
    if (WorkContent && GetMesh()->GetSkeletalMeshAsset())
    {
        UpdateWorkAnimation(DeltaSeconds,Speed);
        return;
    }
	const float Weight = FMath::Clamp(Speed / RunSpeed, 0.0f, 1.0f);
	StepPhase = FMath::Fmod(StepPhase + DeltaSeconds * FMath::Lerp(6.0f, 13.0f, Weight), 2.0f * UE_PI);
	const float Swing = bOnGround ? FMath::Sin(StepPhase) * 32.0f * Weight : 13.0f;
	for (int32 Side = 0; Side < 2; ++Side)
	{
		const float Sign = Side == 0 ? -1.0f : 1.0f;
		Arms[Side]->SetRelativeRotation(FRotator(Swing * Sign * 0.7f, 0, Sign * 7.0f));
		Legs[Side]->SetRelativeRotation(FRotator(-Swing * Sign, 0, 0));
	}
}

void AStranciceCharacter::UpdateFootsteps(float Speed, bool bOnGround)
{
	const FVector Here = GetActorLocation();
	const double Distance = FVector::Dist2D(Here, PreviousFootLocation);
	PreviousFootLocation = Here;
	AStranciceWorldAudio* Audio = WorldAudio.Get();
	const FFindFloorResult& Floor = GetCharacterMovement()->CurrentFloor;
	if (!Audio || !IsLocallyControlled() || !bOnGround || Speed < 55.0f || Distance > 130.0
		|| !Floor.IsWalkableFloor())
	{
		FootDistanceCm = 0.0f;
		return;
	}

	FootDistanceCm += static_cast<float>(Distance);
	const float Stride = FMath::GetMappedRangeValueClamped(FVector2D(150, 620), FVector2D(65, 155), Speed);
	if (FootDistanceCm >= Stride)
	{
		FootDistanceCm -= Stride;
		Audio->PlayFootstep(Floor.HitResult, Speed);
	}
}

void AStranciceCharacter::Move(const FVector2D& Direction)
{
	if (!Controller)
	{
		return;
	}
	const FRotator Yaw(0, Controller->GetControlRotation().Yaw, 0);
	const FRotationMatrix Axes(Yaw);
	AddMovementInput(Axes.GetUnitAxis(EAxis::X), Direction.Y);
	AddMovementInput(Axes.GetUnitAxis(EAxis::Y), Direction.X);
}

void AStranciceCharacter::SetSprinting(bool bInSprinting)
{
	bSprinting = bInSprinting;
	UpdateDesiredSpeed();
}

void AStranciceCharacter::ToggleWalk()
{
	bWalking = !bWalking;
	UpdateDesiredSpeed();
}

void AStranciceCharacter::UpdateDesiredSpeed()
{
	GetCharacterMovement()->MaxWalkSpeed = bSprinting ? SprintSpeed : (bWalking ? WalkSpeed : RunSpeed);
}

void AStranciceCharacter::ToggleView()
{
	SetFirstPerson(!bFirstPerson);
}

void AStranciceCharacter::SetFirstPerson(bool bEnabled)
{
	bFirstPerson = bEnabled;
	FirstPersonCamera->SetActive(bEnabled);
	ThirdPersonCamera->SetActive(!bEnabled);
	bUseControllerRotationYaw = bEnabled;
	GetCharacterMovement()->bOrientRotationToMovement = !bEnabled;
	for (UStaticMeshComponent* Part : VisibleParts)
	{
		Part->SetVisibility(!bEnabled && !GetMesh()->GetSkeletalMeshAsset());
	}
	GetMesh()->SetVisibility(!bEnabled);
}

void AStranciceCharacter::SetSeated(bool bSeated)
{
	SetActorHiddenInGame(bSeated);
	SetActorEnableCollision(!bSeated);
	SetActorTickEnabled(!bSeated);
	if (bSeated)
	{
		StopJumping();
		SetSprinting(false);
		GetCharacterMovement()->StopMovementImmediately();
		GetCharacterMovement()->DisableMovement();
	}
	else
	{
		GetCharacterMovement()->SetMovementMode(MOVE_Falling);
	}
}

void AStranciceCharacter::SetWorkResident(bool bStudent)
{
    if (!WorkContent)
        return;
    const FName Id = bStudent ? TEXT("Student_15") : TEXT("Player_30");
    if (USkeletalMesh* Body = WorkContent->Residents.FindRef(Id))
    {
        GetMesh()->SetSkeletalMeshAsset(Body);
        GetMesh()->SetRelativeLocation(FVector(0,0,-GetCapsuleComponent()->GetUnscaledCapsuleHalfHeight()));
        GetMesh()->SetRelativeRotation(FRotator::ZeroRotator);
        GetMesh()->SetRelativeScale3D(FVector(WorkContent->ResidentScales.FindRef(Id)));
        GetMesh()->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        CurrentWorkClip = NAME_None;
        WorkActionRemaining = 0.f;
        bWorkPhone = false;
        SelectWorkClip(TEXT("Idle"),true);
        SetFirstPerson(bFirstPerson);
    }
}

void AStranciceCharacter::SelectWorkClip(FName Name, bool bLoop)
{
    if (WorkContent)
    {
        if (auto* Clip = WorkContent->Animation(Name))
        {
            GetMesh()->PlayAnimation(Clip,bLoop);
            CurrentWorkClip = Name;
        }
    }
}

float AStranciceCharacter::PlayWorkAction(FName Name)
{
    const auto* Clip = WorkContent ? WorkContent->Animation(Name) : nullptr;
    if (!Clip)
        return 0.f;
    SelectWorkClip(Name,false);
    WorkActionRemaining = Clip->GetPlayLength();
    return WorkActionRemaining;
}

void AStranciceCharacter::SetWorkPhone(bool bOpen)
{
    if (!WorkContent || bWorkPhone == bOpen)
        return;
    bWorkPhone = bOpen;
    WorkActionRemaining = 0.f;
    SelectWorkClip(bOpen ? TEXT("Phone") : TEXT("Idle"),true);
    if (bOpen)
        if (auto* Player = GetMesh()->GetSingleNodeInstance())
            Player->SetPosition(.28f,false);
}

void AStranciceCharacter::UpdateWorkAnimation(float DeltaTime, float Speed)
{
    WorkActionRemaining = FMath::Max(0.f,WorkActionRemaining-DeltaTime);
    if (bWorkPhone || WorkActionRemaining>0.)
        return;
    const FName Wanted = Speed>260.f ? TEXT("Run") : Speed>20.f ? TEXT("Walk") : TEXT("Idle");
    if (Wanted != CurrentWorkClip)
        SelectWorkClip(Wanted,true);
    if (auto* Player=GetMesh()->GetSingleNodeInstance())
    {
        const float Rate = Speed>260.f ? Speed/450.f : Speed>20.f ? Speed/155.f : 1.f;
        Player->SetPlayRate(FMath::Clamp(Rate,.60f,1.5f));
    }
}
