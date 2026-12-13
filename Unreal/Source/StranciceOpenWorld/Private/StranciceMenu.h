#pragma once

#include "CoreMinimal.h"
#include "Widgets/SCompoundWidget.h"

class AStrancicePlayerController;
enum class EStranciceScreen : uint8;

class SStranciceMenu : public SCompoundWidget
{
public:
	SLATE_BEGIN_ARGS(SStranciceMenu) {}
		SLATE_ARGUMENT(AStrancicePlayerController*, Controller)
	SLATE_END_ARGS()

	void Construct(const FArguments& InArgs);
	void Show(EStranciceScreen InScreen);
	virtual bool SupportsKeyboardFocus() const override { return true; }
	virtual FReply OnPreviewKeyDown(const FGeometry& Geometry, const FKeyEvent& Event) override;

private:
	TWeakObjectPtr<AStrancicePlayerController> Controller;
	FName PendingBinding;
	FText BindingNotice;

	TSharedRef<SWidget> MakeMainPanel(bool bPaused);
	TSharedRef<SWidget> MakeLifePanel();
	TSharedRef<SWidget> MakePhonePanel();
	TSharedRef<SWidget> MakeSettingsPanel();
	TSharedRef<SWidget> MakeKeyBindingRow(FName Id, const FText& Label);
};
