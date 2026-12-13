#include "StranciceWorkContent.h"

#include "Animation/AnimSequence.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInterface.h"
#include "Sound/SoundWave.h"

UStranciceWorkContent* UStranciceWorkContent::Load()
{
    return LoadObject<UStranciceWorkContent>(nullptr,
        TEXT("/Game/Strancice/Work/DA_StranciceWork.DA_StranciceWork"));
}

USoundWave* UStranciceWorkContent::Sound(FName Name) const
{
    return Sounds.FindRef(Name);
}

UAnimSequence* UStranciceWorkContent::Animation(FName Name) const
{
    return Animations.FindRef(Name);
}
