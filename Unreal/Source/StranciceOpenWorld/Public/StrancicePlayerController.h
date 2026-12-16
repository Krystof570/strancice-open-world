#pragma once

#include "CoreMinimal.h"
#include "Engine/TimerHandle.h"
#include "GameFramework/PlayerController.h"
#include "StrancicePlayerController.generated.h"

class AStranciceCharacter;
class AStranciceBicycle;
class AStranciceTransitPreview;
class AStranciceInformationPoint;
class AStranciceLifeDirector;
class AStranciceVehiclePawn;
class UInputAction;
class UInputMappingContext;
class UStranciceGameUserSettings;
class SStranciceMenu;
struct FInputActionValue;

enum class EStranciceScreen : uint8
{
	None,
	Main,
	LifeSelection,
	Phone,
	Pause,
	Settings
};

UCLASS()
class STRANCICEOPENWORLD_API AStrancicePlayerController : public APlayerController
{
	GENERATED_BODY()

public:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;
	virtual void Tick(float DeltaSeconds) override;
	virtual void SetupInputComponent() override;

	EStranciceScreen GetScreen() const { return Screen; }
	bool IsMapExpanded() const { return bMapExpanded; }
	UStranciceGameUserSettings* GetStranciceSettings() const;
	FKey KeyFor(FName Id) const;
	const AStranciceVehiclePawn* GetDrivenVehicle() const;
	FText GetInteractionPrompt() const;
	FText GetNotice() const;
	const AStranciceInformationPoint* GetOpenInformationPoint() const;

	void OpenSettings();
	void CloseSettings();
	void ResumeGame();
	void ExitGame();
	void ApplyMasterVolume();
	void RebuildMappings();
	bool HasLifeSimulation() const;
	bool HasLifeSave() const;
	void OpenLifeSelection();
	void CloseLifeSelection();
	void StartLife(const FString& Scenario, bool bContinue = false);
	void SaveLife();
	FText LifeStatus() const;
	FText LifePhone() const;
	TArray<TPair<FString, FString>> LifeJobChoices() const;
	TArray<TPair<FString, FString>> LifeVehicleChoices() const;
	void TakeLifeAction(const FString& Action);
	int32 LifeBusFare() const;
	bool UseLifeBusTicket(bool bConsume);
	void LifeNotice(const FText& Message);
	double LifeWorldMinute() const;
	TArray<FVector> LifePolicePatrolLocations() const;
	bool IsPoliceAlertActive() const;
	void LifeRoomReady(bool bEntered, const FText& Message);
	FText GetMenuNotice() const { return MenuNotice; }

private:
	UPROPERTY(Transient)
	TObjectPtr<UInputMappingContext> Mapping;

	UPROPERTY(Transient)
	TObjectPtr<UInputAction> MoveAction;

	UPROPERTY(Transient)
	TObjectPtr<UInputAction> LookAction;

	UPROPERTY(Transient)
	TObjectPtr<AStranciceLifeDirector> LifeDirector;

	UPROPERTY(Transient)
	TMap<FName, TObjectPtr<UInputAction>> ButtonActions;

	TSharedPtr<SStranciceMenu> Menu;
	EStranciceScreen Screen = EStranciceScreen::None;
	EStranciceScreen PreviousScreen = EStranciceScreen::None;
	TWeakObjectPtr<AStranciceCharacter> FootPawn;
	TWeakObjectPtr<AStranciceVehiclePawn> Driving;
	TWeakObjectPtr<AStranciceVehiclePawn> NearbyVehicle;
	TWeakObjectPtr<AStranciceBicycle> NearbyBike;
	TWeakObjectPtr<AStranciceTransitPreview> NearbyTransit;
	TWeakObjectPtr<AStranciceTransitPreview> ActiveTransit;
	TWeakObjectPtr<AStranciceInformationPoint> NearbyInformation;
	TWeakObjectPtr<AStranciceInformationPoint> OpenInformation;
	FTimerHandle VehicleEntryTimer;

	TOptional<FTransform> LastSafeOnFoot;
	FVector2D VehicleAxes = FVector2D::ZeroVector;
	FText Notice;
	FText MenuNotice;
	FString PendingNewScenario;
	double NoticeUntil = 0.0;
	double NextScan = 0.0;
	double NextGroundRecord = 0.0;
	bool bVehicleHandbrake = false;
	bool bMapExpanded = false;

	void SetScreen(EStranciceScreen InScreen);
	void Move(const FInputActionValue& Value);
	void StopMoving();
	void Look(const FInputActionValue& Value);
	void BeginSprint();
	void EndSprint();
	void ToggleWalk();
	void BeginJump();
	void EndJump();
	void Interact();
	void ToggleVehicle();
	void ToggleView();
	void ToggleMap();
	void OpenLifePhone();
	void PauseGame();
	void ClearDriveInput();
	void SendDriveInput();
	void RefreshNearby();
	void EnterVehicle(AStranciceVehiclePawn& Vehicle);
	void FinishVehicleEntry(AStranciceVehiclePawn& Vehicle);
	void ExitVehicle(AStranciceVehiclePawn& Vehicle);
	void RecoverFootPawn();
	void SetNotice(const FText& InNotice);
};
