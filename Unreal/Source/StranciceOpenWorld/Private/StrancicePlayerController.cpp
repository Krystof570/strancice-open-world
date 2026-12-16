#include "StrancicePlayerController.h"

#include "AudioDevice.h"
#include "Components/CapsuleComponent.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/LocalPlayer.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "EnhancedInputSubsystems.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/GameModeBase.h"
#include "Kismet/KismetSystemLibrary.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "StranciceCharacter.h"
#include "StranciceGameUserSettings.h"
#include "StranciceInformationPoint.h"
#include "StranciceLifeDirector.h"
#include "StranciceMenu.h"
#include "StranciceVehiclePawn.h"
#include "StranciceBicycle.h"
#include "StranciceTransitPreview.h"
#include "TimerManager.h"

namespace
{
constexpr double StranciceRecoveryDepth = -10000.0;
constexpr double StranciceVehicleReach = 425.0;
constexpr double StranciceInformationReach = 600.0;
constexpr float StranciceEntrySpeedKmh = 4.0f;

template<typename T>
T* FindVisibleActor(const APawn& From, double Reach)
{
	const FVector Eyes = From.GetPawnViewLocation();
	T* Nearest = nullptr;
	double BestSquared = FMath::Square(Reach);
	FCollisionQueryParams Query(SCENE_QUERY_STAT(StranciceInteract), false, &From);
	for (TActorIterator<T> It(From.GetWorld()); It; ++It)
	{
		T* Actor = *It;
		const FVector Location = Actor->GetActorLocation();
		const double DistSquared = FVector::DistSquared(From.GetActorLocation(), Location);
		if (DistSquared >= BestSquared)
		{
			continue;
		}
		FHitResult Hit;
		if (From.GetWorld()->LineTraceSingleByChannel(Hit, Eyes, Location + FVector(0, 0, 55),
			ECC_Visibility, Query) && Hit.GetActor() != Actor)
		{
			continue;
		}
		Nearest = Actor;
		BestSquared = DistSquared;
	}
	return Nearest;
}
}

void AStrancicePlayerController::BeginPlay()
{
	Super::BeginPlay();
	if (IsLocalController())
	{
		if (GetWorld()->GetMapName().EndsWith(TEXT("L_Strancice_CompleteWorld"))
			&& !FParse::Param(FCommandLine::Get(), TEXT("NoLife")))
			LifeDirector = GetWorld()->SpawnActor<AStranciceLifeDirector>();
		if (UStranciceGameUserSettings* Settings = GetStranciceSettings())
		{
			if (FParse::Param(FCommandLine::Get(), TEXT("StranciceUltraLow")))
			{
				Settings->SetGraphicsPreset(0);
			}
			Settings->ApplyNonResolutionSettings();
		}
		ApplyMasterVolume();
		SetScreen(EStranciceScreen::Main);
	}
}

void AStrancicePlayerController::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	GetWorldTimerManager().ClearTimer(VehicleEntryTimer);
	if (Menu.IsValid())
	{
		if (UGameViewportClient* Viewport = GetWorld() ? GetWorld()->GetGameViewport() : nullptr)
		{
			Viewport->RemoveViewportWidgetContent(Menu.ToSharedRef());
		}
		Menu.Reset();
	}

	if (UEnhancedInputLocalPlayerSubsystem* Subsystem =
		ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(GetLocalPlayer()))
	{
		if (Mapping)
		{
			Subsystem->RemoveMappingContext(Mapping);
		}
	}
	Super::EndPlay(EndPlayReason);
}

void AStrancicePlayerController::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (!IsLocalController() || Screen != EStranciceScreen::None)
	{
		return;
	}

	const double Now = GetWorld()->GetTimeSeconds();
	if (Now >= NextScan)
	{
		RefreshNearby();
		NextScan = Now + 0.15;
	}

	if (AStranciceCharacter* Character = Cast<AStranciceCharacter>(GetPawn()))
	{
		const UCharacterMovementComponent* Movement = Character->GetCharacterMovement();
		const AActor* FloorActor = Movement->CurrentFloor.HitResult.GetActor();
		if (Now >= NextGroundRecord && Movement->IsMovingOnGround() && Movement->CurrentFloor.IsWalkableFloor() &&
			(!FloorActor || !FloorActor->IsA<AStranciceVehiclePawn>()))
		{
			LastSafeOnFoot = Character->GetActorTransform();
			NextGroundRecord = Now + 0.5;
		}
	}
	if (APawn* Pawn = GetPawn(); Pawn && Pawn->GetActorLocation().Z < StranciceRecoveryDepth)
	{
		RecoverFootPawn();
	}
}

UStranciceGameUserSettings* AStrancicePlayerController::GetStranciceSettings() const
{
	return GEngine ? Cast<UStranciceGameUserSettings>(GEngine->GetGameUserSettings()) : nullptr;
}

FKey AStrancicePlayerController::KeyFor(FName Id) const
{
	if (Id == TEXT("Pause"))
	{
		return EKeys::Escape;
	}
	const UStranciceGameUserSettings* Settings = GetStranciceSettings();
	return Settings ? Settings->GetBinding(Id) : GetDefault<UStranciceGameUserSettings>()->GetBinding(Id);
}

const AStranciceVehiclePawn* AStrancicePlayerController::GetDrivenVehicle() const
{
	return Driving.Get();
}

const AStranciceInformationPoint* AStrancicePlayerController::GetOpenInformationPoint() const
{
	return OpenInformation.Get();
}

void AStrancicePlayerController::ApplyMasterVolume()
{
	if (const UStranciceGameUserSettings* Settings = GetStranciceSettings())
	{
		if (FAudioDeviceHandle Audio = GetWorld()->GetAudioDevice(); Audio.IsValid())
		{
			Audio->SetTransientPrimaryVolume(Settings->GetMasterVolume());
		}
	}
}

void AStrancicePlayerController::SetScreen(EStranciceScreen InScreen)
{
	UGameViewportClient* Viewport = GetWorld()->GetGameViewport();
	if (!Viewport)
	{
		return;
	}

	Screen = InScreen;
	if (Screen == EStranciceScreen::None)
	{
		if (Menu.IsValid())
		{
			Viewport->RemoveViewportWidgetContent(Menu.ToSharedRef());
			Menu.Reset();
		}
		bShowMouseCursor = false;
		SetInputMode(FInputModeGameOnly());
		SetPause(false);
		return;
	}

	ClearDriveInput();
	EndSprint();
	EndJump();
	SetPause(true);
	if (!Menu.IsValid())
	{
		SAssignNew(Menu, SStranciceMenu).Controller(this);
		Viewport->AddViewportWidgetContent(Menu.ToSharedRef(), 20);
	}
	Menu->Show(Screen);
	FInputModeUIOnly MenuInput;
	MenuInput.SetWidgetToFocus(Menu.ToSharedRef());
	MenuInput.SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock);
	bShowMouseCursor = true;
	SetInputMode(MenuInput);
}

void AStrancicePlayerController::OpenSettings()
{
	PreviousScreen = Screen;
	SetScreen(EStranciceScreen::Settings);
}

void AStrancicePlayerController::CloseSettings()
{
	if (UStranciceGameUserSettings* Settings = GetStranciceSettings())
	{
		Settings->SaveSettings();
	}
	SetScreen(PreviousScreen == EStranciceScreen::Main || PreviousScreen == EStranciceScreen::Phone
		? PreviousScreen : EStranciceScreen::Pause);
}

void AStrancicePlayerController::ResumeGame()
{
	if (Screen == EStranciceScreen::Main && LifeDirector)
	{
		OpenLifeSelection();
		return;
	}
	SetScreen(EStranciceScreen::None);
}

bool AStrancicePlayerController::HasLifeSimulation() const { return LifeDirector != nullptr; }
bool AStrancicePlayerController::HasLifeSave() const { return LifeDirector && LifeDirector->HasSave(); }

void AStrancicePlayerController::OpenLifeSelection()
{
	MenuNotice = FText::GetEmpty();
	PendingNewScenario.Reset();
	SetScreen(EStranciceScreen::LifeSelection);
}

void AStrancicePlayerController::CloseLifeSelection()
{
	SetScreen(EStranciceScreen::Main);
}

void AStrancicePlayerController::StartLife(const FString& Scenario, bool bContinue)
{
	auto* Character = Cast<AStranciceCharacter>(GetPawn());
	if (!LifeDirector || !Character) return;
	if (!bContinue && HasLifeSave() && PendingNewScenario != Scenario)
	{
		PendingNewScenario = Scenario;
		MenuNotice = FText::FromString(TEXT("Zvol stejný scénář znovu, pokud chceš nahradit uloženou hru."));
		SetScreen(EStranciceScreen::LifeSelection);
		return;
	}
	PendingNewScenario.Reset();
	if (LifeDirector->Start(*Character, Scenario, bContinue, MenuNotice))
	{
		LastSafeOnFoot = Character->GetActorTransform();
		SetScreen(EStranciceScreen::None);
		SetNotice(MenuNotice);
	}
	else
	{
		SetScreen(EStranciceScreen::LifeSelection);
	}
}

void AStrancicePlayerController::SaveLife()
{
	const auto* Character = Cast<AStranciceCharacter>(GetPawn());
	const bool bSaved = LifeDirector && LifeDirector->Save(Character ? Character : FootPawn.Get());
	MenuNotice = FText::FromString(bSaved ? TEXT("Hra uložena.") : TEXT("Rozehraný život se nepodařilo uložit."));
	SetScreen(EStranciceScreen::Pause);
}

FText AStrancicePlayerController::LifeStatus() const
{
	return LifeDirector ? LifeDirector->Status() : FText::GetEmpty();
}

FText AStrancicePlayerController::LifePhone() const
{
	return LifeDirector ? LifeDirector->PhoneSummary() : FText::GetEmpty();
}

TArray<TPair<FString, FString>> AStrancicePlayerController::LifeJobChoices() const
{
	return LifeDirector ? LifeDirector->JobChoices() : TArray<TPair<FString, FString>>{};
}

TArray<TPair<FString, FString>> AStrancicePlayerController::LifeVehicleChoices() const
{
	return LifeDirector ? LifeDirector->VehicleChoices() : TArray<TPair<FString, FString>>{};
}

void AStrancicePlayerController::TakeLifeAction(const FString& Action)
{
	if (!LifeDirector || Screen != EStranciceScreen::Phone) return;
	bool bChanged = false;
	if (Action == TEXT("eat")) bChanged = LifeDirector->Eat(MenuNotice);
	else if (Action == TEXT("move")) bChanged = LifeDirector->MoveOut(MenuNotice);
	else if (Action == TEXT("break_up")) bChanged = LifeDirector->EndPartnership(MenuNotice);
	else if (Action == TEXT("bus_ticket")) bChanged = LifeDirector->BuyBusTicket(MenuNotice);
	else if (Action.StartsWith(TEXT("job:"))) bChanged = LifeDirector->ChangeJob(Action.Mid(4), MenuNotice);
	else if (Action.StartsWith(TEXT("car:"))) bChanged = LifeDirector->ChangeVehicle(FName(*Action.Mid(4)), MenuNotice);
	if (bChanged)
	{
		const auto* Character = Cast<AStranciceCharacter>(GetPawn());
		LifeDirector->Save(Character ? Character : FootPawn.Get());
	}
	SetScreen(EStranciceScreen::Phone);
}

int32 AStrancicePlayerController::LifeBusFare() const
{
	return LifeDirector ? LifeDirector->BusFare() : 0;
}

bool AStrancicePlayerController::UseLifeBusTicket(bool bConsume)
{
	return LifeDirector && LifeDirector->UseBusTicket(bConsume);
}

void AStrancicePlayerController::LifeNotice(const FText& Message) { SetNotice(Message); }

double AStrancicePlayerController::LifeWorldMinute() const
{
	return LifeDirector ? LifeDirector->WorldMinute() : -1.;
}

TArray<FVector> AStrancicePlayerController::LifePolicePatrolLocations() const
{
	return LifeDirector ? LifeDirector->ActivePolicePatrolLocationsCm() : TArray<FVector>{};
}

bool AStrancicePlayerController::IsPoliceAlertActive() const
{
	return LifeDirector && LifeDirector->IsPolicePursuitOrStopActive();
}

void AStrancicePlayerController::OpenLifePhone()
{
	if (Screen == EStranciceScreen::None && LifeDirector && LifeDirector->IsPlaying())
	{
		if (auto* Character = Cast<AStranciceCharacter>(GetPawn()))
			Character->PlayResidentAction(TEXT("Phone"), true, .55f);
		MenuNotice = FText::GetEmpty();
		SetScreen(EStranciceScreen::Phone);
	}
}

void AStrancicePlayerController::LifeRoomReady(bool bEntered, const FText& Message)
{
	if (const auto* Character = Cast<AStranciceCharacter>(GetPawn()); Character && bEntered)
		LastSafeOnFoot = Character->GetActorTransform();
	if (!Message.IsEmpty()) SetNotice(Message);
}

void AStrancicePlayerController::ExitGame()
{
	UKismetSystemLibrary::QuitGame(this, this, EQuitPreference::Quit, false);
}

void AStrancicePlayerController::PauseGame()
{
	if (Screen == EStranciceScreen::None)
	{
		SetScreen(EStranciceScreen::Pause);
	}
}

void AStrancicePlayerController::RefreshNearby()
{
	const AStranciceCharacter* Character = Cast<AStranciceCharacter>(GetPawn());
	NearbyVehicle = Character ? FindVisibleActor<AStranciceVehiclePawn>(*Character, StranciceVehicleReach) : nullptr;
	NearbyBike = Character && !Character->IsRidingBicycle() ? FindVisibleActor<AStranciceBicycle>(*Character, 230.) : nullptr;
	NearbyTransit.Reset();
	if (Character && !Character->IsRidingBicycle() && !ActiveTransit.IsValid())
	{
		double Closest = TNumericLimits<double>::Max();
		for (TActorIterator<AStranciceTransitPreview> It(GetWorld()); It; ++It)
		{
			const double Distance = It->InteractionDistance(Character->GetActorLocation());
			if (Distance < Closest)
			{
				Closest = Distance;
				NearbyTransit = *It;
			}
		}
	}
	NearbyInformation = Character ? FindVisibleActor<AStranciceInformationPoint>(*Character, StranciceInformationReach) : nullptr;
	if (OpenInformation != NearbyInformation)
	{
		OpenInformation.Reset();
	}
}

void AStrancicePlayerController::Interact()
{
	auto* Character = Cast<AStranciceCharacter>(GetPawn());
	if (Character && Character->IsRidingBicycle())
		return;
	RefreshNearby();
	if (auto* Preview = ActiveTransit.IsValid() ? ActiveTransit.Get() : NearbyTransit.Get(); Character && Preview)
	{
		bool bInside = ActiveTransit.IsValid();
		SetNotice(Preview->Interact(*Character, bInside));
		ActiveTransit = bInside ? Preview : nullptr;
		if (!bInside)
		{
			LastSafeOnFoot = Character->GetActorTransform();
			if (LifeDirector) LifeDirector->Save(Character);
		}
		return;
	}
	if (Character && LifeDirector)
	{
		FText Result;
		if (LifeDirector->Interact(*Character, Result))
		{
			LastSafeOnFoot = Character->GetActorTransform();
			if (!Result.IsEmpty()) SetNotice(Result);
			OpenInformation.Reset();
			return;
		}
	}
	if (auto* Vehicle = NearbyVehicle.Get(); Character && Vehicle)
	{
		const FName Door = Vehicle->NearbyDoor(Character->GetActorLocation());
		if (!Door.IsNone())
		{
			Vehicle->PlayDoor(Door);
			Character->PlayResidentAction(TEXT("OpenDoor"));
			return;
		}
	}
	if (OpenInformation.IsValid())
	{
		OpenInformation.Reset();
	}
	else if (NearbyInformation.IsValid())
	{
		OpenInformation = NearbyInformation;
	}
}

void AStrancicePlayerController::ToggleVehicle()
{
	if (ActiveTransit.IsValid()) return;
	if (AStranciceVehiclePawn* Vehicle = Driving.Get())
	{
		ExitVehicle(*Vehicle);
		return;
	}
	auto* Character = Cast<AStranciceCharacter>(GetPawn());
	if (Character && Character->IsRidingBicycle())
	{
		if (!Character->DismountBicycle())
			SetNotice(FText::FromString(TEXT("Zpomal a nech vedle kola místo na sesednutí.")));
		return;
	}
	RefreshNearby();
	if (auto* Bike = NearbyBike.Get(); Character && Bike)
	{
		if (!Bike->Mount(*Character))
			SetNotice(FText::FromString(TEXT("U kola potřebuješ volný rovný povrch.")));
		return;
	}
	if (AStranciceVehiclePawn* Vehicle = NearbyVehicle.Get())
	{
		EnterVehicle(*Vehicle);
	}
}

void AStrancicePlayerController::EnterVehicle(AStranciceVehiclePawn& Vehicle)
{
	AStranciceCharacter* Character = Cast<AStranciceCharacter>(GetPawn());
	if (!Vehicle.HasUsableVehicleSetup())
	{
		SetNotice(NSLOCTEXT("Strancice", "VehicleUnavailable", "Vozidlo není připravené k jízdě."));
		return;
	}
	if (!Character || Vehicle.GetController() || Vehicle.GetSpeedKmh() > StranciceEntrySpeedKmh)
	{
		SetNotice(NSLOCTEXT("Strancice", "CannotEnter", "Nastoupit lze do stojícího volného vozu."));
		return;
	}
	if (GetWorldTimerManager().IsTimerActive(VehicleEntryTimer)) return;
	Vehicle.PlayDriverDoor();
	const float Length = Character->PlayResidentAction(TEXT("EnterCar"));
	if (Length > 0.f)
	{
		const TWeakObjectPtr<AStranciceVehiclePawn> Target(&Vehicle);
		GetWorldTimerManager().SetTimer(VehicleEntryTimer, FTimerDelegate::CreateWeakLambda(this, [this, Target]()
		{
			if (auto* Car = Target.Get()) FinishVehicleEntry(*Car);
		}), Length * .78f, false);
	}
	else FinishVehicleEntry(Vehicle);
}

void AStrancicePlayerController::FinishVehicleEntry(AStranciceVehiclePawn& Vehicle)
{
	auto* Character = Cast<AStranciceCharacter>(GetPawn());
	if (Screen != EStranciceScreen::None || !Character || Vehicle.GetController()
		|| Vehicle.GetSpeedKmh() > StranciceEntrySpeedKmh
		|| FVector::DistSquared(Character->GetActorLocation(), Vehicle.GetActorLocation())
			> FMath::Square(StranciceVehicleReach))
		return;
	if (Character->GetCharacterMovement()->CurrentFloor.IsWalkableFloor())
	{
		LastSafeOnFoot = Character->GetActorTransform();
	}
	FootPawn = Character;
	Driving = &Vehicle;
	OpenInformation.Reset();
	Character->SetSeated(true);
	Possess(&Vehicle);
	if (GetPawn() != &Vehicle)
	{
		Driving.Reset();
		FootPawn.Reset();
		Character->SetSeated(false);
		Possess(Character);
		return;
	}
	if (LifeDirector) LifeDirector->RecordDrive(Vehicle);
	Vehicle.SeatFleetDriver(Character);
	SetControlRotation(FRotator(-8.0, Vehicle.GetActorRotation().Yaw, 0.0));
	ClearDriveInput();
}

void AStrancicePlayerController::ExitVehicle(AStranciceVehiclePawn& Vehicle)
{
	AStranciceCharacter* Character = FootPawn.Get();
	if (!Character)
	{
		return;
	}
	const UCapsuleComponent* Capsule = Character->GetCapsuleComponent();
	FVector Position;
	if (!Vehicle.FindSafeExit(Capsule->GetScaledCapsuleRadius(), Capsule->GetScaledCapsuleHalfHeight(), Position))
	{
		SetNotice(NSLOCTEXT("Strancice", "CannotExit", "Zastav a nech vedle vozu prostor k vystoupení."));
		return;
	}

	ClearDriveInput();
	Vehicle.PlayDriverDoor();
	Driving.Reset();
	const FRotator Yaw(0, Vehicle.GetActorRotation().Yaw, 0);
	Character->SetActorLocationAndRotation(Position, Yaw, false, nullptr, ETeleportType::TeleportPhysics);
	Character->SetSeated(false);
	Possess(Character);
	Character->PlayResidentAction(TEXT("ExitCar"));
	FootPawn.Reset();
	SetControlRotation(FRotator(-8, Yaw.Yaw, 0));
}

void AStrancicePlayerController::ToggleView()
{
	if (AStranciceVehiclePawn* Vehicle = Driving.Get())
	{
		Vehicle->ToggleView();
	}
	else if (AStranciceCharacter* Character = Cast<AStranciceCharacter>(GetPawn()))
	{
		Character->ToggleView();
	}
}

void AStrancicePlayerController::ToggleMap()
{
	bMapExpanded = !bMapExpanded;
}

void AStrancicePlayerController::ClearDriveInput()
{
	VehicleAxes = FVector2D::ZeroVector;
	bVehicleHandbrake = false;
	if (AStranciceVehiclePawn* Vehicle = Driving.Get())
	{
		Vehicle->ClearDriveInput();
	}
}

void AStrancicePlayerController::SendDriveInput()
{
	if (AStranciceVehiclePawn* Vehicle = Driving.Get(); Vehicle && Screen == EStranciceScreen::None)
	{
		Vehicle->Drive(VehicleAxes.Y, VehicleAxes.X, bVehicleHandbrake);
	}
}

void AStrancicePlayerController::RecoverFootPawn()
{
	ClearDriveInput();
	AStranciceCharacter* Character = Cast<AStranciceCharacter>(GetPawn());
	AStranciceVehiclePawn* Vehicle = Driving.Get();
	if (Vehicle)
	{
		Character = FootPawn.Get();
		Driving.Reset();
		FootPawn.Reset();
	}
	if (Character && LastSafeOnFoot.IsSet())
	{
		Character->DropBicycle();
		const FTransform Saved = Character->IsInsideTransitPreview()
			? Character->GetLifeSaveTransform() : LastSafeOnFoot.GetValue();
		if (auto* Preview = ActiveTransit.Get()) Preview->ClearPreview();
		ActiveTransit.Reset();
		Character->ClearTransitReturn();
		Character->SetActorLocationAndRotation(Saved.GetLocation(), Saved.Rotator(),
			false, nullptr, ETeleportType::TeleportPhysics);
		Character->GetCharacterMovement()->StopMovementImmediately();
		Character->SetSeated(false);
		Possess(Character);
	}
	else if (AGameModeBase* GameMode = GetWorld()->GetAuthGameMode())
	{
		UnPossess();
		if (Character)
		{
			Character->Destroy();
		}
		GameMode->RestartPlayer(this);
	}
	if (Vehicle)
	{
		Vehicle->ResetToParkedPose();
	}
	SetNotice(NSLOCTEXT("Strancice", "Recovered", "Návrat na bezpečné místo."));
}

FText AStrancicePlayerController::GetInteractionPrompt() const
{
	if (Driving.IsValid())
	{
		return FText::Format(NSLOCTEXT("Strancice", "ExitPrompt", "[{0}] Vystoupit"),
			KeyFor(TEXT("Vehicle")).GetDisplayName());
	}
	if (const auto* Preview = ActiveTransit.IsValid() ? ActiveTransit.Get() : NearbyTransit.Get())
		return FText::Format(FText::FromString(TEXT("[{0}] {1}")), KeyFor(TEXT("Interact")).GetDisplayName(),
			Preview->Prompt(ActiveTransit.IsValid(), GetPawn()->GetActorLocation()));
	if (const auto* Character = Cast<AStranciceCharacter>(GetPawn()); Character && LifeDirector)
	{
		if (Character->IsRidingBicycle())
			return FText::Format(FText::FromString(TEXT("[{0}] Sesednout")), KeyFor(TEXT("Vehicle")).GetDisplayName());
		const FText Action = LifeDirector->Interaction(*Character);
		if (!Action.IsEmpty())
			return FText::Format(FText::FromString(TEXT("[{0}] {1}")), KeyFor(TEXT("Interact")).GetDisplayName(), Action);
	}
	if (const auto* Bike = NearbyBike.Get())
		return FText::Format(FText::FromString(TEXT("[{0}] {1}")), KeyFor(TEXT("Vehicle")).GetDisplayName(),
			FText::FromString(Bike->GetTitle()));
	if (NearbyVehicle.IsValid())
	{
		const auto* Character = Cast<AStranciceCharacter>(GetPawn());
		if (Character && !NearbyVehicle->NearbyDoor(Character->GetActorLocation()).IsNone())
			return FText::Format(FText::FromString(TEXT("[{0}] Dveře  [{1}] Nastoupit")),
				KeyFor(TEXT("Interact")).GetDisplayName(), KeyFor(TEXT("Vehicle")).GetDisplayName());
		if (NearbyInformation.IsValid())
		{
			return FText::Format(NSLOCTEXT("Strancice", "EnterOrReadPrompt", "[{0}] Nastoupit    [{1}] {2}"),
				KeyFor(TEXT("Vehicle")).GetDisplayName(), KeyFor(TEXT("Interact")).GetDisplayName(),
				NearbyInformation->PointName);
		}
		return FText::Format(NSLOCTEXT("Strancice", "EnterPrompt", "[{0}] Nastoupit"),
			KeyFor(TEXT("Vehicle")).GetDisplayName());
	}
	if (NearbyInformation.IsValid())
	{
		return FText::Format(NSLOCTEXT("Strancice", "ReadPrompt", "[{0}] {1}"),
			KeyFor(TEXT("Interact")).GetDisplayName(), NearbyInformation->PointName);
	}
	return FText::GetEmpty();
}

void AStrancicePlayerController::SetNotice(const FText& InNotice)
{
	Notice = InNotice;
	NoticeUntil = GetWorld()->GetTimeSeconds() + 4.0;
}

FText AStrancicePlayerController::GetNotice() const
{
	return GetWorld()->GetTimeSeconds() < NoticeUntil ? Notice : FText::GetEmpty();
}
