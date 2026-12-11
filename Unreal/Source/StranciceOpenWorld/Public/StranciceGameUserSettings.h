#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameUserSettings.h"
#include "InputCoreTypes.h"
#include "StranciceGameUserSettings.generated.h"

struct FStranciceKeyBinding
{
	FName Id;
	const TCHAR* Label;
	FKey DefaultKey;
};

UCLASS(Config=GameUserSettings)
class STRANCICEOPENWORLD_API UStranciceGameUserSettings : public UGameUserSettings
{
	GENERATED_BODY()

public:
	static const TArray<FStranciceKeyBinding>& KeyBindings();
	FKey GetBinding(FName Id) const;
	bool TrySetBinding(FName Id, FKey Key, FText& OutError);
	void ResetBindings();

	float GetMasterVolume() const { return MasterVolume; }
	void SetMasterVolume(float InVolume);

private:
	UPROPERTY(Config)
	float MasterVolume = 0.8f;

	UPROPERTY(Config)
	TMap<FName, FKey> CustomBindings;
};
