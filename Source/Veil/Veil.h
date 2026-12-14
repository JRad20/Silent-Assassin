#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/HUD.h"
#include "Veil.generated.h"

UCLASS()
class AWalker : public ACharacter {
 GENERATED_BODY()
public:
 AWalker();
 virtual void BeginPlay() override;
 virtual void Tick(float Dt) override;
 virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& Props) const override;
 UPROPERTY(ReplicatedUsing=Colorize) int32 Style=0;
 UFUNCTION() void Colorize();
 UPROPERTY() TObjectPtr<class UCameraComponent> Eye;
 UPROPERTY() TObjectPtr<class UAnimSequence> Walk;
 UPROPERTY() TObjectPtr<class UAnimSequence> Rest;
 UPROPERTY() TArray<TObjectPtr<USkeletalMesh>> Bodies;
 UPROPERTY() TArray<TObjectPtr<UAnimSequence>> Walks;
 UPROPERTY() TArray<TObjectPtr<UAnimSequence>> Idles;
 void Dress(USkeletalMeshComponent* Model,int Outfit);
 bool Moving=false;
 float Turn=0;
};

UCLASS()
class AAgent : public APlayerController {
 GENERATED_BODY()
public:
 virtual void PlayerTick(float Dt) override;
 UFUNCTION(Server,Reliable) void Commit(int32 Look,int32 Mod);
 UFUNCTION(Server,Reliable) void Pulse();
 UFUNCTION(Client,Reliable) void Brief(int32 PhaseCode,int32 Clue,int32 Arena,int32 Points,int32 Other,int32 Number);
 UFUNCTION(Client,Reliable) void Feedback(bool Civilian,float Delay);
 int Phase=0,Target=0,Map=0,Wins=0,Losses=0,Round=1,Choice=0,Upgrade=0;
 UPROPERTY() TObjectPtr<USkeletalMeshComponent> Preview;
 UPROPERTY() TObjectPtr<class UPointLightComponent> PreviewLight;
 int Shown=-1;
 bool Ready=false,Wrong=false;
 float Until=0,Next=0,Flash=0;
};

UCLASS()
class AVeilMode : public AGameModeBase {
 GENERATED_BODY()
public:
 AVeilMode();
 virtual void Tick(float Dt) override;
 virtual void PostLogin(APlayerController* P) override;
 virtual void Logout(AController* P) override;
 virtual void PreLogin(const FString& Options,const FString& Address,const FUniqueNetIdRepl& Id,FString& Error) override;
 UPROPERTY() TArray<TObjectPtr<AAgent>> Players;
 UPROPERTY() TArray<TObjectPtr<AWalker>> Crowd;
 int Arena=-1,Number=1,BotScore=0;
 float Timer=0;
 bool Live=false,Practice=false;
 void Finish(AAgent* Winner);
 void StartHunt();
 void Fire(AAgent* Player);
};

UCLASS()
class AVeilHUD : public AHUD {
 GENERATED_BODY()
public:
 virtual void DrawHUD() override;
};



