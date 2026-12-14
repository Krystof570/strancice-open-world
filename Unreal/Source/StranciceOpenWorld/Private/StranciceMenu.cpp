#include "StranciceMenu.h"

#include "Fonts/SlateFontInfo.h"
#include "Input/Events.h"
#include "Styling/CoreStyle.h"
#include "StranciceGameUserSettings.h"
#include "StrancicePlayerController.h"
#include "Widgets/Input/SButton.h"
#include "Widgets/Input/SCheckBox.h"
#include "Widgets/Input/SSlider.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Layout/SScrollBox.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/SOverlay.h"
#include "Widgets/Text/STextBlock.h"

#define LOCTEXT_NAMESPACE "StranciceMenu"

namespace
{
const FLinearColor MenuInk(0.90f, 0.94f, 0.96f);
const FLinearColor MenuMuted(0.57f, 0.66f, 0.70f);
const FLinearColor MenuAccent(0.20f, 0.70f, 0.57f);
const FLinearColor MenuPanel(0.017f, 0.033f, 0.041f, 0.97f);

TSharedRef<STextBlock> MenuText(const FText& Text, int32 Size, FLinearColor Color, bool bBold = false)
{
	return SNew(STextBlock)
		.Text(Text)
		.Font(FCoreStyle::GetDefaultFontStyle(bBold ? TEXT("Bold") : TEXT("Regular"), Size))
		.ColorAndOpacity(Color);
}

TSharedRef<SWidget> MenuButton(const FText& Text, FOnClicked OnClicked, bool bPrimary = false)
{
	return SNew(SButton)
		.ContentPadding(FMargin(15, 9))
		.ButtonColorAndOpacity(bPrimary ? MenuAccent : FLinearColor::White)
		.OnClicked(OnClicked)
		[MenuText(Text, 14, bPrimary ? MenuPanel : MenuInk, bPrimary)];
}
}

void SStranciceMenu::Construct(const FArguments& InArgs)
{
	Controller = InArgs._Controller;
}

void SStranciceMenu::Show(EStranciceScreen InScreen)
{
	PendingBinding = NAME_None;
	BindingNotice = FText::GetEmpty();
	const bool bSettings = InScreen == EStranciceScreen::Settings;
	const TSharedRef<SWidget> Panel = bSettings ? MakeSettingsPanel()
		: InScreen == EStranciceScreen::LifeSelection ? MakeLifePanel()
		: InScreen == EStranciceScreen::Phone ? MakePhonePanel() : MakeMainPanel(InScreen == EStranciceScreen::Pause);
	ChildSlot
	[
		SNew(SOverlay)
		+ SOverlay::Slot()
		[
			SNew(SBorder)
			.BorderImage(FCoreStyle::Get().GetBrush(TEXT("WhiteBrush")))
			.BorderBackgroundColor(FLinearColor(0.007f, 0.017f, 0.025f, 0.48f))
		]
		+ SOverlay::Slot()
		.HAlign(HAlign_Center)
		.VAlign(VAlign_Center)
		.Padding(22)
		[
			SNew(SBox)
			.WidthOverride(bSettings ? 560.0f : 400.0f)
			[
				SNew(SBorder)
				.BorderImage(FCoreStyle::Get().GetBrush(TEXT("WhiteBrush")))
				.BorderBackgroundColor(MenuPanel)
				.Padding(26)
				[Panel]
			]
		]
	];
}

TSharedRef<SWidget> SStranciceMenu::MakeMainPanel(bool bPaused)
{
	const bool bLife = Controller.IsValid() && Controller->HasLifeSimulation();
	return SNew(SVerticalBox)
		+ SVerticalBox::Slot().AutoHeight().Padding(0, 0, 0, 19)
		[
			MenuText(bPaused ? LOCTEXT("Paused", "Pauza") : LOCTEXT("Title", "Strančice Open World"),
				29, MenuInk, true)
		]
		+ SVerticalBox::Slot().AutoHeight().Padding(0, 0, 0, 7)
		[
			MenuButton(bPaused ? LOCTEXT("Resume", "Pokračovat")
				: bLife ? LOCTEXT("LifeNew", "Nová hra") : LOCTEXT("Play", "Hrát"),
				FOnClicked::CreateLambda([Owner = Controller]()
				{
					if (AStrancicePlayerController* Player = Owner.Get())
					{
						Player->ResumeGame();
					}
					return FReply::Handled();
				}), true)
		]
		+ SVerticalBox::Slot().AutoHeight().Padding(0, 0, 0, 7)
		[
			SNew(SBox).Visibility(!bPaused && bLife && Controller->HasLifeSave() ? EVisibility::Visible : EVisibility::Collapsed)
			[
				MenuButton(LOCTEXT("LifeContinueMain", "Pokračovat v uložené hře"), FOnClicked::CreateLambda([Owner = Controller]()
				{
					if (auto* Player = Owner.Get()) Player->StartLife(FString(), true);
					return FReply::Handled();
				}))
			]
		]
		+ SVerticalBox::Slot().AutoHeight().Padding(0, 0, 0, 7)
		[
			SNew(SBox).Visibility(bPaused && bLife ? EVisibility::Visible : EVisibility::Collapsed)
			[
				MenuButton(LOCTEXT("LifeSave", "Uložit život"), FOnClicked::CreateLambda([Owner = Controller]()
				{
					if (auto* Player = Owner.Get()) Player->SaveLife();
					return FReply::Handled();
				}))
			]
		]
		+ SVerticalBox::Slot().AutoHeight().Padding(0, 0, 0, 7)
		[
			MenuButton(LOCTEXT("Settings", "Nastavení"), FOnClicked::CreateLambda([Owner = Controller]()
			{
				if (AStrancicePlayerController* Player = Owner.Get())
				{
					Player->OpenSettings();
				}
				return FReply::Handled();
			}))
		]
		+ SVerticalBox::Slot().AutoHeight()
		[
			MenuButton(LOCTEXT("Exit", "Ukončit hru"), FOnClicked::CreateLambda([Owner = Controller]()
			{
				if (AStrancicePlayerController* Player = Owner.Get())
				{
					Player->ExitGame();
				}
				return FReply::Handled();
			}))
		]
		+ SVerticalBox::Slot().AutoHeight().Padding(0, 17, 0, 0)
		[
			SNew(SVerticalBox)
			+ SVerticalBox::Slot().AutoHeight()
			[
				MenuText(bPaused && Controller.IsValid() ? Controller->GetMenuNotice() : FText::GetEmpty(), 12, MenuInk)
			]
			+ SVerticalBox::Slot().AutoHeight()
			[
				MenuText(LOCTEXT("Attribution", "© OpenStreetMap contributors · ČÚZK\nopenstreetmap.org/copyright"),
					10, MenuMuted)
			]
		];
}

TSharedRef<SWidget> SStranciceMenu::MakeLifePanel()
{
	TSharedRef<SVerticalBox> Panel = SNew(SVerticalBox);
	Panel->AddSlot().AutoHeight().Padding(0, 0, 0, 12)[MenuText(LOCTEXT("LifeTitle", "Vyber životní scénář"), 22, MenuInk, true)];
	const auto ScenarioButton = [&](const FText& Label, const FString& Id, bool bContinue)
	{
		Panel->AddSlot().AutoHeight().Padding(0, 0, 0, 7)
		[
			MenuButton(Label, FOnClicked::CreateLambda([Owner = Controller, Id, bContinue]()
			{
				if (auto* Player = Owner.Get()) Player->StartLife(Id, bContinue);
				return FReply::Handled();
			}), !bContinue)
		];
	};
	if (Controller.IsValid() && Controller->HasLifeSave())
		ScenarioButton(LOCTEXT("LifeLoad", "Načíst uložený život"), FString(), true);
	ScenarioButton(LOCTEXT("LifeStudent", "Student · 15 let"), TEXT("student_15"), false);
	ScenarioButton(LOCTEXT("LifeAdult", "Dospělý · 30 let"), TEXT("adult_30"), false);
	ScenarioButton(LOCTEXT("LifeFree", "Free Life"), TEXT("free_life"), false);
	ScenarioButton(LOCTEXT("LifeFreeStation", "Free Life · příjezd na nádraží"), TEXT("free_life_station"), false);
	Panel->AddSlot().AutoHeight()
	[
		MenuButton(LOCTEXT("LifeBack", "Zpět"), FOnClicked::CreateLambda([Owner = Controller]()
		{
			if (auto* Player = Owner.Get()) Player->CloseLifeSelection();
			return FReply::Handled();
		}))
	];
	if (Controller.IsValid() && !Controller->GetMenuNotice().IsEmpty())
		Panel->AddSlot().AutoHeight().Padding(0, 8, 0, 0)[MenuText(Controller->GetMenuNotice(), 12, MenuInk)];
	return Panel;
}

TSharedRef<SWidget> SStranciceMenu::MakePhonePanel()
{
	TSharedRef<SVerticalBox> Apps = SNew(SVerticalBox);
	Apps->AddSlot().AutoHeight()
	[
		SNew(STextBlock).AutoWrapText(true).ColorAndOpacity(MenuInk)
		.Text(Controller.IsValid() ? Controller->LifePhone() : FText::GetEmpty())
	];
	const auto ActionButton = [&](const FText& Name, const FString& Id)
	{
		Apps->AddSlot().AutoHeight().Padding(0, 5, 0, 0)
		[
			MenuButton(Name, FOnClicked::CreateLambda([Owner = Controller, Id]()
			{
				if (auto* Player = Owner.Get()) Player->TakeLifeAction(Id);
				return FReply::Handled();
			}))
		];
	};
	if (Controller.IsValid())
	{
		ActionButton(LOCTEXT("LifeConsume", "Najíst se z inventáře"), TEXT("eat"));
		if (const int32 Fare = Controller->LifeBusFare(); Fare > 0)
			ActionButton(FText::FromString(FString::Printf(TEXT("Koupit autobusovou jízdenku · %d Kč"), Fare)), TEXT("bus_ticket"));
		const auto Jobs = Controller->LifeJobChoices();
		for (const auto& Job : Jobs)
			ActionButton(FText::FromString(TEXT("Změnit práci · ") + Job.Value), TEXT("job:") + Job.Key);
		for (const auto& Car : Controller->LifeVehicleChoices())
			ActionButton(FText::FromString(TEXT("Přistavit vůz · ") + Car.Value), TEXT("car:") + Car.Key);
		if (!Jobs.IsEmpty())
		{
			ActionButton(LOCTEXT("LifePartnership", "Ukončit partnerský vztah"), TEXT("break_up"));
			ActionButton(LOCTEXT("LifeMove", "Odstěhovat se · zaplatit kauci"), TEXT("move"));
		}
		if (!Controller->GetMenuNotice().IsEmpty())
			Apps->AddSlot().AutoHeight().Padding(0, 7, 0, 0)[MenuText(Controller->GetMenuNotice(), 12, MenuInk)];
	}
	return SNew(SVerticalBox)
		+ SVerticalBox::Slot().AutoHeight().Padding(0, 0, 0, 8)
		[MenuText(LOCTEXT("PhoneTitle", "Telefon"), 22, MenuInk, true)]
		+ SVerticalBox::Slot().AutoHeight().Padding(0, 0, 0, 8)
		[
			SNew(SBox).MaxDesiredHeight(420)
			[
				SNew(SScrollBox)
				+ SScrollBox::Slot()
				[Apps]
			]
		]
		+ SVerticalBox::Slot().AutoHeight()
		[
			MenuButton(LOCTEXT("PhoneSettings", "Nastavení"), FOnClicked::CreateLambda([Owner = Controller]()
			{
				if (auto* Player = Owner.Get()) Player->OpenSettings();
				return FReply::Handled();
			}))
		]
		+ SVerticalBox::Slot().AutoHeight()
		[
			MenuButton(LOCTEXT("PhoneClose", "Zavřít"), FOnClicked::CreateLambda([Owner = Controller]()
			{
				if (auto* Player = Owner.Get()) Player->ResumeGame();
				return FReply::Handled();
			}))
		];
}

TSharedRef<SWidget> SStranciceMenu::MakeSettingsPanel()
{
	TSharedRef<SHorizontalBox> Presets = SNew(SHorizontalBox);
	const FText PresetNames[] = {
		LOCTEXT("UltraLow", "Ultra Low"), LOCTEXT("Low", "Low"), LOCTEXT("Medium", "Medium"),
		LOCTEXT("High", "High"), LOCTEXT("Ultra", "Ultra")
	};
	for (int32 Index = 0; Index < UE_ARRAY_COUNT(PresetNames); ++Index)
	{
		Presets->AddSlot().FillWidth(1).Padding(0, 0, 6, 0)
		[
			SNew(SButton)
			.ContentPadding(FMargin(8, 6))
			.ButtonColorAndOpacity_Lambda([Owner = Controller, Index]() -> FSlateColor
			{
				const AStrancicePlayerController* Player = Owner.Get();
				const UStranciceGameUserSettings* Settings = Player ? Player->GetStranciceSettings() : nullptr;
				return Settings && Settings->GetGraphicsPreset() == Index ? MenuAccent : FLinearColor::White;
			})
			.OnClicked_Lambda([Owner = Controller, Index]()
			{
				if (AStrancicePlayerController* Player = Owner.Get())
				{
					if (UStranciceGameUserSettings* Settings = Player->GetStranciceSettings())
					{
						Settings->SetGraphicsPreset(Index);
						Settings->ApplyNonResolutionSettings();
						Settings->SaveSettings();
						Player->ApplyMasterVolume();
					}
				}
				return FReply::Handled();
			})
			[SNew(STextBlock).Text(PresetNames[Index]).Font(FCoreStyle::GetDefaultFontStyle(TEXT("Bold"), 12))]
		];
	}

	TSharedRef<SVerticalBox> GraphicsOptions = SNew(SVerticalBox);
	const auto Options = [Owner = Controller]() -> UStranciceGameUserSettings*
	{
		const AStrancicePlayerController* Player = Owner.Get();
		return Player ? Player->GetStranciceSettings() : nullptr;
	};
	const auto Apply = [](UStranciceGameUserSettings* Settings)
	{
		Settings->ApplyNonResolutionSettings();
		Settings->SaveSettings();
	};
	const auto AddToggle = [&](const FText& Label, auto Get, auto Set)
	{
		GraphicsOptions->AddSlot().AutoHeight().Padding(0, 0, 0, 5)
		[
			SNew(SCheckBox)
			.IsChecked_Lambda([Options, Get]()
			{
				const UStranciceGameUserSettings* Settings = Options();
				return Settings && (Settings->*Get)() ? ECheckBoxState::Checked : ECheckBoxState::Unchecked;
			})
			.OnCheckStateChanged_Lambda([Options, Set, Apply](ECheckBoxState State)
			{
				if (UStranciceGameUserSettings* Settings = Options())
				{
					(Settings->*Set)(State == ECheckBoxState::Checked);
					Apply(Settings);
				}
			})
			[MenuText(Label, 12, MenuInk)]
		];
	};
	AddToggle(LOCTEXT("Lumen", "Lumen"), &UStranciceGameUserSettings::IsLumenEnabled, &UStranciceGameUserSettings::SetLumenEnabled);
	AddToggle(LOCTEXT("Nanite", "Nanite"), &UStranciceGameUserSettings::IsNaniteEnabled, &UStranciceGameUserSettings::SetNaniteEnabled);
	AddToggle(LOCTEXT("HeavyShadows", "Virtuální stíny"), &UStranciceGameUserSettings::AreHeavyShadowsEnabled,
		&UStranciceGameUserSettings::SetHeavyShadowsEnabled);
	const auto AddSlider = [&](const FText& Label, float Minimum, auto Get, auto Set)
	{
		GraphicsOptions->AddSlot().AutoHeight()[MenuText(Label, 12, MenuInk)];
		GraphicsOptions->AddSlot().AutoHeight().Padding(0, 0, 0, 6)
		[
			SNew(SSlider)
			.MinValue(Minimum)
			.Value_Lambda([Options, Get]()
			{
				const UStranciceGameUserSettings* Settings = Options();
				return Settings ? (Settings->*Get)() : 1.f;
			})
			.OnValueChanged_Lambda([Options, Set](float Value)
			{
				if (UStranciceGameUserSettings* Settings = Options())
				{
					(Settings->*Set)(Value);
				}
			})
			.OnMouseCaptureEnd_Lambda([Options, Apply]()
			{
				if (UStranciceGameUserSettings* Settings = Options())
				{
					Apply(Settings);
				}
			})
			.OnControllerCaptureEnd_Lambda([Options, Apply]()
			{
				if (UStranciceGameUserSettings* Settings = Options())
				{
					Apply(Settings);
				}
			})
		];
	};
	AddSlider(LOCTEXT("VegetationDensity", "Hustota vegetace"), 0.f,
		&UStranciceGameUserSettings::GetVegetationDensity, &UStranciceGameUserSettings::SetVegetationDensity);
	AddSlider(LOCTEXT("DrawDistance", "Vykreslovací vzdálenost"), 0.35f,
		&UStranciceGameUserSettings::GetDrawDistance, &UStranciceGameUserSettings::SetDrawDistance);

	TSharedRef<SVerticalBox> KeyRows = SNew(SVerticalBox);
	for (const FStranciceKeyBinding& Entry : UStranciceGameUserSettings::KeyBindings())
	{
		KeyRows->AddSlot().AutoHeight().Padding(0, 2)
		[
			MakeKeyBindingRow(Entry.Id, FText::FromString(Entry.Label))
		];
	}
	return SNew(SVerticalBox)
		+ SVerticalBox::Slot().AutoHeight().Padding(0, 0, 0, 12)
		[
			MenuText(LOCTEXT("SettingsTitle", "Nastavení"), 24, MenuInk, true)
		]
		+ SVerticalBox::Slot().AutoHeight()
		[
			SNew(SBox).MaxDesiredHeight(430)
			[
				SNew(SScrollBox)
				+ SScrollBox::Slot().Padding(0, 0, 12, 4)
				[
					SNew(SVerticalBox)
					+ SVerticalBox::Slot().AutoHeight().Padding(0, 0, 0, 7)
					[
						MenuText(LOCTEXT("Graphics", "Grafika"), 14, MenuInk, true)
					]
					+ SVerticalBox::Slot().AutoHeight().Padding(0, 0, 0, 13)
					[Presets]
					+ SVerticalBox::Slot().AutoHeight().Padding(0, 0, 0, 10)
					[GraphicsOptions]
					+ SVerticalBox::Slot().AutoHeight().Padding(0, 0, 0, 6)
					[
						SNew(STextBlock)
						.Font(FCoreStyle::GetDefaultFontStyle(TEXT("Bold"), 14))
						.ColorAndOpacity(MenuInk)
						.Text_Lambda([Owner = Controller]()
						{
							const AStrancicePlayerController* Player = Owner.Get();
							const UStranciceGameUserSettings* Settings = Player ? Player->GetStranciceSettings() : nullptr;
							const float Volume = Settings ? Settings->GetMasterVolume() : 0.0f;
							return FText::Format(LOCTEXT("Volume", "Hlasitost {0}"), FText::AsPercent(Volume));
						})
					]
					+ SVerticalBox::Slot().AutoHeight().Padding(0, 0, 7, 12)
					[
						SNew(SSlider)
						.Value_Lambda([Owner = Controller]()
						{
							const AStrancicePlayerController* Player = Owner.Get();
							const UStranciceGameUserSettings* Settings = Player ? Player->GetStranciceSettings() : nullptr;
							return Settings ? Settings->GetMasterVolume() : 0.0f;
						})
						.OnValueChanged_Lambda([Owner = Controller](float Value)
						{
							if (AStrancicePlayerController* Player = Owner.Get())
							{
								if (UStranciceGameUserSettings* Settings = Player->GetStranciceSettings())
								{
									Settings->SetMasterVolume(Value);
									Player->ApplyMasterVolume();
								}
							}
						})
					]
					+ SVerticalBox::Slot().AutoHeight().Padding(0, 0, 0, 6)
					[
						MenuText(LOCTEXT("Bindings", "Ovládání"), 14, MenuInk, true)
					]
					+ SVerticalBox::Slot().AutoHeight()
					[KeyRows]
					+ SVerticalBox::Slot().AutoHeight().Padding(0, 8, 0, 8)
					[
						MenuText(LOCTEXT("FixedControls", "Myš · rozhlížení    Esc · pauza"), 11, MenuMuted)
					]
					+ SVerticalBox::Slot().AutoHeight()
					[
						MenuButton(LOCTEXT("ResetBindings", "Obnovit výchozí klávesy"), FOnClicked::CreateLambda([this]()
						{
							PendingBinding = NAME_None;
							BindingNotice = FText::GetEmpty();
							if (AStrancicePlayerController* Player = Controller.Get())
							{
								if (UStranciceGameUserSettings* Settings = Player->GetStranciceSettings())
								{
									Settings->ResetBindings();
									Settings->SaveSettings();
									Player->RebuildMappings();
								}
							}
							return FReply::Handled();
						}))
					]
				]
			]
		]
		+ SVerticalBox::Slot().AutoHeight().Padding(0, 7)
		[
			SNew(SBox).MinDesiredHeight(20)
			[
				SNew(STextBlock)
				.ColorAndOpacity(MenuMuted)
				.Text_Lambda([this]() { return BindingNotice; })
			]
		]
		+ SVerticalBox::Slot().AutoHeight()
		[
			MenuButton(LOCTEXT("Back", "Zpět"), FOnClicked::CreateLambda([Owner = Controller]()
			{
				if (AStrancicePlayerController* Player = Owner.Get())
				{
					Player->CloseSettings();
				}
				return FReply::Handled();
			}), true)
		];
}

TSharedRef<SWidget> SStranciceMenu::MakeKeyBindingRow(FName Id, const FText& Label)
{
	return SNew(SHorizontalBox)
		+ SHorizontalBox::Slot().FillWidth(1).VAlign(VAlign_Center)
		[MenuText(Label, 12, MenuInk)]
		+ SHorizontalBox::Slot().AutoWidth()
		[
			SNew(SBox).MinDesiredWidth(152)
			[
				SNew(SButton)
				.ContentPadding(FMargin(8, 3))
				.OnClicked_Lambda([this, Id]()
				{
					PendingBinding = Id;
					BindingNotice = LOCTEXT("WaitingForKey", "Stiskni novou klávesu. Esc zruší změnu.");
					return FReply::Handled().SetUserFocus(AsShared(), EFocusCause::SetDirectly);
				})
				[
					SNew(STextBlock)
					.ColorAndOpacity(MenuInk)
					.Text_Lambda([this, Id]()
					{
						const AStrancicePlayerController* Player = Controller.Get();
						return Player ? Player->KeyFor(Id).GetDisplayName() : FText::GetEmpty();
					})
				]
			]
		];
}

FReply SStranciceMenu::OnPreviewKeyDown(const FGeometry& Geometry, const FKeyEvent& Event)
{
	AStrancicePlayerController* Player = Controller.Get();
	if (!Player)
	{
		return FReply::Unhandled();
	}

	const FKey Key = Event.GetKey();
	if (!PendingBinding.IsNone())
	{
		if (Key == EKeys::Escape)
		{
			BindingNotice = FText::GetEmpty();
			PendingBinding = NAME_None;
		}
		else if (UStranciceGameUserSettings* Settings = Player->GetStranciceSettings();
			Settings && Settings->TrySetBinding(PendingBinding, Key, BindingNotice))
		{
			PendingBinding = NAME_None;
			Settings->SaveSettings();
			Player->RebuildMappings();
		}
		return FReply::Handled();
	}

	if (Key == EKeys::Escape)
	{
		if (Player->GetScreen() == EStranciceScreen::LifeSelection)
		{
			Player->CloseLifeSelection();
			return FReply::Handled();
		}
		if (Player->GetScreen() == EStranciceScreen::Settings)
		{
			Player->CloseSettings();
			return FReply::Handled();
		}
		if (Player->GetScreen() == EStranciceScreen::Pause || Player->GetScreen() == EStranciceScreen::Phone)
		{
			Player->ResumeGame();
			return FReply::Handled();
		}
	}
	if (Key == EKeys::Enter && HasKeyboardFocus() &&
		(Player->GetScreen() == EStranciceScreen::Main || Player->GetScreen() == EStranciceScreen::Pause))
	{
		Player->ResumeGame();
		return FReply::Handled();
	}
	return SCompoundWidget::OnPreviewKeyDown(Geometry, Event);
}

#undef LOCTEXT_NAMESPACE
