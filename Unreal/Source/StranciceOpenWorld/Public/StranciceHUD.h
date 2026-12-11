#pragma once

#include "CoreMinimal.h"
#include "GameFramework/HUD.h"
#include "StranciceHUD.generated.h"

class AStrancicePlayerController;
class UTexture2D;

UCLASS()
class STRANCICEOPENWORLD_API AStranciceHUD : public AHUD
{
	GENERATED_BODY()

public:
	virtual void BeginPlay() override;
	virtual void DrawHUD() override;

	static FVector2D MapUV(const FVector& WorldLocation);

private:
	UPROPERTY(Transient)
	TObjectPtr<UTexture2D> CenterMap;

	void DrawMinimap(const AStrancicePlayerController& Player);
	void DrawDriving(const AStrancicePlayerController& Player);
	void DrawInteraction(const AStrancicePlayerController& Player);
	void DrawCenteredCaption(const FString& Caption, float Y, const FLinearColor& Color);
};
