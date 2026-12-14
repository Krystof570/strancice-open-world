using UnrealBuildTool;
using System.IO;

public class StranciceOpenWorld : ModuleRules
{
    public StranciceOpenWorld(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        PublicDependencyModuleNames.AddRange(new[]
        {
            "Core", "CoreUObject", "Engine", "InputCore", "EnhancedInput", "ChaosVehicles"
        });
        PrivateDependencyModuleNames.AddRange(new[] { "Slate", "SlateCore", "PhysicsCore", "Json" });
        RuntimeDependencies.Add("$(ProjectDir)/Content/LivingWorld/Routes.json", StagedFileType.NonUFS);
        RuntimeDependencies.Add("$(ProjectDir)/Content/LivingWorld/RoadNetwork.json", StagedFileType.NonUFS);
        foreach (string folder in new[] { "Data/LifeSim", "Geo/RealLocations", "Assets/StranciceLife/Interiors" })
        {
            string source = Path.Combine(ModuleDirectory, "..", "..", "..", folder);
            foreach (string file in Directory.GetFiles(source, "*.json", SearchOption.AllDirectories))
            {
                string destination = folder + "/" + Path.GetRelativePath(source, file).Replace('\\', '/');
                RuntimeDependencies.Add("$(ProjectDir)/Content/LifeInput/" + destination,
                    "$(ProjectDir)/../" + destination, StagedFileType.NonUFS);
            }
        }
        RuntimeDependencies.Add("$(ProjectDir)/Content/LifeInput/Assets/StranciceLife/Damage/damage.json",
            "$(ProjectDir)/../Assets/StranciceLife/Damage/damage.json", StagedFileType.NonUFS);
    }
}
