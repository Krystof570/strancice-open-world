#include "StranciceGameMode.h"

#include "Engine/PlayerStartPIE.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerStart.h"
#include "StranciceCharacter.h"
#include "StranciceHUD.h"
#include "StrancicePlayerController.h"

AStranciceGameMode::AStranciceGameMode()
{
	DefaultPawnClass = AStranciceCharacter::StaticClass();
	PlayerControllerClass = AStrancicePlayerController::StaticClass();
	HUDClass = AStranciceHUD::StaticClass();
	bPauseable = true;
}

AActor* AStranciceGameMode::ChoosePlayerStart_Implementation(AController* Player)
{
	AActor* Fallback = Super::ChoosePlayerStart_Implementation(Player);
	if (Fallback && Fallback->IsA<APlayerStartPIE>())
	{
		return Fallback;
	}
	UClass* PawnClass = GetDefaultPawnClassForController(Player);
	APawn* PawnToFit = PawnClass ? PawnClass->GetDefaultObject<APawn>() : nullptr;
	APlayerStart* Backup = nullptr;
	for (TActorIterator<APlayerStart> It(GetWorld()); It; ++It)
	{
		APlayerStart* Start = *It;
		const bool bPrimary = Start->PlayerStartTag == TEXT("Primary");
		const bool bBackup = Start->PlayerStartTag == TEXT("Backup");
		if (!(bPrimary || bBackup) ||
			GetWorld()->EncroachingBlockingGeometry(PawnToFit, Start->GetActorLocation(), Start->GetActorRotation()))
		{
			continue;
		}
		if (bPrimary)
		{
			return Start;
		}
		Backup = Start;
	}
	return Backup ? Backup : Fallback;
}
