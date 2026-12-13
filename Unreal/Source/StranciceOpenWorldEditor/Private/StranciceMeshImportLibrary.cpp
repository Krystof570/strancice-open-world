#include "StranciceMeshImportLibrary.h"

#include "Animation/MorphTarget.h"
#include "Engine/StaticMesh.h"
#include "Engine/SkeletalMesh.h"
#include "PhysicsEngine/BodySetup.h"
#include "PhysicsEngine/PhysicsAsset.h"
#include "PhysicsEngine/SkeletalBodySetup.h"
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

bool UStranciceMeshImportLibrary::ConfigureFleetCollision(USkeletalMesh* Mesh, const TArray<FVector>& ChassisHull,
    const TArray<FVector>& CabinHull)
{
    const FName Chassis(TEXT("chassis"));
    UPhysicsAsset* Physics = Mesh ? Mesh->GetPhysicsAsset() : nullptr;
    if (!Physics || Mesh->GetRefSkeleton().FindBoneIndex(Chassis) == INDEX_NONE
        || ChassisHull.Num() < 4 || CabinHull.Num() < 4)
        return false;

    Physics->Modify();
    auto* Body = NewObject<USkeletalBodySetup>(Physics, NAME_None, RF_Transactional);
    Body->BoneName = Chassis;
    Body->PhysicsType = PhysType_Simulated;
    Body->CollisionTraceFlag = CTF_UseSimpleAsComplex;
    for (const TArray<FVector>* Hull : {&ChassisHull, &CabinHull})
    {
        FKConvexElem& Convex = Body->AggGeom.ConvexElems.AddDefaulted_GetRef();
        Convex.VertexData = *Hull;
        Convex.UpdateElemBox();
    }
    Body->InvalidatePhysicsData();
    Body->CreatePhysicsMeshes();
    if (!Body->bCreatedPhysicsMeshes || Body->bFailedToCreatePhysicsMeshes)
        return false;
    Physics->SkeletalBodySetups.Reset();
    Physics->SkeletalBodySetups.Add(Body);
    Physics->ConstraintSetup.Reset();
    Physics->UpdateBodySetupIndexMap();
    Physics->UpdateBoundsBodiesArray();
    Physics->MarkPackageDirty();
    return true;
}

bool UStranciceMeshImportLibrary::ValidateFleetMorphs(USkeletalMesh* Mesh, const TArray<FName>& Names, int32 NumLODs)
{
    if (!Mesh || Mesh->GetLODNum() != NumLODs) return false;
    for (const FName Name : Names)
    {
        const UMorphTarget* Target = Mesh->FindMorphTarget(Name);
        for (int32 Lod = 0; Lod < NumLODs; ++Lod)
            if (!Target || !Target->HasDataForLOD(Lod)) return false;
    }
    return true;
}

bool UStranciceMeshImportLibrary::ValidateWorkSound(USoundWave* Sound, int32 Channels)
{
    return Sound && Sound->NumChannels == Channels && Sound->Duration > 0.f;
}
