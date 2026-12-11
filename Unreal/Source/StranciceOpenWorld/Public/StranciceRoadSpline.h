#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "StranciceRoadSpline.generated.h"

class USplineComponent;

UCLASS()
class STRANCICEOPENWORLD_API AStranciceRoadSpline : public AActor
{
    GENERATED_BODY()

public:
    AStranciceRoadSpline();

    UFUNCTION(BlueprintCallable, Category = "Strančice|Routes")
    void Configure(const TArray<FVector>& WorldPoints, const FString& InFeatureKey,
        const FString& InStreetName, const FString& InKind, const FString& InOneway, float InWidthCm,
        const TArray<FString>& InStartConnections, const TArray<FString>& InEndConnections);

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Strančice|Routes")
    TObjectPtr<USplineComponent> Centerline;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Strančice|Routes")
    FString FeatureKey;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Strančice|Routes")
    FString StreetName;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Strančice|Routes")
    FString Kind;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Strančice|Routes")
    FString Oneway;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Strančice|Routes")
    float WidthCm = 0.f;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Strančice|Routes")
    TArray<FString> StartConnections;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Strančice|Routes")
    TArray<FString> EndConnections;
};
