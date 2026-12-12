#include "StranciceMeshImportLibrary.h"

#include "Engine/StaticMesh.h"
#include "Engine/SkeletalMesh.h"
#include "PhysicsEngine/BodySetup.h"
#include "ReferenceSkeleton.h"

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
