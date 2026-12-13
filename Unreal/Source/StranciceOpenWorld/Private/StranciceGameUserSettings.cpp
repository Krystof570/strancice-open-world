#include "StranciceGameUserSettings.h"
#include "HAL/IConsoleManager.h"

const TArray<FStranciceKeyBinding>& UStranciceGameUserSettings::KeyBindings()
{
	static const TArray<FStranciceKeyBinding> Bindings = {
		{TEXT("Forward"), TEXT("Vpřed / plyn"), EKeys::W},
		{TEXT("Backward"), TEXT("Vzad / brzda / zpátečka"), EKeys::S},
		{TEXT("Left"), TEXT("Vlevo"), EKeys::A},
		{TEXT("Right"), TEXT("Vpravo"), EKeys::D},
		{TEXT("Sprint"), TEXT("Sprint"), EKeys::LeftShift},
		{TEXT("Walk"), TEXT("Chůze / běh"), EKeys::LeftControl},
		{TEXT("Jump"), TEXT("Skok / ruční brzda"), EKeys::SpaceBar},
		{TEXT("Interact"), TEXT("Interakce"), EKeys::E},
		{TEXT("Vehicle"), TEXT("Nastoupit / vystoupit"), EKeys::F},
		{TEXT("Camera"), TEXT("Přepnout kameru"), EKeys::V},
		{TEXT("Map"), TEXT("Zvětšit mapu"), EKeys::M},
		{TEXT("Phone"), TEXT("Telefon"), EKeys::P},
	};
	return Bindings;
}

FKey UStranciceGameUserSettings::GetBinding(FName Id) const
{
	if (const FKey* Custom = CustomBindings.Find(Id))
	{
		return *Custom;
	}
	const FStranciceKeyBinding* Binding = KeyBindings().FindByPredicate(
		[Id](const FStranciceKeyBinding& Entry) { return Entry.Id == Id; });
	return Binding ? Binding->DefaultKey : EKeys::Invalid;
}

bool UStranciceGameUserSettings::TrySetBinding(FName Id, FKey Key, FText& OutError)
{
	if (!GetBinding(Id).IsValid() || !Key.IsValid() || Key.IsAxis1D() || Key.IsAxis2D() ||
		Key.IsAxis3D() || Key.IsMouseButton() || Key.IsGamepadKey() || Key.IsTouch() ||
		Key == EKeys::Escape || Key == EKeys::Tab || Key == EKeys::Enter)
	{
		OutError = NSLOCTEXT("Strancice", "InvalidBinding", "Zvol klávesu. Esc, Tab a Enter ovládají nabídku.");
		return false;
	}
	for (const FStranciceKeyBinding& Entry : KeyBindings())
	{
		if (Entry.Id != Id && GetBinding(Entry.Id) == Key)
		{
			OutError = FText::Format(
				NSLOCTEXT("Strancice", "DuplicateBinding", "Tuto klávesu už používá akce „{0}“."),
				FText::FromString(Entry.Label));
			return false;
		}
	}
	CustomBindings.Add(Id, Key);
	OutError = FText::GetEmpty();
	return true;
}

void UStranciceGameUserSettings::ResetBindings()
{
	CustomBindings.Reset();
}

void UStranciceGameUserSettings::SetMasterVolume(float InVolume)
{
	MasterVolume = FMath::Clamp(InVolume, 0.0f, 1.0f);
}

int32 UStranciceGameUserSettings::GetGraphicsPreset() const
{
	return bUltraLow ? 0 : GetOverallScalabilityLevel() + 1;
}

void UStranciceGameUserSettings::SetGraphicsPreset(int32 Preset)
{
	const int32 Level = FMath::Clamp(Preset, 0, 4);
	bUltraLow = Level == 0;
	SetOverallScalabilityLevel(FMath::Max(0, Level - 1));
	SetResolutionScaleValueEx(bUltraLow ? 60.f : 100.f);
	bLumen = Level >= 3;
	bNanite = Level >= 2;
	bHeavyShadows = Level >= 3;
	VegetationDensity = bUltraLow ? 0.20f : (Level == 1 ? 0.55f : 1.f);
	DrawDistance = bUltraLow ? 0.45f : (Level == 1 ? 0.75f : 1.f);
}

void UStranciceGameUserSettings::ApplyNonResolutionSettings()
{
	Super::ApplyNonResolutionSettings();
	const auto Set = [](const TCHAR* Name, float Value)
	{
		if (IConsoleVariable* Variable = IConsoleManager::Get().FindConsoleVariable(Name))
		{
			Variable->Set(Value, ECVF_SetByGameOverride);
		}
	};
	Set(TEXT("r.Lumen.DiffuseIndirect.Allow"), bLumen ? 1.f : 0.f);
	Set(TEXT("r.Lumen.Reflections.Allow"), bLumen ? 1.f : 0.f);
	Set(TEXT("r.Nanite"), bNanite ? 1.f : 0.f);
	Set(TEXT("r.Shadow.Virtual.Enable"), bHeavyShadows ? 1.f : 0.f);
	Set(TEXT("r.ShadowQuality"), bHeavyShadows ? 5.f : (bUltraLow ? 0.f : 2.f));
	Set(TEXT("foliage.DensityScale"), FMath::Clamp(VegetationDensity, 0.f, 1.f));
	Set(TEXT("foliage.CullDistanceScale"), FMath::Clamp(DrawDistance, 0.35f, 1.f));
	Set(TEXT("r.ViewDistanceScale"), FMath::Clamp(DrawDistance, 0.35f, 1.f));
}
