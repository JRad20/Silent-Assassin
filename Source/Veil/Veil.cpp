#include "Veil.h"
#include "Animation/AnimSequence.h"
#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/Canvas.h"
#include "Components/PointLightComponent.h"
#include "UnrealClient.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundWave.h"
#include "Kismet/KismetSystemLibrary.h"
#include "Engine/Engine.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMeshActor.h"
#include "EngineUtils.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Net/UnrealNetwork.h"
#include "UObject/ConstructorHelpers.h"
IMPLEMENT_PRIMARY_GAME_MODULE(FDefaultGameModuleImpl, Veil, "Veil");

namespace {
void Chime(UObject* World,const TCHAR* Cue){
 FString Path=FString(TEXT("/Game/Sound/"))+Cue;
 if(auto* Wave=LoadObject<USoundWave>(nullptr,*Path))UGameplayStatics::PlaySound2D(World,Wave,.66f);
}
const TCHAR* Shades[]={TEXT("Ivory"),TEXT("Onyx"),TEXT("Cobalt"),TEXT("Vermilion"),TEXT("Gold"),TEXT("Jade")};
const FLinearColor Tints[]={{1.7f,1.65f,1.52f},{.048f,.055f,.07f},{.04f,.31f,1.8f},{1.9f,.07f,.035f},{1.8f,.93f,.045f},{.035f,1.1f,.57f}};
const TCHAR* Places[]={TEXT("UENO PARK"),TEXT("GINZA GALLERY"),TEXT("EAST ARCADE"),TEXT("NIGHT MARKET"),TEXT("SKY GARDEN"),TEXT("SHIBUYA WALK")};
void Layout(UWorld* W,int Id){
 FName Key(*FString::Printf(TEXT("Layout%d"),Id));
 for(TActorIterator<AStaticMeshActor> It(W);It;++It){
  if(It->Tags.Num()==0 || !It->Tags[0].ToString().StartsWith(TEXT("Layout"))) continue;
  bool Show=It->ActorHasTag(Key);
  It->SetActorHiddenInGame(!Show);
  It->SetActorEnableCollision(Show);
 }
}
}
AWalker::AWalker(){
 PrimaryActorTick.bCanEverTick=true;
 GetCapsuleComponent()->InitCapsuleSize(34,92);
 GetCapsuleComponent()->SetCollisionResponseToChannel(ECC_Visibility,ECR_Block);
 auto* M=GetMesh();

 for(const TCHAR* Name:{TEXT("Sam"),TEXT("Maya"),TEXT("Harper"),TEXT("Jordan")}){
  FString Base=FString::Printf(TEXT("/Game/Citizens/%s/%s"),Name,Name);
  ConstructorHelpers::FObjectFinder<USkeletalMesh> MeshAsset(*Base);
  ConstructorHelpers::FObjectFinder<UAnimSequence> Motion(*(Base+TEXT("_Anim")));
  ConstructorHelpers::FObjectFinder<UAnimSequence> Idle(*(Base+TEXT("Rest")));
  Bodies.Add(MeshAsset.Object); Walks.Add(Motion.Object); Idles.Add(Idle.Object);
 }
 M->SetSkeletalMeshAsset(Bodies[0]);
 M->SetRelativeLocationAndRotation(FVector(0,0,-92),FRotator(0,-90,0));
 M->SetCollisionEnabled(ECollisionEnabled::NoCollision);
 M->SetOwnerNoSee(true);
 M->bCastHiddenShadow=true;
 M->SetAnimationMode(EAnimationMode::AnimationSingleNode);
 Walk=Walks[0]; Rest=Idles[0];
 M->bEnableUpdateRateOptimizations=true;
 Eye=CreateDefaultSubobject<UCameraComponent>(TEXT("View"));
 Eye->SetupAttachment(RootComponent);
 Eye->SetRelativeLocation(FVector(0,0,69));
 Eye->bUsePawnControlRotation=true;
 bUseControllerRotationYaw=false;
 auto* Move=GetCharacterMovement();
 Move->bRunPhysicsWithNoController=true;
 Move->bOrientRotationToMovement=true;
 Move->RotationRate=FRotator(0,380,0);
 Move->MaxWalkSpeed=145;
 Move->MaxStepHeight=28;
}
void AWalker::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const{
 Super::GetLifetimeReplicatedProps(OutLifetimeProps);
 DOREPLIFETIME(AWalker,Style);
}
void AWalker::Dress(USkeletalMeshComponent* Model,int Outfit){
 int Person=Outfit/36;
 if(Model->GetSkeletalMeshAsset()!=Bodies[Person]){
  Model->EmptyOverrideMaterials();
  Model->SetSkeletalMeshAsset(Bodies[Person]);
 }
 const TCHAR* Models[]={TEXT("Sam"),TEXT("Maya"),TEXT("Harper"),TEXT("Jordan")};
 const auto& Slots=Bodies[Person]->GetMaterials();
 for(int j=0;j<Slots.Num();j++){
  FString Key=Slots[j].MaterialSlotName.ToString();
  if(Key.StartsWith(TEXT("Dark")))Key=TEXT("Dark");
  if(Key!=TEXT("Dark") && Key!=TEXT("Teeth") && Key!=TEXT("Top") && Key!=TEXT("Pants"))Key=FString(Models[Person])+Key;
  FString Path=FString(TEXT("/Game/Clothes/M_"))+Key;
  if(auto* Surface=LoadObject<UMaterialInterface>(nullptr,*Path))Model->SetMaterial(j,Surface);
 }
 for(int i=0;i<2;i++){
  int Slot=Model->GetMaterialIndex(i?TEXT("Pants"):TEXT("Top"));
  if(Slot==INDEX_NONE)continue;
  auto* Mat=Model->CreateDynamicMaterialInstance(Slot);
  if(Mat)Mat->SetVectorParameterValue(TEXT("Tint"),Tints[i?Outfit%6:Outfit/6%6]);
 }
}
void AWalker::Colorize(){
 Dress(GetMesh(),Style);
 Walk=Walks[Style/36]; Rest=Idles[Style/36];
 GetMesh()->PlayAnimation(Moving?Walk.Get():Rest.Get(),true);
}
void AWalker::BeginPlay(){
 Super::BeginPlay();
 Colorize();
 GetMesh()->PlayAnimation(Rest,true);
}
void AWalker::Tick(float Dt){
 Super::Tick(Dt);
 if(HasAuthority() && !Controller && !GetPlayerState()){
  Turn-=Dt;
  if(Turn<=0 || (Turn<2.8f && GetVelocity().Size2D()<10)){
   FVector P=GetActorLocation();
   double Yaw=P.Size2D()>2660?(-P).Rotation().Yaw+FMath::FRandRange(-45.f,45.f):FMath::FRandRange(-180.f,180.f);
   SetActorRotation(FRotator(0,Yaw,0));
   Turn=FMath::FRandRange(3.f,6.f);
  }
  AddMovementInput(GetActorForwardVector(),1,true);
 }
 bool Now=GetVelocity().Size2D()>12;
 if(Now!=Moving){
  Moving=Now;
  GetMesh()->PlayAnimation(Moving?Walk.Get():Rest.Get(),true);
  GetMesh()->SetPosition(FMath::FRandRange(0,.65f),false);
 }
}
void AAgent::PlayerTick(float Dt){
 Super::PlayerTick(Dt);
 if(!IsLocalController())return;
 auto* Body=Cast<AWalker>(GetPawn());
 if(!Body)return;
 if(FParse::Param(FCommandLine::Get(),TEXT("VeilCapture"))){
  static int Frame=0;
  ++Frame;
  if(Frame==1)Choice=38;
  if(Frame==70 || Frame==200){
   FScreenshotRequest::RequestScreenshot(FPaths::ProjectDir()+(Frame==70?TEXT("Cover.png"):TEXT("Hunt.png")),false,false);
  }
  if(Frame==72 && Phase==0){ Ready=true; Commit(Choice,0); }
  if(Frame==225)UKismetSystemLibrary::QuitGame(this,this,EQuitPreference::Quit,false);
 }
 if(Phase==0){
  Body->Eye->SetRelativeLocation(FVector::ZeroVector);
  if(!Preview){
   Preview=NewObject<USkeletalMeshComponent>(Body);
   Preview->SetSkeletalMeshAsset(Body->GetMesh()->GetSkeletalMeshAsset());
   Preview->SetCollisionEnabled(ECollisionEnabled::NoCollision);
   Preview->SetupAttachment(Body->Eye);
   Preview->SetRelativeLocationAndRotation(FVector(246,68,-94),FRotator(0,86,0));
   Preview->RegisterComponent();
   auto* Fill=NewObject<UPointLightComponent>(Body);
   Fill->SetupAttachment(Body->Eye);
   Fill->SetRelativeLocation(FVector(118,16,116));
   Fill->SetIntensity(27);
   Fill->SetAttenuationRadius(370);
   Fill->SetCastShadows(false);
   Fill->RegisterComponent();
   PreviewLight=Fill;
  }
  if(Choice!=Shown){
   Body->Dress(Preview,Choice);
   Preview->PlayAnimation(Body->Idles[Choice/36],true);
   Shown=Choice;
  }
 }else if(Preview){
  if(PreviewLight){PreviewLight->DestroyComponent();PreviewLight=nullptr;}
  Preview->DestroyComponent(); Preview=nullptr; Shown=-1;
  Body->Eye->SetRelativeLocation(FVector(0,0,69));
 }
 float X,Y;
 GetInputMouseDelta(X,Y);
 bool Zoom=Phase==1 && IsInputKeyDown(EKeys::RightMouseButton);
 Body->Eye->SetFieldOfView(FMath::FInterpTo(Body->Eye->FieldOfView,Zoom?(Upgrade==1?37.f:56.f):86.f,Dt,14.f));
 FRotator R=GetControlRotation().GetNormalized();
 float S=Zoom?.062f:.135f;
 R.Yaw+=X*S; R.Pitch=FMath::Clamp(R.Pitch-Y*S,-78.,78.);
 if(Phase==0){R.Pitch=0; R.Yaw=GetControlRotation().Yaw;}
 SetControlRotation(R);
 if(Phase==0 && !Ready){
  if(WasInputKeyJustPressed(EKeys::One)) Choice=Choice/36*36+(Choice+6)%36;
  if(WasInputKeyJustPressed(EKeys::Two)) Choice=Choice/6*6+(Choice+1)%6;
  if(WasInputKeyJustPressed(EKeys::Four))Choice=(Choice+36)%144;
  if(WasInputKeyJustPressed(EKeys::Three) && Round>1) Upgrade=(Upgrade+1)%3;
  if(WasInputKeyJustPressed(EKeys::Enter) || (FParse::Param(FCommandLine::Get(),TEXT("VeilReady")) && GetWorld()->TimeSeconds>2)){Ready=true;Commit(Choice,Upgrade);}
 }
 if(Phase!=1)return;
 FRotator Flat(0,R.Yaw,0);
 Body->AddMovementInput(Flat.Vector(),int(IsInputKeyDown(EKeys::W))-int(IsInputKeyDown(EKeys::S)));
 Body->AddMovementInput(Flat.RotateVector(FVector::RightVector),int(IsInputKeyDown(EKeys::D))-int(IsInputKeyDown(EKeys::A)));
 if(WasInputKeyJustPressed(EKeys::LeftMouseButton))Pulse();
}
void AAgent::Commit_Implementation(int32 Look,int32 Mod){
 auto* G=GetWorld()->GetAuthGameMode<AVeilMode>();
 if(!G || G->Live || G->Timer>0 || !GetPawn())return;
 Choice=FMath::Clamp(Look,0,143);
 Upgrade=G->Number>1?FMath::Clamp(Mod,0,2):0;
 Ready=true;
}
void AAgent::Pulse_Implementation(){
 if(auto* G=GetWorld()->GetAuthGameMode<AVeilMode>())G->Fire(this);
}
void AAgent::Brief_Implementation(int32 PhaseCode,int32 Clue,int32 Arena,int32 Points,int32 Other,int32 Number){
 Phase=PhaseCode;Target=Clue;Map=Arena;Wins=Points;Losses=Other;Round=Number;
 Ready=false;Until=Flash=0;
 if(!Phase && Round==1)Upgrade=0;
 if(Phase)Chime(this,Phase==1?TEXT("Ready"):Phase==2?TEXT("Won"):TEXT("Lost"));
 if(Phase==1)Layout(GetWorld(),Arena); else if(!Phase)Layout(GetWorld(),-1);
 UE_LOG(LogTemp,Display,TEXT("VEIL phase %d layout %d round %d score %d - %d"),Phase,Map,Round,Wins,Losses);
}
void AAgent::Feedback_Implementation(bool Civilian,float Delay){
 Chime(this,Civilian?TEXT("Miss"):TEXT("Pulse")); Wrong=Civilian; Until=GetWorld()->GetTimeSeconds()+Delay;Flash=GetWorld()->GetTimeSeconds()+.13f;
}
AVeilMode::AVeilMode(){
 PlayerControllerClass=AAgent::StaticClass();
 DefaultPawnClass=AWalker::StaticClass();
 HUDClass=AVeilHUD::StaticClass();
 PrimaryActorTick.bCanEverTick=true;
 PrimaryActorTick.bStartWithTickEnabled=true;
}
void AVeilMode::PreLogin(const FString& Options,const FString& Address,const FUniqueNetIdRepl& Id,FString& Error){
 Super::PreLogin(Options,Address,Id,Error);
 if(Players.Num()>=2 || Practice)Error=TEXT("Duel full");
}
void AVeilMode::PostLogin(APlayerController* P){
 Super::PostLogin(P);
 Practice=FParse::Param(FCommandLine::Get(),TEXT("Practice"));
 auto* User=CastChecked<AAgent>(P);
 Players.Add(User);
 User->Brief(0,0,0,0,0,Number);
}
void AVeilMode::Logout(AController* P){
 Players.Remove(Cast<AAgent>(P));
 Live=false;Timer=0;Number=1;
 for(AWalker* B:Crowd)if(IsValid(B))B->Destroy();
 Crowd.Reset();
 for(AAgent* U:Players){
  U->Wins=U->Losses=U->Upgrade=0;U->Ready=false;U->Brief(0,0,0,0,0,1);
 }
 Super::Logout(P);
}
void AVeilMode::Tick(float Dt){
 Super::Tick(Dt);
#if WITH_EDITOR
 if(Live && Number==1 && !Practice && FParse::Param(FCommandLine::Get(),TEXT("VeilRoundTest"))){
  Timer+=Dt;
  if(Timer>3){
   for(AWalker* B:Crowd)B->SetActorEnableCollision(false);
   Players[0]->GetPawn()->SetActorLocation(FVector(-1510,-90,95));
   Players[1]->GetPawn()->SetActorLocation(FVector(-1510,90,95));
   Players[0]->SetControlRotation(FRotator(0,90,0));
   Fire(Players[0]);
  }
 }
#endif
 if(Live || Players.Num()!=(Practice?1:2))return;
 if(Timer>0){
  Timer-=Dt;
  if(Timer<=0){
   Number++;
   for(AWalker* B:Crowd)if(IsValid(B))B->Destroy();
   Crowd.Reset();
   Layout(GetWorld(),-1);
   for(int i=0;i<Players.Num();i++){
    FRotator Facing(0,i?180:0,0);
    auto* User=Players[i].Get();
    User->GetPawn()->TeleportTo(FVector(i?2700:-2700,0,98),Facing);
    User->ClientSetRotation(Facing,true);
    User->SetControlRotation(Facing);
   }
   for(AAgent* P:Players){
    P->Ready=false;
    P->Brief(0,0,Arena,P->Wins,P->Losses,Number);
   }
  }
  return;
 }
 for(AAgent* P:Players)if(!P->Ready||!P->GetPawn())return;
 StartHunt();
}
void AVeilMode::StartHunt(){
 for(AWalker* B:Crowd)if(IsValid(B))B->Destroy();
 Crowd.Reset();
 Arena=Arena<0?FMath::RandRange(0,5):(Arena+FMath::RandRange(1,5))%6;
 Layout(GetWorld(),Arena);
 for(int i=0;i<Players.Num();i++){
  auto* P=Players[i].Get();
  auto* B=CastChecked<AWalker>(P->GetPawn());
  B->Style=P->Choice;B->Colorize();
  B->GetCharacterMovement()->StopMovementImmediately();
  FRotator Rot(0,i?180:0,0);
  FVector Start(i?2700:-2700,FMath::RandRange(-270,270),98);
  for(int j=0;j<40;j++){
   FVector Candidate(FMath::FRandRange(750.f,2630.f)*(i?1:-1),FMath::FRandRange(-2620.f,2620.f),98);
   const FVector Sight=Candidate+FVector(0,0,58);
   if(GetWorld()->LineTraceTestByChannel(Sight,Sight-Candidate.GetSafeNormal2D()*420,ECC_Visibility))continue;
   if(!GetWorld()->OverlapBlockingTestByChannel(Candidate,FQuat::Identity,ECC_Pawn,FCollisionShape::MakeCapsule(57,94))){
    Start=Candidate;break;
   }
  }
  Rot.Yaw=(-Start).Rotation().Yaw+FMath::FRandRange(-18.f,18.f);
  B->TeleportTo(Start,Rot);
  P->ClientSetRotation(Rot,true);P->SetControlRotation(Rot);
  P->Next=0;
 }
 TArray<int> Looks;
 for(int i=0;i<36;i++)Looks.Add(i);
 for(int i=0;i<36;i++)Looks.Swap(i,FMath::RandRange(i,35));
 for(int i=0;i<500 && Crowd.Num()<72;i++){
  FVector Pt(FMath::FRandRange(-2680.f,2680.f),FMath::FRandRange(-2690.f,2690.f),99);
  if(GetWorld()->OverlapBlockingTestByChannel(Pt,FQuat::Identity,ECC_Pawn,FCollisionShape::MakeCapsule(44,94)))continue;
  auto* B=GetWorld()->SpawnActor<AWalker>(Pt,FRotator(0,FMath::FRandRange(0.f,360.f),0));
  if(!B)continue;
  B->Style=36*FMath::RandRange(0,3)+Looks[Crowd.Num()<36?Crowd.Num():1+Crowd.Num()%35];B->Colorize();
  Crowd.Add(B);
 }
 if(Crowd.IsEmpty()){UE_LOG(LogTemp,Error,TEXT("VEIL no valid crowd spawn"));return;}
 UE_LOG(LogTemp,Display,TEXT("VEIL %d walkers. First at %s"),Crowd.Num(),*Crowd[0]->GetActorLocation().ToString());
 Live=true;
 for(int i=0;i<Players.Num();i++){
  auto* P=Players[i].Get();
  int Clue=Practice?Crowd[0]->Style:Players[1-i]->Choice;
  P->Target=Clue;
  P->Brief(1,Clue,Arena,P->Wins,P->Losses,Number);
 }
}
void AVeilMode::Fire(AAgent* P){
 double Time=GetWorld()->GetTimeSeconds();
 if(!Live || !P->GetPawn() || Time<P->Next)return;
 FVector Origin=P->GetPawn()->GetActorLocation()+FVector(0,0,69);
 FHitResult Hit;
 FCollisionQueryParams Params(SCENE_QUERY_STAT(Veil),false,P->GetPawn());
 GetWorld()->LineTraceSingleByChannel(Hit,Origin,Origin+P->GetControlRotation().Vector()*8600,ECC_Visibility,Params);
 auto* B=Cast<AWalker>(Hit.GetActor());
 if(B && (Practice? B==Crowd[0] : B==Players[Players[0]==P?1:0]->GetPawn())){
  Finish(P);return;
 }
 float Delay=B?4.f:(P->Upgrade==2?.52f:1.15f);
 P->Next=Time+Delay;P->Feedback(B!=nullptr,Delay);
}
void AVeilMode::Finish(AAgent* Winner){
 Live=false;Timer=4;
 for(AAgent* P:Players){
  bool Won=P==Winner;
  if(Won)P->Wins++;else P->Losses++;
  P->Brief(Won?2:3,P->Target,Arena,P->Wins,P->Losses,Number);
 }
}
void AVeilHUD::DrawHUD(){
 Super::DrawHUD();
 AAgent* P=Cast<AAgent>(PlayerOwner);
 if(!P||!Canvas)return;
 float Scale=FMath::Min(Canvas->SizeX/1440.f,Canvas->SizeY/810.f);
 float W=Canvas->SizeX/Scale,H=Canvas->SizeY/Scale;
 FLinearColor Ink(.006f,.013f,.018f,.916f),White(.95f,.95f,.90f),Mute(.55f,.63f,.64f),Mint(.44f,1,.66f),Coral(1,.28f,.16f);
 auto Box=[&](float x,float y,float w,float h,FLinearColor c){
  DrawRect(c,x*Scale,y*Scale,w*Scale,h*Scale);
 };
 auto Label=[&](FString s,float x,float y,float size,FLinearColor c){
  DrawText(s,c,x*Scale,y*Scale,GEngine->GetLargeFont(),size*Scale*1.24f,false);
 };
 FString Score=FString::Printf(TEXT("%02d   /   %02d"),P->Wins,P->Losses);
 FString RoundText=FString::Printf(TEXT("ROUND   %02d"),P->Round);
 if(P->Phase==0){
  float x=76,y=H*.5f-242;
  Box(44,y-32,438,541,Ink);
  Box(44,y-32,438,4,Mint);
  Label(TEXT("V E I L   /   TOKYO"),x,y,2.65f,White);
  Label(FParse::Param(FCommandLine::Get(),TEXT("Practice"))?TEXT("PRACTICE    /    FIND THE DECOY"):TEXT("DUEL    /    CHOOSE YOUR COVER"),x,y+67,.87f,Mint);
  Label(RoundText,x,y+114,.82f,Mute);
  Label(Score,x+266,y+114,.9f,White);
  Box(x,y+153,371,1,Mute);
  for(int i=0;i<3;i++){
   float ty=y+164+i*46;
   Label(i==0?TEXT("[1]    TOP"):i==1?TEXT("[2]    PANTS"):TEXT("[3]    MOD"),x,ty,.92f,Mute);
   int K=i?P->Choice%6:P->Choice/6%6;
   if(i<2)Box(x+157,ty+2,19,19,Tints[K]);
   Label(i<2?Shades[K]:P->Round==1?TEXT("Unlocks round 2"):P->Upgrade==0?TEXT("Standard"):P->Upgrade==1?TEXT("Focus"):TEXT("Quick reset"),x+191,ty,1,White);
  }
  const TCHAR* Names[]={TEXT("Sam"),TEXT("Maya"),TEXT("Harper"),TEXT("Jordan")};
  Label(TEXT("[4]    LOOK"),x,y+302,.92f,Mute);
  Label(Names[P->Choice/36],x+191,y+302,1,White);
  Label(TEXT("Find your target in the crowd."),x,y+355,.82f,White);
  Label(TEXT("A wrong hit locks you out for 4 seconds."),x,y+381,.82f,Mute);
  Box(x,y+428,373,51,Mint);
  Label(P->Ready?TEXT("WAITING FOR RIVAL"):TEXT("ENTER    /    READY"),x+73,y+442,1,Ink);
  return;
 }
 Box(36,35,363,126,Ink);
 Box(36,35,4,126,Mint);
 Label(FString(TEXT("TARGET    /    "))+Places[P->Map],58,51,.84f,Mint);
 for(int i=0;i<2;i++){
  int K=i?P->Target%6:P->Target/6%6;
  Box(58,89+i*35,19,19,Tints[K]);
  Label(FString(Shades[K])+(i?TEXT(" pants"):TEXT(" top")),89,83+i*35,1.09f,White);
 }
 Box(W-270,35,234,52,Ink);
 Label(RoundText,W-253,51,.85f,Mute);
 Label(Score,W-143,50,.96f,White);
 if(P->Phase>1){
  Box(W/2-227,H/2-58,454,116,Ink);
  Label(P->Phase==2?TEXT("TARGET HIT"):TEXT("YOU WERE HIT"),W/2-155,H/2-38,2,P->Phase==2?Mint:Coral);
  Label(TEXT("Next disguise in a moment"),W/2-135,H/2+18,.92f,Mute);
  return;
 }
 float Time=GetWorld()->GetTimeSeconds(),D=P->Until-Time;
 float Gap=P->Flash>Time?16:6;
 for(int i:{-1,1}){
  Box(W/2+i*Gap-(i<0?9:0),H/2-1,9,2,Ink);
  Box(W/2-1,H/2+i*Gap-(i<0?9:0),2,9,Ink);
 }
 Box(W/2-2,H/2-2,4,4,D>0?Coral:Mint);
 if(D>0){
  Box(W/2-142,H/2+43,284,43,Ink);
  Label(FString::Printf(TEXT("%s   %.1fs"),P->Wrong?TEXT("WRONG TARGET"):TEXT("RESET"),D),W/2-111,H/2+53,.98f,Coral);
 }
 Box(36,H-79,473,43,Ink);
 Label(TEXT("WASD   Move       RMB   Focus       LMB   Silent shot"),52,H-68,.85f,White);
}










