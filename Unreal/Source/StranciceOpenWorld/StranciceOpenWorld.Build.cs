using UnrealBuildTool;

public class StranciceOpenWorld : ModuleRules
{
    public StranciceOpenWorld(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        PublicDependencyModuleNames.AddRange(new[]
        {
            "Core", "CoreUObject", "Engine", "InputCore", "EnhancedInput", "ChaosVehicles"
        });
        PrivateDependencyModuleNames.AddRange(new[] { "Slate", "SlateCore", "PhysicsCore" });
    }
}
