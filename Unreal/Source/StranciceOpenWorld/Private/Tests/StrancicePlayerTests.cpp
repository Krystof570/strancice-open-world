#include "StranciceGameUserSettings.h"
#include "StranciceHUD.h"

#if WITH_DEV_AUTOMATION_TESTS
#include "Camera/CameraComponent.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/SpringArmComponent.h"
#include "Misc/AutomationTest.h"
#include "StranciceCharacter.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FStranciceBindingsTest, "Strancice.Player.Bindings",
	EAutomationTestFlags::ApplicationContextMask | EAutomationTestFlags::EngineFilter)

bool FStranciceBindingsTest::RunTest(const FString& Parameters)
{
	UStranciceGameUserSettings* Settings = NewObject<UStranciceGameUserSettings>();
	Settings->ResetBindings();

	FText Error;
	TestTrue(TEXT("Default interact"), Settings->GetBinding(TEXT("Interact")) == EKeys::E);
	TestFalse(TEXT("Reject a duplicate"), Settings->TrySetBinding(TEXT("Interact"), EKeys::F, Error));
	TestFalse(TEXT("Keep the menu key available"), Settings->TrySetBinding(TEXT("Interact"), EKeys::Escape, Error));
	TestTrue(TEXT("Rejecting a key leaves binding intact"), Settings->GetBinding(TEXT("Interact")) == EKeys::E);
	TestTrue(TEXT("Accept an unused key"), Settings->TrySetBinding(TEXT("Interact"), EKeys::K, Error));
	TestTrue(TEXT("Remapped key"), Settings->GetBinding(TEXT("Interact")) == EKeys::K);
	Settings->ResetBindings();
	TestTrue(TEXT("Restored default key"), Settings->GetBinding(TEXT("Interact")) == EKeys::E);

	Settings->SetMasterVolume(-0.2f);
	TestEqual(TEXT("Volume lower bound"), Settings->GetMasterVolume(), 0.0f);
	Settings->SetMasterVolume(1.2f);
	TestEqual(TEXT("Volume upper bound"), Settings->GetMasterVolume(), 1.0f);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FStranciceMinimapTest, "Strancice.Player.Minimap",
	EAutomationTestFlags::ApplicationContextMask | EAutomationTestFlags::EngineFilter)

bool FStranciceMinimapTest::RunTest(const FString& Parameters)
{
	TestTrue(TEXT("Northwest raster corner maps to top left"),
		AStranciceHUD::MapUV(FVector(65300, 79300, 0)).Equals(FVector2D(0, 0)));
	TestTrue(TEXT("Southeast raster corner maps to bottom right"),
		AStranciceHUD::MapUV(FVector(115300, 129300, 0)).Equals(FVector2D(1, 1)));
	TestTrue(TEXT("Moving south increases the texture row"),
		AStranciceHUD::MapUV(FVector(90300, 91900, 0)).Y < AStranciceHUD::MapUV(FVector(90300, 104300, 0)).Y);
	TestTrue(TEXT("Outside locations remain inside the HUD"),
		AStranciceHUD::MapUV(FVector(123000, 70000, 0)).Equals(FVector2D(1, 0)));
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FStranciceFootPawnTest, "Strancice.Player.FootPawn",
	EAutomationTestFlags::ApplicationContextMask | EAutomationTestFlags::EngineFilter)

bool FStranciceFootPawnTest::RunTest(const FString& Parameters)
{
	UWorld* World = UWorld::CreateWorld(EWorldType::Game, false);
	if (!TestNotNull(TEXT("Transient test world"), World))
	{
		return false;
	}

	AStranciceCharacter* Character = World->SpawnActor<AStranciceCharacter>();
	if (TestNotNull(TEXT("Native foot pawn"), Character))
	{
		const UCharacterMovementComponent* Movement = Character->GetCharacterMovement();
		const float RunSpeed = Movement->MaxWalkSpeed;
		Character->ToggleWalk();
		const float WalkSpeed = Movement->MaxWalkSpeed;
		TestTrue(TEXT("Walking is slower than running"), WalkSpeed < RunSpeed);
		Character->SetSprinting(true);
		TestTrue(TEXT("Sprint is faster than running"), Movement->MaxWalkSpeed > RunSpeed);
		Character->SetSprinting(false);
		TestEqual(TEXT("Releasing sprint restores prior walking state"), Movement->MaxWalkSpeed, WalkSpeed);

		const USpringArmComponent* Arm = Character->FindComponentByClass<USpringArmComponent>();
		if (TestNotNull(TEXT("Third-person spring arm"), Arm))
		{
			TestTrue(TEXT("Chase camera uses collision probing"), Arm->bDoCollisionTest);
		}
		Character->ToggleView();
		TInlineComponentArray<UCameraComponent*> Cameras;
		Character->GetComponents(Cameras);
		int32 ActiveCount = 0;
		bool bAttachedToCapsule = false;
		for (const UCameraComponent* Camera : Cameras)
		{
			if (Camera->IsActive())
			{
				++ActiveCount;
				bAttachedToCapsule = Camera->GetAttachParent() == Character->GetRootComponent();
			}
		}
		TestEqual(TEXT("Camera switch keeps one active camera"), ActiveCount, 1);
		TestTrue(TEXT("First-person camera stays inside the pawn"), bAttachedToCapsule);

		Character->SetSeated(true);
		TestFalse(TEXT("Parked avatar does not block the vehicle"), Character->GetActorEnableCollision());
		Character->SetSeated(false);
		TestTrue(TEXT("Returning avatar regains collision"), Character->GetActorEnableCollision());
	}
	World->DestroyWorld(false);
	return true;
}
#endif
