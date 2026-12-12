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
	int32 GetGraphicsPreset() const;
	void SetGraphicsPreset(int32 Preset);
	virtual void ApplyNonResolutionSettings() override;

	bool IsLumenEnabled() const { return bLumen; }
	bool IsNaniteEnabled() const { return bNanite; }
	bool AreHeavyShadowsEnabled() const { return bHeavyShadows; }
	void SetLumenEnabled(bool bEnabled) { bLumen = bEnabled; }
	void SetNaniteEnabled(bool bEnabled) { bNanite = bEnabled; }
	void SetHeavyShadowsEnabled(bool bEnabled) { bHeavyShadows = bEnabled; }
	float GetVegetationDensity() const { return VegetationDensity; }
	float GetDrawDistance() const { return DrawDistance; }
	void SetVegetationDensity(float Value) { VegetationDensity = FMath::Clamp(Value, 0.f, 1.f); }
	void SetDrawDistance(float Value) { DrawDistance = FMath::Clamp(Value, 0.35f, 1.f); }

private:
	UPROPERTY(Config)
	bool bUltraLow = false;

	UPROPERTY(Config)
	bool bLumen = true;

	UPROPERTY(Config)
	bool bNanite = true;

	UPROPERTY(Config)
	bool bHeavyShadows = true;

	UPROPERTY(Config)
	float VegetationDensity = 1.f;

	UPROPERTY(Config)
	float DrawDistance = 1.f;

	UPROPERTY(Config)
	float MasterVolume = 0.8f;

	UPROPERTY(Config)
	TMap<FName, FKey> CustomBindings;
};
