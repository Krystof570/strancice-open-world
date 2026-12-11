#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "StranciceInformationPoint.generated.h"

UCLASS()
class STRANCICEOPENWORLD_API AStranciceInformationPoint : public AActor
{
	GENERATED_BODY()

public:
	AStranciceInformationPoint();

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Strančice|Informace")
	FText PointName;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Strančice|Informace", meta=(MultiLine=true))
	FText Description;
};
