#include "StranciceMeshImportLibrary.h"

#include "Engine/StaticMesh.h"
#include "Engine/SkeletalMesh.h"
#include "Animation/MorphTarget.h"
#include "PhysicsEngine/PhysicsAsset.h"
#include "PhysicsEngine/SkeletalBodySetup.h"
#include "PhysicsEngine/BodySetup.h"
#include "ReferenceSkeleton.h"
#include "Sound/SoundWave.h"

bool UStranciceMeshImportLibrary::ConfigureStaticCollision(UStaticMesh* Mesh, bool bDoubleSided)
{
    if (!IsValid(Mesh))
    {
        return false;
    }

    // Reading triangle data also waits for pending render data from the import.
    if (!Mesh->ContainsPhysicsTriMeshData(true))
    {
        return false;
    }

    Mesh->Modify();
    Mesh->CreateBodySetup();
    UBodySetup* Body = Mesh->GetBodySetup();
    Body->Modify();
    Body->RemoveSimpleCollision();

    // The groups contain disconnected shells. A convex hull would close the streets between them.
    Body->CollisionTraceFlag = CTF_UseComplexAsSimple;
    Body->bDoubleSidedGeometry = bDoubleSided;

    for (int32 LodIndex = 0; LodIndex < Mesh->GetNumLODs(); ++LodIndex)
    {
        const int32 NumSections = Mesh->GetNumSections(LodIndex);
        for (int32 SectionIndex = 0; SectionIndex < NumSections; ++SectionIndex)
        {
            FMeshSectionInfo Section = Mesh->GetSectionInfoMap().Get(LodIndex, SectionIndex);
            Section.bEnableCollision = true;
            Mesh->GetSectionInfoMap().Set(LodIndex, SectionIndex, Section);
        }
    }

    Body->InvalidatePhysicsData();
    Mesh->PostEditChange();
    if (!Mesh->ContainsPhysicsTriMeshData(false))
    {
        return false;
    }
    Body = Mesh->GetBodySetup();
    if (!Body || Body->CollisionTraceFlag != CTF_UseComplexAsSimple)
    {
        return false;
    }
    Body->CreatePhysicsMeshes();
    Mesh->MarkPackageDirty();
    return Body->bCreatedPhysicsMeshes && !Body->bFailedToCreatePhysicsMeshes;
}

bool UStranciceMeshImportLibrary::ValidateCharacterRig(USkeletalMesh* Mesh, const TMap<FName, FName>& BoneParents)
{
    if (!Mesh)
    {
        return false;
    }
    const FReferenceSkeleton& Skeleton = Mesh->GetRefSkeleton();
    if (Skeleton.GetRawBoneNum() != BoneParents.Num())
    {
        return false;
    }
    for (int32 Index = 0; Index < Skeleton.GetRawBoneNum(); ++Index)
    {
        const FName* Expected = BoneParents.Find(Skeleton.GetBoneName(Index));
        const int32 Parent = Skeleton.GetParentIndex(Index);
        if (!Expected || *Expected != (Parent == INDEX_NONE ? NAME_None : Skeleton.GetBoneName(Parent)))
        {
            return false;
        }
    }
    return true;
}

bool UStranciceMeshImportLibrary::ConfigureWorkVehiclePhysics(USkeletalMesh* Mesh,
    const TArray<FVector>& Centers, const TArray<FVector>& Dimensions)
{
    if (!Mesh || Mesh->GetRefSkeleton().FindBoneIndex(TEXT("chassis")) != 0
        || Centers.Num() != 2 || Dimensions.Num() != Centers.Num())
    {
        return false;
    }

    UPhysicsAsset* Physics = Mesh->GetPhysicsAsset();
    if (!Physics)
    {
        return false;
    }
    for (int32 Index = 0; Index < Centers.Num(); ++Index)
    {
        if (Centers[Index].ContainsNaN() || Dimensions[Index].ContainsNaN() || Dimensions[Index].GetMin() <= 0.)
        {
            return false;
        }
    }

    Physics->Modify();
    const int32 BodyIndex = Physics->FindBodyIndex(TEXT("chassis"));
    USkeletalBodySetup* Body = BodyIndex != INDEX_NONE ? Physics->SkeletalBodySetups[BodyIndex].Get()
        : NewObject<USkeletalBodySetup>(Physics, NAME_None, RF_Transactional);
    Body->Modify();
    Body->BoneName = TEXT("chassis");
    Body->PhysicsType = PhysType_Default;
    Body->RemoveSimpleCollision();
    Body->CollisionTraceFlag = CTF_UseSimpleAsComplex;
    for (int32 Index = 0; Index < Centers.Num(); ++Index)
    {
        FKBoxElem Box;
        Box.Center = Centers[Index];
        Box.X = Dimensions[Index].X;
        Box.Y = Dimensions[Index].Y;
        Box.Z = Dimensions[Index].Z;
        Body->AggGeom.BoxElems.Add(Box);
    }
    Body->InvalidatePhysicsData();
    Body->CreatePhysicsMeshes();
    Physics->SkeletalBodySetups.Reset();
    Physics->SkeletalBodySetups.Add(Body);
    Physics->ConstraintSetup.Reset();
    Physics->UpdateBodySetupIndexMap();
    Physics->UpdateBoundsBodiesArray();
    Physics->MarkPackageDirty();
    return Physics->FindBodyIndex(TEXT("chassis")) == 0;
}

bool UStranciceMeshImportLibrary::ValidateWorkMorphs(USkeletalMesh* Mesh, const TArray<FName>& TargetNames,
    int32 LODCount)
{
    if (!Mesh || Mesh->GetLODNum() != LODCount)
    {
        return false;
    }
    for (FName Name : TargetNames)
    {
        const UMorphTarget* Target = Mesh->FindMorphTarget(Name);
        if (!Target)
        {
            return false;
        }
        for (int32 Index = 0; Index < LODCount; ++Index)
        {
            if (!Target->HasDataForLOD(Index))
            {
                return false;
            }
        }
    }
    return true;
}

bool UStranciceMeshImportLibrary::ValidateWorkSound(USoundWave* Sound, int32 Channels)
{
    return Sound && Sound->NumChannels == Channels && Sound->GetDuration() > 0.f;
}
