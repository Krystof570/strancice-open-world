#if WITH_DEV_AUTOMATION_TESTS

#include "Components/SplineComponent.h"
#include "Editor.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/Texture2D.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "FileHelpers.h"
#include "GameFramework/PlayerStart.h"
#include "Landscape.h"
#include "Misc/AutomationTest.h"
#include "Misc/PackageName.h"
#include "Misc/Paths.h"
#include "StranciceRoadSpline.h"
#include "StranciceVehiclePawn.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FStrancicePlayableMapTest, "Strancice.Editor.PlayableMap",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FStrancicePlayableMapTest::RunTest(const FString& Parameters)
{
    const TCHAR* Map = TEXT("/Game/Strancice/Maps/L_Strancice_GeoTest");
    UWorld* World = GEditor->GetEditorWorldContext().World();
    if (!World || World->GetOutermost()->GetName() != Map)
    {
        const FString Filename = FPaths::ConvertRelativePathToFull(
            FPackageName::LongPackageNameToFilename(Map, FPackageName::GetMapPackageExtension()));
        World = UEditorLoadingAndSavingUtils::LoadMap(Filename);
    }
    if (!TestNotNull(TEXT("The generated map opens"), World))
    {
        return false;
    }
    TestNotNull(TEXT("World Partition"), World->GetWorldPartition());
    TActorIterator<ALandscape> Terrain(World);
    if (!Terrain)
    {
        AddError(TEXT("No loaded landscape in the detail map"));
        return false;
    }
    TestTrue(TEXT("Detail Landscape is anchored north-west"),
        Terrain->GetActorLocation().Equals(FVector(65300, 79300, 0), 0.1));
    ++Terrain;
    TestFalse(TEXT("Only one Landscape is loaded"), static_cast<bool>(Terrain));

    const FCollisionQueryParams Trace(SCENE_QUERY_STAT(StranciceMapSmoke), true);
    int32 StartCount = 0;
    for (TActorIterator<APlayerStart> It(World); It; ++It)
    {
        const FVector Position = It->GetActorLocation();
        FHitResult Floor;
        TestTrue(FString::Printf(TEXT("Ground under %s"), *It->GetName()),
            World->LineTraceSingleByChannel(Floor, Position, Position - FVector(0, 0, 200), ECC_Visibility, Trace));
        TestFalse(FString::Printf(TEXT("Clear spawn %s"), *It->GetName()),
            World->OverlapBlockingTestByChannel(Position, FQuat::Identity, ECC_Pawn,
                FCollisionShape::MakeCapsule(34.0f, 89.0f), Trace));
        ++StartCount;
    }
    TestTrue(TEXT("At least three player starts"), StartCount >= 3);

    int32 CarCount = 0;
    for (TActorIterator<AStranciceVehiclePawn> Car(World); Car; ++Car)
    {
        const FVector Position = Car->GetActorLocation();
        FCollisionQueryParams FloorQuery = Trace;
        FloorQuery.AddIgnoredActor(*Car);
        FHitResult Floor;
        TestTrue(TEXT("Parking surface under the car"),
            World->LineTraceSingleByChannel(Floor, Position, Position - FVector(0, 0, 100), ECC_Visibility, FloorQuery));
        TestTrue(TEXT("Skeletal, chassis and wheel setup"), Car->HasUsableVehicleSetup());
        ++CarCount;
    }
    TestEqual(TEXT("One authored car"), CarCount, 1);

    static const TCHAR* OrderedKeys[] = {
        TEXT("roads:122861819:0"), TEXT("roads:375925637:0"), TEXT("roads:1525239669:0"),
        TEXT("roads:171880192:0"), TEXT("roads:706995357:0"), TEXT("roads:375928033:0"),
        TEXT("roads:375928035:0"), TEXT("roads:129004600:0")
    };
    TMap<FString, const AStranciceRoadSpline*> Edges;
    for (TActorIterator<AStranciceRoadSpline> Road(World); Road; ++Road)
    {
        if (Edges.Contains(Road->FeatureKey))
        {
            AddError(FString::Printf(TEXT("Duplicate road %s"), *Road->FeatureKey));
        }
        Edges.Add(Road->FeatureKey, *Road);
    }
    for (int32 Index = 0; Index < UE_ARRAY_COUNT(OrderedKeys); ++Index)
    {
        const AStranciceRoadSpline* Edge = Edges.FindRef(OrderedKeys[Index]);
        const FString NextKey = OrderedKeys[(Index + 1) % UE_ARRAY_COUNT(OrderedKeys)];
        const AStranciceRoadSpline* Next = Edges.FindRef(NextKey);
        if (!TestNotNull(OrderedKeys[Index], Edge) || !TestNotNull(NextKey, Next))
        {
            continue;
        }
        const int32 LastPoint = Edge->Centerline->GetNumberOfSplinePoints() - 1;
        const FVector End = Edge->Centerline->GetLocationAtSplinePoint(LastPoint, ESplineCoordinateSpace::World);
        const FVector Start = Next->Centerline->GetLocationAtSplinePoint(0, ESplineCoordinateSpace::World);
        TestTrue(TEXT("Route edge connects to its successor"),
            FVector::Dist2D(End, Start) <= 7.5 && Edge->EndConnections.Contains(NextKey));
        const FVector Point = Edge->Centerline->GetLocationAtDistanceAlongSpline(
            Edge->Centerline->GetSplineLength() * .5f, ESplineCoordinateSpace::World);
        FHitResult Surface;
        const bool bHit = World->LineTraceSingleByChannel(
            Surface, Point + FVector(0, 0, 150), Point - FVector(0, 0, 30), ECC_Visibility, Trace);
        TestTrue(TEXT("A collision mesh covers the centreline"), bHit && Cast<AStaticMeshActor>(Surface.GetActor()));
    }

    FHitResult Roof;
    const FVector Sokolovna(83933.54, 93558.74, 0);
    const bool bRoofHit = World->LineTraceSingleByChannel(
        Roof, Sokolovna + FVector(0, 0, 1500), Sokolovna - FVector(0, 0, 1500), ECC_Visibility, Trace);
    TestTrue(TEXT("Sokolovna roof has per-triangle collision"),
        bRoofHit && Roof.GetActor() && Roof.GetActor()->GetActorLabel().Contains(TEXT("Sokolovna")));

    const UTexture2D* MapTexture = LoadObject<UTexture2D>(nullptr,
        TEXT("/Game/Strancice/Geo/Map/T_StranciceMinimap.T_StranciceMinimap"));
    return TestNotNull(TEXT("Generated minimap"), MapTexture);
}

#endif
