using UnrealBuildTool;

public class StranciceOpenWorldEditorTarget : TargetRules
{
    public StranciceOpenWorldEditorTarget(TargetInfo Target) : base(Target)
    {
        Type = TargetType.Editor;
        DefaultBuildSettings = BuildSettingsVersion.Latest;
        IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
        ExtraModuleNames.AddRange(new[] { "StranciceOpenWorld", "StranciceOpenWorldEditor" });
    }
}
