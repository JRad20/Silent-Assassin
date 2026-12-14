using UnrealBuildTool;
public class Veil : ModuleRules {
 public Veil(ReadOnlyTargetRules target) : base(target) {
    PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
    PublicDependencyModuleNames.AddRange(new string[]{"Core","CoreUObject","Engine","InputCore"});
 }
}
