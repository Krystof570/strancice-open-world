#if WITH_DEV_AUTOMATION_TESTS

#include "Editor.h"
#include "Engine/SkeletalMesh.h"
#include "EngineUtils.h"
#include "FileHelpers.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/AutomationTest.h"
#include "Misc/CommandLine.h"
#include "Misc/PackageName.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "StranciceBicycle.h"
#include "StranciceLifeSave.h"
#include "StranciceMeshImportLibrary.h"
#include "StrancicePlayerVisual.h"
#include "StranciceTransitPreview.h"
#include "StranciceVehiclePawn.h"
#include "StranciceWorldAudio.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FStranciceCompleteIntegrationTest, "Strancice.Editor.CompleteIntegration",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FStranciceCompleteIntegrationTest::RunTest(const FString& Parameters)
{
    if (!FParse::Param(FCommandLine::Get(), TEXT("StranciceAuditComplete"))) return true;
    const TCHAR* Map = TEXT("/Game/Strancice/Maps/L_Strancice_CompleteWorld");
    const FString Filename = FPaths::ConvertRelativePathToFull(
        FPackageName::LongPackageNameToFilename(Map, FPackageName::GetMapPackageExtension()));
    UWorld* World = UEditorLoadingAndSavingUtils::LoadMap(Filename);
    if (!TestNotNull(TEXT("Complete World map"), World)) return false;

    int32 PlayerCarCount = 0;
    const TArray<FName> Morphs{ TEXT("dmg_front_bumper"), TEXT("dmg_rear_bumper"), TEXT("dmg_hood"), TEXT("dmg_roof"),
        TEXT("dmg_door_fl"), TEXT("dmg_door_fr"), TEXT("dmg_door_rl"), TEXT("dmg_door_rr"),
        TEXT("dmg_fender_fl"), TEXT("dmg_fender_fr"), TEXT("dmg_fender_rl"), TEXT("dmg_fender_rr") };
    for (TActorIterator<AStranciceVehiclePawn> It(World); It; ++It)
    {
        ++PlayerCarCount;
        TestTrue(TEXT("Lipa remains a usable initial car"), It->HasUsableVehicleSetup());
        TestEqual(TEXT("Six selectable fleet models"), It->GetFleetModels().Num(), 6);
        for (const auto& Pair : It->GetFleetModels())
            TestTrue(*FString::Printf(TEXT("%s keeps 12 morphs on all LODs"), *Pair.Key.ToString()),
                UStranciceMeshImportLibrary::ValidateFleetMorphs(Pair.Value.Body.LoadSynchronous(), Morphs, 3));
    }
    TestEqual(TEXT("Single physical player car"), PlayerCarCount, 1);
    int32 ArtCount = 0;
    for (TActorIterator<AStrancicePlayerVisual> It(World); It; ++It)
    {
        ++ArtCount;
        TestEqual(TEXT("Six traffic meshes"), It->TrafficMeshes.Num(), 6);
        TestEqual(TEXT("Eleven character profiles"), It->ResidentMeshes.Num(), 11);
        TestEqual(TEXT("Nine resident clips"), It->ResidentClips.Num(), 9);
    }
    TestEqual(TEXT("Single resident library"), ArtCount, 1);
    int32 Bikes = 0, Transit = 0, Audio = 0;
    for (TActorIterator<AStranciceBicycle> It(World); It; ++It) ++Bikes;
    for (TActorIterator<AStranciceTransitPreview> It(World); It; ++It) ++Transit;
    for (TActorIterator<AStranciceWorldAudio> It(World); It; ++It)
        Audio += It->GetLivingBankSize();
    TestEqual(TEXT("Two bicycles"), Bikes, 2);
    TestEqual(TEXT("Pomezi and three-car Vltava previews"), Transit, 2);
    TestEqual(TEXT("27 Work sound assets"), Audio, 27);

    auto* Save = NewObject<UStranciceLifeSave>();
    Save->Scenario = TEXT("student_15");
    Save->VehicleModel = TEXT("Jiskra_City");
    Save->FleetConditions.FindOrAdd(TEXT("Jiskra_City")).Parts.Add(TEXT("engine"), 61);
    Save->FleetConditions.FindOrAdd(TEXT("Atlas_Cargo")).Parts.Add(TEXT("engine"), 88);
    TArray<uint8> Bytes;
    if (!TestTrue(TEXT("Serialize example life save"), UGameplayStatics::SaveGameToMemory(Save, Bytes))) return false;
    auto* Loaded = Cast<UStranciceLifeSave>(UGameplayStatics::LoadGameFromMemory(Bytes));
    if (!TestNotNull(TEXT("Read life save"), Loaded)) return false;
    TestEqual(TEXT("Saved selected vehicle"), Loaded->VehicleModel, FName(TEXT("Jiskra_City")));
    TestEqual(TEXT("Saved student scenario"), Loaded->Scenario, FString(TEXT("student_15")));
    TestEqual(TEXT("Jiskra condition survives save"), Loaded->FleetConditions.FindRef(TEXT("Jiskra_City")).Parts.FindRef(TEXT("engine")), 61);
    TestEqual(TEXT("Atlas condition stays separate"), Loaded->FleetConditions.FindRef(TEXT("Atlas_Cargo")).Parts.FindRef(TEXT("engine")), 88);
    return true;
}

#endif
