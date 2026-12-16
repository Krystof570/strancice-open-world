#include "StranciceHUD.h"

#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "Engine/Texture2D.h"
#include "StranciceInformationPoint.h"
#include "StrancicePlayerController.h"
#include "StranciceVehiclePawn.h"

namespace
{
const FLinearColor HudPanel(0.013f, 0.027f, 0.033f, 0.93f);
const FLinearColor HudPaper(0.92f, 0.95f, 0.96f);
const FLinearColor HudAccent(0.26f, 0.88f, 0.71f);
constexpr double CenterMinX = 65300.0;
constexpr double CenterMinY = 79300.0;
constexpr double CenterExtent = 50000.0;
}

void AStranciceHUD::BeginPlay()
{
	Super::BeginPlay();
	CenterMap = LoadObject<UTexture2D>(nullptr, TEXT("/Game/Strancice/Geo/Map/T_StranciceMinimap.T_StranciceMinimap"),
		nullptr, LOAD_NoWarn);
}

void AStranciceHUD::DrawHUD()
{
	Super::DrawHUD();
	const AStrancicePlayerController* Player = Cast<AStrancicePlayerController>(GetOwningPlayerController());
	if (!Canvas || !Player || Player->GetScreen() != EStranciceScreen::None)
	{
		return;
	}
	DrawMinimap(*Player);
	DrawDriving(*Player);
	DrawInteraction(*Player);
	const FText Life = Player->LifeStatus();
	if (!Life.IsEmpty())
		DrawText(Life.ToString(), HudPaper, 20.f, 24.f, GEngine->GetSmallFont(), 1.f);
}

FVector2D AStranciceHUD::MapUV(const FVector& WorldLocation)
{
	return FVector2D(
		FMath::Clamp((WorldLocation.X - CenterMinX) / CenterExtent, 0.0, 1.0),
		FMath::Clamp((WorldLocation.Y - CenterMinY) / CenterExtent, 0.0, 1.0));
}

void AStranciceHUD::DrawMinimap(const AStrancicePlayerController& Player)
{
	const float ViewWidth = Canvas->ClipX;
	const float ViewHeight = Canvas->ClipY;
	const bool bExpanded = Player.IsMapExpanded();
	const float Size = bExpanded ? FMath::Min(ViewWidth * 0.65f, ViewHeight * 0.70f) :
		FMath::Clamp(ViewHeight * 0.25f, 118.0f, 222.0f);
	const float Left = bExpanded ? (ViewWidth - Size) * 0.5f : 20.0f;
	const float Top = bExpanded ? (ViewHeight - Size) * 0.45f : ViewHeight - Size - 48.0f;

	DrawRect(HudPanel, Left - 5, Top - 23, Size + 10, Size + 48);
	DrawText(TEXT("CENTRUM · 500 m"), HudPaper, Left, Top - 19, GEngine->GetSmallFont(), 0.85f);
	if (CenterMap)
	{
		DrawTexture(CenterMap, Left, Top, Size, Size, 0, 0, 1, 1, FLinearColor::White, BLEND_Opaque);
		if (const APawn* Pawn = Player.GetPawn())
		{
			const FVector2D UV = MapUV(Pawn->GetActorLocation());
			const FVector2D Position(Left + UV.X * Size, Top + UV.Y * Size);
			const double Heading = FMath::DegreesToRadians(Pawn->GetActorRotation().Yaw);
			const FVector2D Forward(FMath::Cos(Heading), FMath::Sin(Heading));
			const FVector2D Perpendicular(-Forward.Y, Forward.X);
			const FVector2D Tip = Position + Forward * 9;
			const FVector2D Tail = Position - Forward * 5;
			DrawLine(Tail.X, Tail.Y, Tip.X, Tip.Y, HudPanel, 7.0f);
			DrawLine(Tail.X, Tail.Y, Tip.X, Tip.Y, HudAccent, 3.2f);
			for (double Side : {-1.0, 1.0})
			{
				const FVector2D Cathetus = Tail + Perpendicular * (Side * 4);
				DrawLine(Cathetus.X, Cathetus.Y, Tip.X, Tip.Y, HudPanel, 5.0f);
				DrawLine(Cathetus.X, Cathetus.Y, Tip.X, Tip.Y, HudAccent, 2.0f);
			}
		}
		if (Player.IsPoliceAlertActive())
		{
			const FLinearColor PoliceBlue(0.24f, 0.56f, 0.98f);
			for (const FVector& PatrolCm : Player.LifePolicePatrolLocations())
			{
				const FVector2D PatrolUV = MapUV(PatrolCm);
				const FVector2D PatrolPos(Left + PatrolUV.X * Size, Top + PatrolUV.Y * Size);
				DrawRect(HudPanel, PatrolPos.X - 5.f, PatrolPos.Y - 5.f, 10.f, 10.f);
				DrawRect(PoliceBlue, PatrolPos.X - 3.f, PatrolPos.Y - 3.f, 6.f, 6.f);
			}
		}
	}
	else
	{
		DrawText(TEXT("Mapa není dostupná."), HudPaper, Left + 8, Top + 12, GEngine->GetSmallFont());
	}
	DrawText(TEXT("S ↑"), HudPaper, Left + Size - 26, Top - 20, GEngine->GetSmallFont(), 0.9f);
	DrawText(TEXT("© OpenStreetMap · ČÚZK"), HudPaper, Left, Top + Size + 4, GEngine->GetSmallFont(), 0.74f);

	if (bExpanded)
	{
		const FString MapKey = Player.KeyFor(TEXT("Map")).GetDisplayName().ToString();
		DrawCenteredCaption(FString::Printf(TEXT("[%s] Zmenšit mapu"), *MapKey),
			Top + Size + 42, HudPaper);
	}
}

void AStranciceHUD::DrawDriving(const AStrancicePlayerController& Player)
{
	const AStranciceVehiclePawn* Vehicle = Player.GetDrivenVehicle();
	if (!Vehicle)
	{
		return;
	}

	const float Left = Canvas->ClipX - 158.0f;
	const float Top = Canvas->ClipY - 103.0f;
	const FString Speed = FString::Printf(TEXT("%d"), FMath::RoundToInt(FMath::Abs(Vehicle->GetSpeedKmh())));
	DrawRect(HudPanel, Left, Top, 137.0f, 70.0f);
	DrawRect(HudAccent, Left, Top, 137.0f, 2.0f);
	DrawText(Speed, HudPaper, Left + 14, Top + 12, GEngine->GetLargeFont(), 1.05f);
	DrawText(TEXT("km/h"), HudPaper, Left + 93, Top + 42, GEngine->GetSmallFont(), 0.9f);
}

void AStranciceHUD::DrawInteraction(const AStrancicePlayerController& Player)
{
	if (Player.IsMapExpanded())
	{
		return;
	}
	if (const AStranciceInformationPoint* Point = Player.GetOpenInformationPoint())
	{
		const float Width = FMath::Min(430.0f, Canvas->ClipX * 0.6f);
		const float Left = (Canvas->ClipX - Width) * 0.5f;
		const float Top = Canvas->ClipY * 0.14f;
		TArray<FString> Words;
		Point->Description.ToString().ParseIntoArrayWS(Words);
		TArray<FString> Lines;
		FString Line;
		for (const FString& Word : Words)
		{
			const FString Candidate = Line.IsEmpty() ? Word : Line + TEXT(" ") + Word;
			float TextWidth;
			float TextHeight;
			GetTextSize(Candidate, TextWidth, TextHeight, GEngine->GetSmallFont(), 1.0f);
			if (TextWidth > Width - 28.0f && !Line.IsEmpty())
			{
				Lines.Add(Line);
				Line = Word;
			}
			else
			{
				Line = Candidate;
			}
		}
		Lines.Add(Line);
		DrawRect(HudPanel, Left, Top, Width, 50.0f + Lines.Num() * 18.0f);
		DrawRect(HudAccent, Left, Top, Width, 2.0f);
		DrawText(Point->PointName.ToString(), HudPaper, Left + 14, Top + 12, GEngine->GetMediumFont());
		for (int32 Index = 0; Index < Lines.Num(); ++Index)
		{
			DrawText(Lines[Index], HudPaper, Left + 14, Top + 42 + Index * 18, GEngine->GetSmallFont());
		}
	}

	const FText Notice = Player.GetNotice();
	if (!Notice.IsEmpty())
	{
		DrawCenteredCaption(Notice.ToString(), Canvas->ClipY - 101, HudAccent);
	}
	const FText Prompt = Player.GetInteractionPrompt();
	if (!Prompt.IsEmpty())
	{
		DrawCenteredCaption(Prompt.ToString(), Canvas->ClipY - 66, HudPaper);
	}
}

void AStranciceHUD::DrawCenteredCaption(const FString& Caption, float Y, const FLinearColor& Color)
{
	float TextWidth;
	float TextHeight;
	GetTextSize(Caption, TextWidth, TextHeight, GEngine->GetSmallFont(), 1.0f);
	const float Left = (Canvas->ClipX - TextWidth) * 0.5f;
	DrawRect(HudPanel, Left - 11.0f, Y - 5.0f, TextWidth + 22.0f, TextHeight + 10.0f);
	DrawText(Caption, Color, Left, Y, GEngine->GetSmallFont());
}
