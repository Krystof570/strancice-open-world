#include "StranciceMeshImportLibrary.h"

#include "Engine/StaticMesh.h"
#include "PhysicsEngine/BodySetup.h"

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
