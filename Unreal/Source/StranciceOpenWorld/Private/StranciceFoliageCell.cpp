#include "StranciceFoliageCell.h"

#include "Components/HierarchicalInstancedStaticMeshComponent.h"

AStranciceFoliageCell::AStranciceFoliageCell()
{
    Foliage = CreateDefaultSubobject<UHierarchicalInstancedStaticMeshComponent>(TEXT("Foliage"));
    SetRootComponent(Foliage);
    Foliage->SetMobility(EComponentMobility::Static);
    Foliage->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Foliage->SetCullDistances(14000, 26000);
    Foliage->bEnableDensityScaling = true;
}

int32 AStranciceFoliageCell::Configure(UStaticMesh* Mesh, const TArray<FTransform>& Instances)
{
    if (!Mesh)
    {
        return 0;
    }
    Modify();
    Foliage->Modify();
    Foliage->ClearInstances();
    Foliage->SetStaticMesh(Mesh);
    Foliage->AddInstances(Instances, false, false, false);
    return Foliage->GetInstanceCount();
}
