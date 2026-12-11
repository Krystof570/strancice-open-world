#include "StranciceRoadSpline.h"

#include "Components/SplineComponent.h"

AStranciceRoadSpline::AStranciceRoadSpline()
{
    PrimaryActorTick.bCanEverTick = false;
    Centerline = CreateDefaultSubobject<USplineComponent>(TEXT("Centerline"));
    SetRootComponent(Centerline);
    Centerline->SetMobility(EComponentMobility::Static);
}

void AStranciceRoadSpline::Configure(const TArray<FVector>& WorldPoints, const FString& InFeatureKey,
    const FString& InStreetName, const FString& InKind, const FString& InOneway, float InWidthCm,
    const TArray<FString>& InStartConnections, const TArray<FString>& InEndConnections)
{
    Modify();
    Centerline->Modify();
    FeatureKey = InFeatureKey;
    StreetName = InStreetName;
    Kind = InKind;
    Oneway = InOneway;
    WidthCm = InWidthCm;
    StartConnections = InStartConnections;
    EndConnections = InEndConnections;
    Centerline->SetSplinePoints(WorldPoints, ESplineCoordinateSpace::World, false);
    for (int32 Index = 0; Index < WorldPoints.Num(); ++Index)
    {
        Centerline->SetSplinePointType(Index, ESplinePointType::CurveClamped, false);
    }
    Centerline->UpdateSpline();
}
