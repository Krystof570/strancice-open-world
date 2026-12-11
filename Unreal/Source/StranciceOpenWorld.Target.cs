using UnrealBuildTool;

public class StranciceOpenWorldTarget : TargetRules
{
    public StranciceOpenWorldTarget(TargetInfo Target) : base(Target)
    {
        Type = TargetType.Game;
        DefaultBuildSettings = BuildSettingsVersion.Latest;
        IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
        ExtraModuleNames.Add("StranciceOpenWorld");
    }
}
