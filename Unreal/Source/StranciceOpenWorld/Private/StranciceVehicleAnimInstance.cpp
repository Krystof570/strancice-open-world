#include "StranciceVehicleAnimInstance.h"

#include "Animation/AnimInstanceProxy.h"
#include "Animation/AnimNodeBase.h"
#include "BonePose.h"
#include "ChaosVehicleWheel.h"
#include "ChaosWheeledVehicleMovementComponent.h"
#include "StranciceVehiclePawn.h"

namespace
{
	struct FWheelPose
	{
		FName BoneName;
		FQuat RotationOffset;
		FVector TranslationOffset;
	};

	class FStranciceVehicleAnimProxy final : public FAnimInstanceProxy
	{
	public:
		explicit FStranciceVehicleAnimProxy(UAnimInstance* Instance)
			: FAnimInstanceProxy(Instance)
		{
		}

		virtual void PreUpdate(UAnimInstance* Instance, float DeltaSeconds) override
		{
			FAnimInstanceProxy::PreUpdate(Instance, DeltaSeconds);
			WheelPoses.Reset();

			const auto* Vehicle = Cast<AStranciceVehiclePawn>(Instance->GetOwningActor());
			if (!Vehicle)
			{
				return;
			}
			for (const FName Door : {FName(TEXT("door_fl")), FName(TEXT("door_fr")),
					FName(TEXT("door_rl")), FName(TEXT("door_rr"))})
			{
				const float Angle = Vehicle->DoorAngle(Door);
				if (!FMath::IsNearlyZero(Angle))
					WheelPoses.Add({Door, FQuat(FVector::UpVector, FMath::DegreesToRadians(Angle)), FVector::ZeroVector});
			}

			const auto* Movement = Cast<UChaosWheeledVehicleMovementComponent>(Vehicle->GetVehicleMovementComponent());
			if (!Movement || !Movement->HasValidPhysicsState())
			{
				return;
			}

			for (int32 Index = 0; Index < Movement->WheelSetups.Num(); ++Index)
			{
				const UChaosVehicleWheel* Wheel = Movement->Wheels.IsValidIndex(Index) ? Movement->Wheels[Index].Get() : nullptr;
				if (Wheel)
				{
					WheelPoses.Add({
						Movement->WheelSetups[Index].BoneName,
						FRotator(Wheel->GetRotationAngle(), Wheel->GetSteerAngle(), 0.0f).Quaternion(),
						-Wheel->GetSuspensionAxis() * Wheel->GetSuspensionOffset(),
					});
				}
			}
		}

		virtual bool Evaluate(FPoseContext& Output) override
		{
			Output.ResetToRefPose();
			const FBoneContainer& Bones = Output.Pose.GetBoneContainer();
			FCSPose<FCompactPose> ReferencePose;
			ReferencePose.InitPose(Output.Pose);

			for (const FWheelPose& Wheel : WheelPoses)
			{
				const int32 MeshBone = Bones.GetPoseBoneIndexForBoneName(Wheel.BoneName);
				if (MeshBone == INDEX_NONE) continue;
				const FCompactPoseBoneIndex Bone = Bones.MakeCompactPoseIndex(FMeshPoseBoneIndex(MeshBone));
				if (!Output.Pose.IsValidIndex(Bone))
				{
					continue;
				}

				// Chaos reports in component space. Convert back to the bone's parent space for skinning.
				FTransform WheelInComponentSpace = ReferencePose.GetComponentSpaceTransform(Bone);
				WheelInComponentSpace.SetRotation(Wheel.RotationOffset * WheelInComponentSpace.GetRotation());
				WheelInComponentSpace.AddToTranslation(Wheel.TranslationOffset);

				const FCompactPoseBoneIndex Parent = Bones.GetParentBoneIndex(Bone);
				Output.Pose[Bone] = Output.Pose.IsValidIndex(Parent)
					? WheelInComponentSpace.GetRelativeTransform(ReferencePose.GetComponentSpaceTransform(Parent))
					: WheelInComponentSpace;
			}
			return true;
		}

	private:
		TArray<FWheelPose, TInlineAllocator<8>> WheelPoses;
	};
}

FAnimInstanceProxy* UStranciceVehicleAnimInstance::CreateAnimInstanceProxy()
{
	return new FStranciceVehicleAnimProxy(this);
}

void UStranciceVehicleAnimInstance::DestroyAnimInstanceProxy(FAnimInstanceProxy* InProxy)
{
	delete InProxy;
}
