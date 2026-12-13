#if WITH_DEV_AUTOMATION_TESTS

#include "Animation/AnimSequence.h"
#include "Components/SkeletalMeshComponent.h"
#include "Editor.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Misc/AutomationTest.h"
#include "Sound/SoundWave.h"
#include "StranciceLivingWorld.h"
#include "StranciceMeshImportLibrary.h"
#include "StrancicePlayerVisual.h"
#include "StranciceVehiclePawn.h"
#include "StranciceWorkContent.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FStranciceWorkIntegrationTest, "WorkDelivery.Editor.CompleteIntegration",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FStranciceWorkIntegrationTest::RunTest(const FString& Parameters)
{
    UWorld* World = GEditor->GetEditorWorldContext().World();
    if (!TestNotNull(TEXT("The complete editor map is loaded"),World)
        || !TestTrue(TEXT("Testing the complete map"),
            World->GetOutermost()->GetName().EndsWith(TEXT("/L_Strancice_CompleteWorld"))))
        return false;
    const auto* Content=UStranciceWorkContent::Load();
    if (!TestNotNull(TEXT("The complete map has the Work data asset"),Content))
        return false;

    const TArray<FName> Shapes={TEXT("dmg_front_bumper"),TEXT("dmg_rear_bumper"),TEXT("dmg_hood"),
        TEXT("dmg_roof"),TEXT("dmg_door_fl"),TEXT("dmg_door_fr"),TEXT("dmg_door_rl"),TEXT("dmg_door_rr"),
        TEXT("dmg_fender_fl"),TEXT("dmg_fender_fr"),TEXT("dmg_fender_rl"),TEXT("dmg_fender_rr")};
    TestEqual(TEXT("Six road vehicles"),Content->Vehicles.Num(),6);
    for (const auto& Pair : Content->Vehicles)
    {
        const auto& Model=Pair.Value;
        TestTrue(Pair.Key.ToString()+TEXT(" mesh, collision, morphs and wheel geometry"),
            Model.Body && Model.Traffic && Model.Body->GetPhysicsAsset() && Model.FrontWheel && Model.RearWheel
            && Model.WheelCenters.Num()==4 && Model.WheelRadius>0.f && Model.WheelWidth>0.f
            && UStranciceMeshImportLibrary::ValidateWorkMorphs(Model.Body,Shapes,3));
    }

    TestEqual(TEXT("Eleven residents"),Content->Residents.Num(),11);
    auto* Player = Content->Residents.FindRef(TEXT("Player_30")).Get();
    if (!TestNotNull(TEXT("Adult body"),Player))
        return false;
    const USkeleton* Skeleton=Player->GetSkeleton();
    for (const auto& Pair : Content->Residents)
        TestTrue(Pair.Key.ToString()+TEXT(" uses the common rig and three LODs"),
            Pair.Value && Pair.Value->GetSkeleton()==Skeleton && Pair.Value->GetLODNum()==3);
    TestEqual(TEXT("Nine semantic actions"),Content->Animations.Num(),9);
    for (const TCHAR* Name : {TEXT("Walk"),TEXT("Run"),TEXT("Idle"),TEXT("Sit"),TEXT("Phone"),
        TEXT("Talk"),TEXT("OpenDoor"),TEXT("EnterCar"),TEXT("ExitCar")})
    {
        const auto* Clip=Content->Animation(Name);
        TestTrue(Name,Clip && Clip->GetSkeleton()==Skeleton && Clip->GetPlayLength()>0.f);
    }
    TestEqual(TEXT("Twenty-seven sound assets"),Content->Sounds.Num(),27);
    for (const auto& Pair : Content->Sounds)
        TestTrue(Pair.Key.ToString(),Pair.Value && Pair.Value->GetDuration()>0.f);
    TestEqual(TEXT("Two placed bicycle meshes"),Content->Props.Num(),2);
    TestEqual(TEXT("Three Vltava car transforms"),Content->VltavaAssembly.Num(),3);
    TestEqual(TEXT("Rail gauge in mm"),Content->RailGaugeMm,1435);
    TestTrue(TEXT("Independent road and rail doors"),
        Content->TransportParts.Contains(TEXT("Bus_Pomezi_Door_R1_1"))
        && Content->TransportParts.Contains(TEXT("Vltava_Head_Door_L2_1"))
        && Content->TransportParts.Num()==Content->TransportPivots.Num());

    int32 PlayerCarCount=0, VisualCount=0, TrafficCount=0;
    for (TActorIterator<AStranciceVehiclePawn> Car(World); Car; ++Car)
    {
        TestTrue(TEXT("Jiskra in the playable vehicle slot"),Car->UsesWorkBody() && Car->HasUsableVehicleSetup()
            && Car->GetMesh()->GetSkeletalMeshAsset() && Car->GetMesh()->GetSkeletalMeshAsset()->GetFName()==TEXT("SK_Jiskra_City"));
        ++PlayerCarCount;
    }
    for (TActorIterator<AStrancicePlayerVisual> Visual(World); Visual; ++Visual)
        VisualCount+=Visual->WorkContent==Content;
    for (TActorIterator<AStranciceLivingWorld> Traffic(World); Traffic; ++Traffic)
        ++TrafficCount;
    TestEqual(TEXT("One authored drivable vehicle"),PlayerCarCount,1);
    TestEqual(TEXT("One player visual binding"),VisualCount,1);
    TestTrue(TEXT("No duplicate traffic simulation actors"),TrafficCount<=1);
    return !HasAnyErrors();
}

#endif
