#include "StranciceInformationPoint.h"

#include "Components/SceneComponent.h"

AStranciceInformationPoint::AStranciceInformationPoint()
{
	SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Location")));
	PointName = NSLOCTEXT("Strancice", "DefaultPointName", "Centrum Strančic");
	Description = NSLOCTEXT("Strancice", "DefaultPointDescription", "Veřejný prostor v detailním výřezu obce.");
}
