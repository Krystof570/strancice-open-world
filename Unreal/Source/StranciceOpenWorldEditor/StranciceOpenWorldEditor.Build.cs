using UnrealBuildTool;

public class StranciceOpenWorldEditor : ModuleRules
{
    public StranciceOpenWorldEditor(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;

        PublicDependencyModuleNames.AddRange(new[] { "Core", "CoreUObject", "Engine" });
        PrivateDependencyModuleNames.AddRange(new[] { "AssetRegistry", "Landscape", "UnrealEd", "StranciceOpenWorld" });
    }
}
