#include "StrancicePlayerController.h"

#include "Engine/LocalPlayer.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "InputAction.h"
#include "InputMappingContext.h"
#include "InputModifiers.h"
#include "StranciceCharacter.h"
#include "StranciceGameUserSettings.h"

void AStrancicePlayerController::SetupInputComponent()
{
	Super::SetupInputComponent();
	UEnhancedInputComponent* Input = Cast<UEnhancedInputComponent>(InputComponent);
	if (!ensureMsgf(Input, TEXT("Strancice requires EnhancedInputComponent in DefaultInput.ini")))
	{
		return;
	}

	Mapping = NewObject<UInputMappingContext>(this, TEXT("StranciceKeyboardAndMouse"));
	MoveAction = NewObject<UInputAction>(this, TEXT("StranciceMove"));
	MoveAction->ValueType = EInputActionValueType::Axis2D;
	MoveAction->AccumulationBehavior = EInputActionAccumulationBehavior::Cumulative;
	LookAction = NewObject<UInputAction>(this, TEXT("StranciceLook"));
	LookAction->ValueType = EInputActionValueType::Axis2D;
	Input->BindAction(MoveAction, ETriggerEvent::Triggered, this, &AStrancicePlayerController::Move);
	Input->BindAction(MoveAction, ETriggerEvent::Completed, this, &AStrancicePlayerController::StopMoving);
	Input->BindAction(MoveAction, ETriggerEvent::Canceled, this, &AStrancicePlayerController::StopMoving);
	Input->BindAction(LookAction, ETriggerEvent::Triggered, this, &AStrancicePlayerController::Look);

	const auto BindButton = [this, Input](FName Id, void (AStrancicePlayerController::*Pressed)(),
		void (AStrancicePlayerController::*Released)() = nullptr)
	{
		UInputAction* Action = NewObject<UInputAction>(this, Id);
		ButtonActions.Add(Id, Action);
		Input->BindAction(Action, ETriggerEvent::Started, this, Pressed);
		if (Released)
		{
			Input->BindAction(Action, ETriggerEvent::Completed, this, Released);
			Input->BindAction(Action, ETriggerEvent::Canceled, this, Released);
		}
	};
	BindButton(TEXT("Sprint"), &AStrancicePlayerController::BeginSprint, &AStrancicePlayerController::EndSprint);
	BindButton(TEXT("Walk"), &AStrancicePlayerController::ToggleWalk);
	BindButton(TEXT("Jump"), &AStrancicePlayerController::BeginJump, &AStrancicePlayerController::EndJump);
	BindButton(TEXT("Interact"), &AStrancicePlayerController::Interact);
	BindButton(TEXT("Vehicle"), &AStrancicePlayerController::ToggleVehicle);
	BindButton(TEXT("Camera"), &AStrancicePlayerController::ToggleView);
	BindButton(TEXT("Map"), &AStrancicePlayerController::ToggleMap);
	BindButton(TEXT("Phone"), &AStrancicePlayerController::OpenLifePhone);
	BindButton(TEXT("Pause"), &AStrancicePlayerController::PauseGame);

	RebuildMappings();
}

void AStrancicePlayerController::RebuildMappings()
{
	UEnhancedInputLocalPlayerSubsystem* Subsystem =
		ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(GetLocalPlayer());
	if (!Mapping || !Subsystem)
	{
		return;
	}

	Subsystem->RemoveMappingContext(Mapping);
	Mapping->UnmapAll();
	const auto MapDirection = [this](const FName Id, bool bAlongY, bool bNegate)
	{
		FEnhancedActionKeyMapping& Entry = Mapping->MapKey(MoveAction, KeyFor(Id));
		if (bNegate)
		{
			Entry.Modifiers.Add(NewObject<UInputModifierNegate>(Mapping));
		}
		if (bAlongY)
		{
			UInputModifierSwizzleAxis* Swizzle = NewObject<UInputModifierSwizzleAxis>(Mapping);
			Swizzle->Order = EInputAxisSwizzle::YXZ;
			Entry.Modifiers.Add(Swizzle);
		}
	};
	MapDirection(TEXT("Forward"), true, false);
	MapDirection(TEXT("Backward"), true, true);
	MapDirection(TEXT("Left"), false, true);
	MapDirection(TEXT("Right"), false, false);
	Mapping->MapKey(LookAction, EKeys::Mouse2D);
	for (const TPair<FName, TObjectPtr<UInputAction>>& Entry : ButtonActions)
	{
		Mapping->MapKey(Entry.Value, KeyFor(Entry.Key));
	}
	FModifyContextOptions Options;
	Options.bIgnoreAllPressedKeysUntilRelease = true;
	Subsystem->AddMappingContext(Mapping, 0, Options);
}

void AStrancicePlayerController::Move(const FInputActionValue& Value)
{
	if (Screen != EStranciceScreen::None)
	{
		return;
	}
	const FVector2D Direction = Value.Get<FVector2D>();
	if (Driving.IsValid())
	{
		VehicleAxes = Direction;
		SendDriveInput();
	}
	else if (AStranciceCharacter* Character = Cast<AStranciceCharacter>(GetPawn()))
	{
		Character->Move(Direction.SizeSquared() > 1.0 ? Direction.GetSafeNormal() : Direction);
	}
}

void AStrancicePlayerController::StopMoving()
{
	VehicleAxes = FVector2D::ZeroVector;
	SendDriveInput();
	if (auto* Character = Cast<AStranciceCharacter>(GetPawn()); Character && Character->IsRidingBicycle())
		Character->Move(FVector2D::ZeroVector);
}

void AStrancicePlayerController::Look(const FInputActionValue& Value)
{
	if (Screen == EStranciceScreen::None)
	{
		const FVector2D Axis = Value.Get<FVector2D>();
		AddYawInput(Axis.X * 0.65f);
		AddPitchInput(Axis.Y * 0.65f);
	}
}

void AStrancicePlayerController::BeginSprint()
{
	if (AStranciceCharacter* Character = Cast<AStranciceCharacter>(GetPawn()))
	{
		Character->SetSprinting(true);
	}
}

void AStrancicePlayerController::EndSprint()
{
	if (AStranciceCharacter* Character = Cast<AStranciceCharacter>(GetPawn()))
	{
		Character->SetSprinting(false);
	}
}

void AStrancicePlayerController::ToggleWalk()
{
	if (AStranciceCharacter* Character = Cast<AStranciceCharacter>(GetPawn()))
	{
		Character->ToggleWalk();
	}
}

void AStrancicePlayerController::BeginJump()
{
	if (AStranciceCharacter* Character = Cast<AStranciceCharacter>(GetPawn()))
	{
		if (Character->IsRidingBicycle()) Character->Move(FVector2D(0, -1));
		else Character->Jump();
	}
	else if (Driving.IsValid())
	{
		bVehicleHandbrake = true;
		SendDriveInput();
	}
}

void AStrancicePlayerController::EndJump()
{
	if (AStranciceCharacter* Character = Cast<AStranciceCharacter>(GetPawn()))
	{
		Character->StopJumping();
	}
	bVehicleHandbrake = false;
	SendDriveInput();
}
