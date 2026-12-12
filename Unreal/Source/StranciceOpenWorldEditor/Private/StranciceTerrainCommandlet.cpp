#include "StranciceTerrainCommandlet.h"

#include "AssetRegistry/AssetRegistryModule.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/SkyLightComponent.h"
#include "Editor.h"
#include "Engine/DirectionalLight.h"
#include "Engine/ExponentialHeightFog.h"
#include "Engine/PostProcessVolume.h"
#include "Engine/SkyAtmosphere.h"
#include "Engine/SkyLight.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "FileHelpers.h"
#include "HAL/FileManager.h"
#include "Landscape.h"
#include "LandscapeEdit.h"
#include "LandscapeHeightfieldCollisionComponent.h"
#include "LandscapeInfo.h"
#include "Materials/Material.h"
#include "Materials/MaterialExpressionConstant.h"
#include "Materials/MaterialExpressionConstant3Vector.h"
#include "Misc/FileHelper.h"
#include "Misc/PackageName.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "UObject/Package.h"
#include "UObject/UObjectGlobals.h"
#include "WorldPartition/WorldPartition.h"

DEFINE_LOG_CATEGORY_STATIC(LogStranciceTerrain, Log, All);

namespace
{
constexpr int32 SubsectionsPerAxis = 2;
constexpr int32 SubsectionQuads = 63;
constexpr double VerticalScale = 25.0;
constexpr uint16 ZeroSample = 32768;
constexpr double PositionToleranceCm = 0.1;

struct FTerrainRegion
{
    const TCHAR* MapName;
    const TCHAR* Filename;
    int32 Samples;
    double ExtentCm;
    FVector NorthWestCm;

    double SpacingCm() const { return ExtentCm / (Samples - 1); }
    int32 ComponentsPerAxis() const { return (Samples - 1) / (SubsectionsPerAxis * SubsectionQuads); }
};

const FTerrainRegion Detail = {
    TEXT("L_Strancice_GeoTest"), TEXT("Centrum_500m_UE16.r16"), 505, 50000.0, FVector(65300, 79300, 0)
};
const FTerrainRegion Visual = {
    TEXT("L_Strancice_VisualTest"), Detail.Filename, Detail.Samples, Detail.ExtentCm, Detail.NorthWestCm
};
const FTerrainRegion Wide = {
    TEXT("L_Strancice_WideTest"), TEXT("Strancice_2016m_UE16.r16"), 1009, 201600.0, FVector::ZeroVector
};

bool ReadR16(const FTerrainRegion& Region, const FString& GeoRoot, TArray<uint16>& Samples)
{
    const FString Filename = GeoRoot / Region.Filename;
    TArray<uint8> Bytes;
    const int32 Count = Region.Samples * Region.Samples;
    if (!FFileHelper::LoadFileToArray(Bytes, *Filename) || Bytes.Num() != Count * 2)
    {
        UE_LOG(LogStranciceTerrain, Error, TEXT("Expected %d little-endian uint16 samples in %s"), Count, *Filename);
        return false;
    }

    Samples.SetNumUninitialized(Count);
    for (int32 Index = 0; Index < Count; ++Index)
    {
        Samples[Index] = static_cast<uint16>(Bytes[Index * 2] | (Bytes[Index * 2 + 1] << 8));
    }
    return true;
}

UMaterial* GetGroundMaterial()
{
    static const TCHAR* PackageName = TEXT("/Game/Strancice/Geo/Materials/M_GroundPreview");
    static const TCHAR* AssetName = TEXT("M_GroundPreview");
    if (FPackageName::DoesPackageExist(PackageName))
    {
        return LoadObject<UMaterial>(nullptr, *(FString(PackageName) + TEXT(".") + AssetName));
    }

    UPackage* Package = CreatePackage(PackageName);
    UMaterial* Material = NewObject<UMaterial>(Package, FName(AssetName), RF_Public | RF_Standalone);
    UMaterialExpressionConstant3Vector* Color = NewObject<UMaterialExpressionConstant3Vector>(Material);
    Color->Constant = FLinearColor(0.10f, 0.13f, 0.05f);
    Color->MaterialExpressionEditorX = -360;
    Material->GetExpressionCollection().AddExpression(Color);
    Material->GetEditorOnlyData()->BaseColor.Connect(0, Color);

    UMaterialExpressionConstant* Roughness = NewObject<UMaterialExpressionConstant>(Material);
    Roughness->R = 0.88f;
    Roughness->MaterialExpressionEditorX = -360;
    Roughness->MaterialExpressionEditorY = 180;
    Material->GetExpressionCollection().AddExpression(Roughness);
    Material->GetEditorOnlyData()->Roughness.Connect(0, Roughness);

    Material->PostEditChange();
    FAssetRegistryModule::AssetCreated(Material);
    Material->MarkPackageDirty();
    return Material;
}

bool AddDaylight(UWorld& World, bool bVisual)
{
    const FRotator SunRotation = bVisual ? FRotator(-42, -58, 0) : FRotator(-34, -42, 0);
    ADirectionalLight* Sun = World.SpawnActor<ADirectionalLight>(FVector::ZeroVector, SunRotation);
    ASkyAtmosphere* Atmosphere = World.SpawnActor<ASkyAtmosphere>();
    ASkyLight* Sky = World.SpawnActor<ASkyLight>();
    AExponentialHeightFog* Fog = World.SpawnActor<AExponentialHeightFog>();
    if (!Sun || !Atmosphere || !Sky || !Fog)
    {
        return false;
    }

    Sun->SetActorLabel(TEXT("Strancice - slunce"));
    UDirectionalLightComponent* SunComponent = CastChecked<UDirectionalLightComponent>(Sun->GetLightComponent());
    SunComponent->SetMobility(EComponentMobility::Movable);
    SunComponent->SetIntensity(bVisual ? 62000.0f : 72000.0f);
    SunComponent->SetAtmosphereSunLight(true);
    Atmosphere->SetActorLabel(TEXT("Strancice - atmosfera"));

    Sky->SetActorLabel(TEXT("Strancice - obloha"));
    Sky->GetLightComponent()->SetMobility(EComponentMobility::Movable);
    Sky->GetLightComponent()->SetRealTimeCaptureEnabled(true);
    Fog->SetActorLabel(TEXT("Strancice - opar"));
    Fog->GetComponent()->SetFogDensity(bVisual ? 0.003f : 0.004f);
    if (bVisual)
    {
        APostProcessVolume* Post = World.SpawnActor<APostProcessVolume>();
        if (!Post)
        {
            return false;
        }
        Post->SetActorLabel(TEXT("Strancice - denni expozice"));
        Post->bUnbound = true;
        FPostProcessSettings& Settings = Post->Settings;
        Settings.bOverride_AutoExposureMethod = true;
        Settings.AutoExposureMethod = AEM_Histogram;
        Settings.bOverride_AutoExposureMinBrightness = true;
        Settings.AutoExposureMinBrightness = 8.0f;
        Settings.bOverride_AutoExposureMaxBrightness = true;
        Settings.AutoExposureMaxBrightness = 14.0f;
        Settings.bOverride_AutoExposureBias = true;
        Settings.AutoExposureBias = -0.15f;
        Settings.bOverride_BloomIntensity = true;
        Settings.BloomIntensity = 0.22f;
        Settings.bOverride_MotionBlurAmount = true;
        Settings.MotionBlurAmount = 0.0f;
    }
    return true;
}

void LogControlPoint(const FTerrainRegion& Region, const FTransform& Transform, const TArray<uint16>& Samples,
    const TCHAR* Name, const FVector2D& WorldCm)
{
    const int32 X = FMath::Clamp(FMath::RoundToInt((WorldCm.X - Region.NorthWestCm.X) / Region.SpacingCm()),
        0, Region.Samples - 1);
    const int32 Y = FMath::Clamp(FMath::RoundToInt((WorldCm.Y - Region.NorthWestCm.Y) / Region.SpacingCm()),
        0, Region.Samples - 1);
    const uint16 Sample = Samples[Y * Region.Samples + X];
    const FVector Vertex = Transform.TransformPosition(FVector(X, Y, (static_cast<int32>(Sample) - ZeroSample) / 128.0));
    UE_LOG(LogStranciceTerrain, Display,
        TEXT("%s %s: target=(%.3f,%.3f) cm, nearest vertex (%d,%d)=(%.3f,%.3f,%.3f) cm, offset=(%.3f,%.3f) cm, H=%.6f m Bpv"),
        Region.MapName, Name, WorldCm.X, WorldCm.Y, X, Y, Vertex.X, Vertex.Y, Vertex.Z,
        Vertex.X - WorldCm.X, Vertex.Y - WorldCm.Y, 425.0 + Vertex.Z / 100.0);
}

bool ValidateTerrain(UWorld& World, const FTerrainRegion& Region, const TArray<uint16>& Expected)
{
    if (!World.GetWorldPartition())
    {
        UE_LOG(LogStranciceTerrain, Error, TEXT("%s has no World Partition"), Region.MapName);
        return false;
    }

    TActorIterator<ALandscape> Landscapes(&World);
    if (!Landscapes)
    {
        UE_LOG(LogStranciceTerrain, Error, TEXT("%s has no loaded Landscape"), Region.MapName);
        return false;
    }
    ALandscape* Landscape = *Landscapes;
    ++Landscapes;
    if (Landscapes)
    {
        UE_LOG(LogStranciceTerrain, Error, TEXT("%s contains multiple loaded Landscapes"), Region.MapName);
        return false;
    }

    ULandscapeInfo* Info = Landscape->GetLandscapeInfo();
    const int32 Last = Region.Samples - 1;
    int32 MinX = 0;
    int32 MinY = 0;
    int32 MaxX = 0;
    int32 MaxY = 0;
    if (!Info || !Info->GetLandscapeExtent(MinX, MinY, MaxX, MaxY) || MinX != 0 || MinY != 0 || MaxX != Last || MaxY != Last)
    {
        UE_LOG(LogStranciceTerrain, Error, TEXT("%s has unexpected Landscape grid (%d,%d) to (%d,%d)"),
            Region.MapName, MinX, MinY, MaxX, MaxY);
        return false;
    }

    const FTransform Transform = Landscape->LandscapeActorToWorld();
    const FVector NorthWest = Transform.TransformPosition(FVector::ZeroVector);
    const FVector SouthEast = Transform.TransformPosition(FVector(Last, Last, 0));
    const FVector ExpectedSouthEast = Region.NorthWestCm + FVector(Region.ExtentCm, Region.ExtentCm, 0);
    const FVector ExpectedScale(Region.SpacingCm(), Region.SpacingCm(), VerticalScale);
    if (!NorthWest.Equals(Region.NorthWestCm, PositionToleranceCm) || !SouthEast.Equals(ExpectedSouthEast, PositionToleranceCm)
        || !Transform.GetScale3D().Equals(ExpectedScale, 0.00001) || !Transform.GetRotation().IsIdentity())
    {
        UE_LOG(LogStranciceTerrain, Error, TEXT("%s transform differs from geodata, NW=%s SE=%s scale=%s"),
            Region.MapName, *NorthWest.ToString(), *SouthEast.ToString(), *Transform.GetScale3D().ToString());
        return false;
    }

    // Read the combined Landscape texture, with no edit layer selected and no GPU upload.
    FLandscapeEditDataInterface LandscapeData(Info, FGuid(), false);
    TArray<uint16> Actual;
    Actual.Init(0, Expected.Num());
    LandscapeData.GetHeightDataFast(0, 0, Last, Last, Actual.GetData(), Region.Samples, nullptr, nullptr);
    for (int32 Index = 0; Index < Actual.Num(); ++Index)
    {
        if (Actual[Index] != Expected[Index])
        {
            UE_LOG(LogStranciceTerrain, Error, TEXT("%s mismatched R16 vertex (%d,%d), expected %u actual %u"),
                Region.MapName, Index % Region.Samples, Index / Region.Samples, uint32(Expected[Index]), uint32(Actual[Index]));
            return false;
        }
    }

    TInlineComponentArray<ULandscapeHeightfieldCollisionComponent*> Collision;
    Landscape->GetComponents(Collision);
    const int32 ExpectedCount = FMath::Square(Region.ComponentsPerAxis());
    if (Collision.Num() != ExpectedCount || Collision.ContainsByPredicate([](const ULandscapeHeightfieldCollisionComponent* Component)
    {
        return Component->GetCollisionEnabled() == ECollisionEnabled::NoCollision;
    }))
    {
        UE_LOG(LogStranciceTerrain, Error, TEXT("%s has %d Landscape collision components, expected %d enabled"),
            Region.MapName, Collision.Num(), ExpectedCount);
        return false;
    }

    UE_LOG(LogStranciceTerrain, Display, TEXT("%s verified %d/%d R16 vertices, %d collision components, NW=%s SE=%s"),
        Region.MapName, Actual.Num(), Expected.Num(), Collision.Num(), *NorthWest.ToString(), *SouthEast.ToString());
    LogControlPoint(Region, Transform, Actual, TEXT("NW"), FVector2D(NorthWest.X, NorthWest.Y));
    LogControlPoint(Region, Transform, Actual, TEXT("NE"), FVector2D(SouthEast.X, NorthWest.Y));
    LogControlPoint(Region, Transform, Actual, TEXT("SW"), FVector2D(NorthWest.X, SouthEast.Y));
    LogControlPoint(Region, Transform, Actual, TEXT("SE"), FVector2D(SouthEast.X, SouthEast.Y));
    LogControlPoint(Region, Transform, Actual, TEXT("Stred"), FVector2D((NorthWest.X + SouthEast.X) / 2, (NorthWest.Y + SouthEast.Y) / 2));
    LogControlPoint(Region, Transform, Actual, TEXT("Namesti"), FVector2D(93700, 96800));
    LogControlPoint(Region, Transform, Actual, TEXT("Nadrazi"), FVector2D(90190, 86580));
    LogControlPoint(Region, Transform, Actual, TEXT("Sokolovna"), FVector2D(83933.54, 93558.74));
    return true;
}

bool PrepareMap(const FTerrainRegion& Region, const FString& GeoRoot, bool bVerifyOnly)
{
    TArray<uint16> Samples;
    if (!ReadR16(Region, GeoRoot, Samples))
    {
        return false;
    }

    const FString PackageName = FString(TEXT("/Game/Strancice/Maps/")) + Region.MapName;
    const FString MapFilename = FPaths::ConvertRelativePathToFull(
        FPackageName::LongPackageNameToFilename(PackageName, FPackageName::GetMapPackageExtension()));
    if (FPackageName::DoesPackageExist(PackageName))
    {
        UWorld* Existing = UEditorLoadingAndSavingUtils::LoadMap(MapFilename);
        if (!Existing)
        {
            UE_LOG(LogStranciceTerrain, Error, TEXT("Could not load existing map %s"), *MapFilename);
            return false;
        }
        return ValidateTerrain(*Existing, Region, Samples);
    }
    if (bVerifyOnly)
    {
        UE_LOG(LogStranciceTerrain, Error, TEXT("Map %s is missing"), *PackageName);
        return false;
    }

    UWorld* World = GEditor->NewMap(true);
    if (!World || !World->GetWorldPartition())
    {
        UE_LOG(LogStranciceTerrain, Error, TEXT("Could not create partitioned map %s"), *PackageName);
        return false;
    }
    // Keep this calibration area loaded while the editor and QA tools inspect all components.
    World->GetWorldPartition()->SetEnableStreaming(false);

    ALandscape* Landscape = World->SpawnActor<ALandscape>(Region.NorthWestCm, FRotator::ZeroRotator);
    UMaterial* GroundMaterial = GetGroundMaterial();
    if (!Landscape || !GroundMaterial || !AddDaylight(*World, &Region == &Visual))
    {
        UE_LOG(LogStranciceTerrain, Error, TEXT("Could not create scene for %s"), *PackageName);
        return false;
    }
    Landscape->SetActorLabel(FString::Printf(TEXT("Strancice - %s"), Region.MapName));
    Landscape->SetActorScale3D(FVector(Region.SpacingCm(), Region.SpacingCm(), VerticalScale));
    Landscape->LandscapeMaterial = GroundMaterial;

    // Explicit vertex indexes anchor the actor to the NW vertex. R16 row 0 is north.
    const int32 Last = Region.Samples - 1;
    TMap<FGuid, TArray<uint16>> Heights;
    Heights.Add(FGuid(), Samples);
    TMap<FGuid, TArray<FLandscapeImportLayerInfo>> Weights;
    Weights.Add(FGuid(), TArray<FLandscapeImportLayerInfo>());
    Landscape->Import(FGuid::NewGuid(), 0, 0, Last, Last, SubsectionsPerAxis, SubsectionQuads,
        Heights, TEXT(""), Weights, ELandscapeImportAlphamapType::Additive, {});
    Landscape->RegisterAllComponents();

    if (!ValidateTerrain(*World, Region, Samples))
    {
        return false;
    }
    if (!IFileManager::Get().MakeDirectory(*FPaths::GetPath(MapFilename), true)
        || !FEditorFileUtils::SaveMap(World, MapFilename)
        || !UEditorLoadingAndSavingUtils::SaveDirtyPackages(true, true))
    {
        UE_LOG(LogStranciceTerrain, Error, TEXT("Could not save map and its generated packages: %s"), *PackageName);
        return false;
    }
    UE_LOG(LogStranciceTerrain, Display, TEXT("Saved %s"), *PackageName);
    return true;
}

bool PrepareCompleteWorld(bool bEnableStreaming, bool bVerifyOnly)
{
    const FString PackageName(TEXT("/Game/Strancice/Maps/L_Strancice_CompleteWorld"));
    const FString Filename = FPaths::ConvertRelativePathToFull(
        FPackageName::LongPackageNameToFilename(PackageName, FPackageName::GetMapPackageExtension()));
    const bool bExists = FPackageName::DoesPackageExist(PackageName);
    if (!bExists && (bEnableStreaming || bVerifyOnly))
    {
        return false;
    }
    UWorld* World = bExists ? UEditorLoadingAndSavingUtils::LoadMap(Filename) : GEditor->NewMap(true);
    if (!World || !World->GetWorldPartition())
    {
        return false;
    }
    UWorldPartition* Partition = World->GetWorldPartition();
    if (bVerifyOnly)
    {
        return Partition->IsStreamingEnabled();
    }
    if (!bExists && !AddDaylight(*World, true))
    {
        return false;
    }
    // Load every generated external actor in the separate import process.
    // Restore runtime streaming after that process has saved the refreshed tiles.
    Partition->Modify();
    Partition->SetEnableStreaming(bEnableStreaming);
    return IFileManager::Get().MakeDirectory(*FPaths::GetPath(Filename), true)
        && FEditorFileUtils::SaveMap(World, Filename)
        && UEditorLoadingAndSavingUtils::SaveDirtyPackages(true, true);
}
}

UStranciceTerrainCommandlet::UStranciceTerrainCommandlet()
{
    IsClient = false;
    IsServer = false;
    IsEditor = true;
    LogToConsole = true;
    ShowErrorCount = true;
}

int32 UStranciceTerrainCommandlet::Main(const FString& Params)
{
    FString Area = TEXT("all");
    FParse::Value(*Params, TEXT("Area="), Area);
    Area.ToLowerInline();
    if (Area == TEXT("complete"))
    {
        const bool bOk = PrepareCompleteWorld(FParse::Param(*Params, TEXT("EnableCompleteStreaming")),
            FParse::Param(*Params, TEXT("VerifyOnly")));
        UE_LOG(LogStranciceTerrain, Display, TEXT("Complete World Partition map: %s"), bOk ? TEXT("OK") : TEXT("FAILED"));
        return bOk ? 0 : 1;
    }
    if (Area != TEXT("all") && Area != TEXT("detail") && Area != TEXT("wide") && Area != TEXT("visual"))
    {
        UE_LOG(LogStranciceTerrain, Error, TEXT("-Area must be detail, wide, visual, complete, or all"));
        return 2;
    }

    FString GeoRoot = FPaths::ConvertRelativePathToFull(FPaths::ProjectDir() / TEXT("../Geo/Processed"));
    FParse::Value(*Params, TEXT("GeoRoot="), GeoRoot);
    const bool bVerifyOnly = FParse::Param(*Params, TEXT("VerifyOnly"));
    const bool bDetailOk = (Area != TEXT("detail") && Area != TEXT("all")) || PrepareMap(Detail, GeoRoot, bVerifyOnly);
    const bool bWideOk = (Area != TEXT("wide") && Area != TEXT("all")) || PrepareMap(Wide, GeoRoot, bVerifyOnly);
    const bool bVisualOk = Area != TEXT("visual") || PrepareMap(Visual, GeoRoot, bVerifyOnly);
    return bDetailOk && bWideOk && bVisualOk ? 0 : 1;
}
