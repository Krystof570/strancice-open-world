#include "StranciceGameUserSettings.h"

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
