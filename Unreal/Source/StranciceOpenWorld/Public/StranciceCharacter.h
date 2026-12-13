#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "StranciceCharacter.generated.h"

class AStranciceWorldAudio;
class UStranciceWorkContent;
class UCameraComponent;
class USpringArmComponent;
class UStaticMeshComponent;

UCLASS()
class STRANCICEOPENWORLD_API AStranciceCharacter : public ACharacter
{
	GENERATED_BODY()

public:
	AStranciceCharacter();
	virtual void Tick(float DeltaSeconds) override;

	void Move(const FVector2D& Direction);
	void SetSprinting(bool bInSprinting);
	void ToggleWalk();
	void ToggleView();
	void SetSeated(bool bSeated);
    void SetWorkResident(bool bStudent);
    float PlayWorkAction(FName Name);
    void SetWorkPhone(bool bOpen);

protected:
	virtual void BeginPlay() override;

private:
	UPROPERTY(VisibleAnywhere)
	TObjectPtr<USpringArmComponent> CameraArm;

	UPROPERTY(VisibleAnywhere)
	TObjectPtr<UCameraComponent> ThirdPersonCamera;

	UPROPERTY(VisibleAnywhere)
	TObjectPtr<UCameraComponent> FirstPersonCamera;

	UPROPERTY(VisibleAnywhere)
	TArray<TObjectPtr<UStaticMeshComponent>> VisibleParts;

	UPROPERTY()
	TArray<TObjectPtr<USceneComponent>> Arms;

	UPROPERTY()
	TArray<TObjectPtr<USceneComponent>> Legs;

    UPROPERTY(Transient)
    TObjectPtr<UStranciceWorkContent> WorkContent;
    FName CurrentWorkClip;
    float WorkActionRemaining = 0.f;
    bool bWorkPhone = false;

	TWeakObjectPtr<AStranciceWorldAudio> WorldAudio;
	FVector PreviousFootLocation = FVector::ZeroVector;
	float FootDistanceCm = 0.0f;

	float StepPhase = 0.0f;
	bool bWalking = false;
	bool bSprinting = false;
	bool bFirstPerson = false;

	void UpdateDesiredSpeed();
    void UpdateWorkAnimation(float DeltaTime, float Speed);
    void SelectWorkClip(FName Name, bool bLoop);
	void UpdateFootsteps(float Speed, bool bOnGround);
	void SetFirstPerson(bool bEnabled);
};
