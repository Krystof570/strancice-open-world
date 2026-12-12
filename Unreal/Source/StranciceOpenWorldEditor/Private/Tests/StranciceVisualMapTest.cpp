#if WITH_DEV_AUTOMATION_TESTS

#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Editor.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "FileHelpers.h"
#include "Misc/AutomationTest.h"
#include "Misc/PackageName.h"
#include "Misc/Paths.h"
#include "StranciceVehiclePawn.h"
#include "StranciceWorldAudio.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FStranciceVisualMapTest, "Strancice.Editor.VisualMap",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FStranciceVisualMapTest::RunTest(const FString& Parameters)
{
    const TCHAR* Map = TEXT("/Game/Strancice/Maps/L_Strancice_VisualTest");
    UWorld* World = GEditor->GetEditorWorldContext().World();
    if (!World || World->GetOutermost()->GetName() != Map)
    {
        const FString Filename = FPaths::ConvertRelativePathToFull(
            FPackageName::LongPackageNameToFilename(Map, FPackageName::GetMapPackageExtension()));
        World = UEditorLoadingAndSavingUtils::LoadMap(Filename);
    }
    if (!TestNotNull(TEXT("Visual map was generated"), World))
    {
        return false;
    }

    TSet<FName> RegistryIds;
    TSet<FString> GeneratedLabels;
    int32 CollisionGroups = 0;
    int32 BackgroundGroups = 0;
    int32 TreeCount = 0;
    int32 FurnitureCount = 0;
    int32 DetailPartCount = 0;
    int32 EnvironmentCount = 0;
    int32 CabinPartCount = 0;
    TSet<FName> HouseIds;
    for (TActorIterator<AStaticMeshActor> It(World); It; ++It)
    {
        const AStaticMeshActor& Actor = **It;
        const UStaticMeshComponent* Mesh = Actor.GetStaticMeshComponent();
        if (Actor.ActorHasTag(TEXT("Strancice_Geo_Prototype")))
        {
            ++CollisionGroups;
            TestFalse(TEXT("Original collision shell is invisible"), Mesh->IsVisible());
            TestTrue(TEXT("Original shell still blocks"), Mesh->GetCollisionEnabled() == ECollisionEnabled::QueryAndPhysics);
            continue;
        }
        const bool bBackground = Actor.ActorHasTag(TEXT("StranciceFilteredBackground"));
        const bool bExterior = Actor.ActorHasTag(TEXT("LandmarkExterior"));
        const bool bPart = Actor.ActorHasTag(TEXT("LandmarkPart"));
        const bool bTree = Actor.ActorHasTag(TEXT("MappedTrunk")) || Actor.ActorHasTag(TEXT("EstimatedTree"));
        const bool bFurniture = Actor.ActorHasTag(TEXT("MappedFurniture")) || Actor.ActorHasTag(TEXT("EstimatedFurniture"));
        const bool bEnvironment = Actor.ActorHasTag(TEXT("StranciceEnvironment042"));
        if (!(bBackground || bExterior || bPart || bTree || bFurniture || bEnvironment))
        {
            continue;
        }
        TestFalse(TEXT("Unique generated visual label"), GeneratedLabels.Contains(Actor.GetActorLabel()));
        GeneratedLabels.Add(Actor.GetActorLabel());
        TestTrue(TEXT("Visual mesh is visible"), Mesh->IsVisible());
        TestTrue(TEXT("Collision comes from the original layer"), Mesh->GetCollisionEnabled() == ECollisionEnabled::NoCollision);

        BackgroundGroups += bBackground ? 1 : 0;
        TreeCount += bTree ? 1 : 0;
        FurnitureCount += bFurniture ? 1 : 0;
        DetailPartCount += bPart ? 1 : 0;
        if (bEnvironment)
        {
            ++EnvironmentCount;
            if (Actor.ActorHasTag(TEXT("LipaCabin")))
            {
                ++CabinPartCount;
                TestNotNull(TEXT("Cabin part is attached to the car"), Cast<AStranciceVehiclePawn>(Actor.GetAttachParentActor()));
            }
            for (const FName Tag : Actor.Tags)
            {
                if (Tag.ToString().StartsWith(TEXT("RUIAN_")))
                {
                    TestFalse(TEXT("One residential exterior per RÚIAN shell ID"), HouseIds.Contains(Tag));
                    HouseIds.Add(Tag);
                }
            }
        }
        if (bExterior)
        {
            TestTrue(TEXT("Landmark keeps a unit actor scale"), Actor.GetActorScale3D().Equals(FVector::OneVector));
            TestTrue(TEXT("Landmark keeps its authored orientation"), Actor.GetActorRotation().IsNearlyZero());
            for (const FName Tag : Actor.Tags)
            {
                if (Tag.ToString().StartsWith(TEXT("RUIAN_")))
                {
                    RegistryIds.Add(Tag);
                }
            }
        }
        if (bTree && TestNotNull(TEXT("Tree has a static mesh"), Mesh->GetStaticMesh()))
        {
            TestEqual(TEXT("Authored tree LODs are loaded"), Mesh->GetStaticMesh()->GetNumLODs(), 2);
        }
    }

    TestEqual(TEXT("All original shell groups supply collision"), CollisionGroups, 19);
    TestTrue(TEXT("Filtered background is visible"), BackgroundGroups > 0);
    TestEqual(TEXT("Seven registered exteriors"), RegistryIds.Num(), 7);
    TestEqual(TEXT("Schodiště a oba přístřešky"), DetailPartCount, 3);
    TestEqual(TEXT("All surveyed or estimated trees are placed"), TreeCount, 8);
    TestEqual(TEXT("Four reference furniture placements"), FurnitureCount, 4);
    TestEqual(TEXT("Twelve V0.4.2 registered houses"), HouseIds.Num(), 12);
    TestEqual(TEXT("All V0.4.2 visual actors are placed"), EnvironmentCount, 59);
    TestEqual(TEXT("Cabin shell, doors and steering wheel"), CabinPartCount, 6);

    const FCollisionQueryParams Trace(SCENE_QUERY_STAT(StranciceVisualMap), true);
    FHitResult RoofHit;
    const bool bRoofHit = World->LineTraceSingleByChannel(RoofHit, FVector(83933.54, 93558.74, 1500),
        FVector(83933.54, 93558.74, -1500), ECC_Visibility, Trace);
    TestTrue(TEXT("Sokolovna roof still uses original mesh collision"), bRoofHit
        && RoofHit.GetActor() && RoofHit.GetActor()->GetActorLabel().Contains(TEXT("Strancice_Geo_Prototype_Sokolovna")));

    int32 VehicleCount = 0;
    for (TActorIterator<AStranciceVehiclePawn> It(World); It; ++It)
    {
        ++VehicleCount;
        const USkeletalMesh* SkeletalMesh = It->GetMesh()->GetSkeletalMeshAsset();
        TestTrue(TEXT("Lipa 1.6 exterior is assigned"),
            SkeletalMesh && SkeletalMesh->GetFName() == TEXT("SK_Lipa_16"));
        TestTrue(TEXT("Lipa preserves the four Chaos wheel centers and chassis"), It->HasUsableVehicleSetup());
        TestTrue(TEXT("Lipa driver view is configured"), It->HasCabinView());
    }
    TestEqual(TEXT("One player vehicle"), VehicleCount, 1);

    int32 AudioCount = 0;
    for (TActorIterator<AStranciceWorldAudio> It(World); It; ++It)
    {
        ++AudioCount;
        TestTrue(TEXT("Outdoor loop and all eight mono effects are assigned"), It->HasCompleteAudio());
    }
    TestEqual(TEXT("One world audio setup"), AudioCount, 1);
    return true;
}

#endif
