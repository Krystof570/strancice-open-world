#include "Life/PoliceSystem.h"
#include "StranciceLifeSave.h"

#if WITH_DEV_AUTOMATION_TESTS
#include "Kismet/GameplayStatics.h"
#include "Misc/AutomationTest.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FStrancicePoliceSystemTest, "Strancice.Life.PoliceSystem",
	EAutomationTestFlags::ApplicationContextMask | EAutomationTestFlags::EngineFilter)

bool FStrancicePoliceSystemTest::RunTest(const FString& Parameters)
{
	using namespace Strancice::Life;

	PoliceSystem Police;
	PatrolUnit Unit;
	Unit.Id = 1;
	Unit.Position = {12.0, 0.0};
	Unit.HomePosition = {12.0, 0.0};
	Unit.Route = {{12.0, 0.0}, {42.0, 0.0}};
	Police.ConfigurePatrols({Unit});

	const VisibilityContext ClearDay{0.006, 1.0, 0.0, true, 42.0};
	const VisibilityContext ThickMist{0.051, 0.64, 0.0, false, 42.0};
	TestTrue(TEXT("Mist reduces effective police sight range"),
		EffectiveSightRangeMetres(ThickMist) < EffectiveSightRangeMetres(ClearDay));

	const std::vector<WitnessSource> BlockedSight{{1, {12.0, 0.0}, true, false}};
	DriverTelemetry Speeding{480.0, 1.0, {0.0, 0.0}, true, true, 76.0, 50.0, false, false, 100};
	for (int32 Step = 0; Step < 5; ++Step)
	{
		Speeding.NowMinute += 1.0 / 60.0;
		TestFalse(TEXT("Blocked LOS prevents automatic detection"),
			Police.Step(Speeding, ClearDay, BlockedSight).bStopInitiated);
	}

	const std::vector<WitnessSource> OpenSight{{1, {12.0, 0.0}, true, true}};
	bool bStopStarted = false;
	for (int32 Step = 0; Step < 4; ++Step)
	{
		Speeding.NowMinute += 1.0 / 60.0;
		bStopStarted |= Police.Step(Speeding, ClearDay, OpenSight).bStopInitiated;
	}
	TestTrue(TEXT("Direct police sight initiates traffic stop"), bStopStarted);

	Speeding.SpeedKmh = 0.0;
	PoliceEventResult Resolved;
	for (int32 Step = 0; Step < 4; ++Step)
	{
		Speeding.NowMinute += 1.0 / 60.0;
		const auto Res = Police.Step(Speeding, ClearDay, OpenSight);
		if (Res.bStopResolved) Resolved = Res;
	}
	TestTrue(TEXT("Stopping resolves traffic stop"), Resolved.bStopResolved);
	TestEqual(TEXT("Serious speeding issues 2200 CZK ticket"), Resolved.FineCzk, 2200);

	auto* Save = NewObject<UStranciceLifeSave>();
	Save->PoliceWarnings = 1;
	Save->PoliceTickets = 2;
	Save->PolicePoints = 5;
	Save->PoliceFinesCzk = 3000;
	TArray<uint8> Bytes;
	if (!TestTrue(TEXT("Serialize save with police record"), UGameplayStatics::SaveGameToMemory(Save, Bytes)))
		return false;
	auto* Loaded = Cast<UStranciceLifeSave>(UGameplayStatics::LoadGameFromMemory(Bytes));
	if (!TestNotNull(TEXT("Deserialize save with police record"), Loaded))
		return false;
	TestEqual(TEXT("Saved police points preserved"), Loaded->PolicePoints, 5);
	TestEqual(TEXT("Saved police fines preserved"), Loaded->PoliceFinesCzk, 3000);
	return true;
}
#endif
