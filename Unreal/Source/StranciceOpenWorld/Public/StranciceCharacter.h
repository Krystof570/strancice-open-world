#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "StranciceCharacter.generated.h"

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

	float StepPhase = 0.0f;
	bool bWalking = false;
	bool bSprinting = false;
	bool bFirstPerson = false;

	void UpdateDesiredSpeed();
	void SetFirstPerson(bool bEnabled);
};
