#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "StranciceGameMode.generated.h"

UCLASS()
class STRANCICEOPENWORLD_API AStranciceGameMode : public AGameModeBase
{
	GENERATED_BODY()

public:
	AStranciceGameMode();

protected:
	virtual AActor* ChoosePlayerStart_Implementation(AController* Player) override;
};
