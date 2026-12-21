// TEST ONLY. Run in a separate game copy and Wine prefix, never in a normal profile.
using System;
using System.Collections;
using System.IO;
using System.Linq;
using System.Reflection;
using TMPro;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.LowLevel;
using UnityEngine.InputSystem.Users;

public static class Scenes {
 const BindingFlags Flags=BindingFlags.Public|BindingFlags.NonPublic|BindingFlags.Instance|BindingFlags.Static|BindingFlags.FlattenHierarchy;
 static Type TypeNamed(string name) {
  foreach(var a in AppDomain.CurrentDomain.GetAssemblies()) {
   var t=a.GetType(name,false); if(t!=null)return t;
  }
  throw new InvalidOperationException("Missing type "+name);
 }
 static object Get(object target,string name) {
  var t=target as Type ?? (target==null?null:target.GetType());
  if(t==null)return null;
  var instance=target is Type?null:target;
  var f=t.GetField(name,Flags); if(f!=null)return f.GetValue(instance);
  var p=t.GetProperty(name,Flags);
  try {return p==null?null:p.GetValue(instance,null);}
  catch(TargetInvocationException ex) {if(ex.InnerException is NullReferenceException)return null;throw;}
 }
 static bool Bool(object obj,string name) { return Get(obj,name) is bool && (bool)Get(obj,name); }
 static string Name(object scene) { return Get(scene,"sceneName") as string ?? ""; }
 static bool Loaded(object scene) {
  if(Bool(TypeNamed("Bootstrap"),"IsLoadingLevel"))return false;
  var instance=Get(TypeNamed("Game"),"INSTANCE");
  var actual=Get(Get(instance,"levelDescription"),"sceneData") ?? Get(Get(TypeNamed("LevelDescription"),"INSTANCE"),"sceneData");
  return actual!=null && (ReferenceEquals(actual,scene) || Name(actual)==Name(scene));
 }
 static bool Ready(object scene) {
  if(!Loaded(scene))return false;
  var game=TypeNamed("Game");
  var instance=Get(game,"INSTANCE"); var player=Get(game,"PLAYER");
  if(instance==null || player==null || !Bool(game,"IsGameStarted") ||
     Bool(instance,"IsPaused") || Bool(player,"ControlsLocked"))return false;
  var camera=Get(TypeNamed("PlayerCamera"),"INSTANCE");
  return camera!=null && !Bool(camera,"IsCinematic") && !Bool(camera,"IsInCinematicTransition");
 }
 static string DialogueText() {
  var type=TypeNamed("DialogueUI");
  foreach(var o in Resources.FindObjectsOfTypeAll(type)) {
   var c=o as Component;
   if(c==null || !c.gameObject.scene.IsValid() || !c.gameObject.activeInHierarchy)continue;
   var text=Get(o,"dialogue_LineText") as TMP_Text;
   if(text!=null && text.gameObject.activeInHierarchy)return text.text ?? "";
  }
  return "";
 }
 static IEnumerator SettingsShot(Action<string> log,string stem) {
  var gui=Resources.FindObjectsOfTypeAll<GameGUI>().FirstOrDefault(x=>x.gameObject.scene.IsValid());
  if(gui==null)yield break;
  gui.ShowPause(true);yield return new WaitForSecondsRealtime(.5f);gui.SetPauseTab(5);
  var pause=(PauseMenu)HarmonyLib.AccessTools.Field(typeof(GameGUI),"pauseMenu").GetValue(gui);
  HarmonyLib.AccessTools.Method(typeof(TabGroup),"SelectCurrentTab").Invoke(pause.tabGroup,null);
  yield return new WaitForSecondsRealtime(1);
  yield return new WaitForEndOfFrame();ScreenCapture.CaptureScreenshot(stem+"-settings.png");
  log("SCENES SETTINGS screenshot language="+I2.Loc.LocalizationManager.CurrentLanguage);
  yield return new WaitForSecondsRealtime(1);gui.ShowPause(false);
 }
 static string Safe(string s) {
  return new string(s.Select(c=>char.IsLetterOrDigit(c)||c=='_'||c=='-'?c:'_').ToArray());
 }
 public static IEnumerator Run(Action<string> log) {
  if(!File.Exists("scene-test"))yield break;
  string path=Application.persistentDataPath;
  log("SCENES PROFILE "+path);
  string normalized=path.Replace('\\','/').TrimEnd('/');
  const string expected="C:/users/steamuser/AppData/LocalLow/tinyBuild Games/Tinykin";
  if(Environment.GetEnvironmentVariable("TINYKIN_SCENE_TEST_PROFILE")!="prefix-scenes" ||
      !string.Equals(normalized,expected,StringComparison.OrdinalIgnoreCase)) {
   log("SCENES REFUSED: private profile authorization or path mismatch"); yield break;
  }
  int[] indices;
  Array scenes;
  MethodInfo load;
  try {
   indices=File.ReadAllText("scene-test").Split(new[]{',','\n','\r',' ','\t'},StringSplitOptions.RemoveEmptyEntries)
     .Select(int.Parse).Distinct().ToArray();
   var dataType=TypeNamed("GameData");
   scenes=Get(dataType,"DATA") is object data ? Get(data,"gameScenes") as Array : null;
   load=TypeNamed("Bootstrap").GetMethods(Flags).FirstOrDefault(m=>m.Name=="ToLevel" &&
      m.GetParameters().Length==3 && m.GetParameters()[1].ParameterType==typeof(string) &&
      m.GetParameters()[2].ParameterType==typeof(bool));
   if(scenes==null || load==null || indices.Length==0 || indices.Any(i=>i<0 || i>=scenes.Length))
    throw new InvalidOperationException("Invalid scene list or missing API");
  } catch(Exception e) { log("SCENES ERROR "+e); yield break; }
  foreach(int index in indices) {
   var scene=scenes.GetValue(index); string name=Name(scene);
   if(scene==null || name=="") {log("SCENES ERROR invalid scene "+index);continue;}
   // ToLevel saves when a Game already exists. The profile guard is deliberately mandatory.
   bool accepted=false;
   try { accepted=(Loaded(scene) && !File.Exists("loading-test")) || (bool)load.Invoke(null,new object[]{scene,"",false}); }
   catch(Exception e) {log("SCENES LOAD ERROR "+name+" "+e);}
   if(!accepted) {log("SCENES REJECTED "+name);continue;}
   log("SCENES requested "+index+" "+name+" spawn="+Get(scene,"defaultStartPosition"));
   string stem="scene-"+index.ToString("D2")+"-"+Safe(name);
   if(File.Exists("loading-test")) {
    yield return new WaitForSecondsRealtime(1);
    var bootstrap=Resources.FindObjectsOfTypeAll<Bootstrap>().FirstOrDefault(b=>b.gameObject.scene.IsValid());
    var title=Get(bootstrap,"levelName") as TMP_Text;
    if(title!=null){title.ForceMeshUpdate(true);log("LOADING TITLE "+title.text+" font="+title.font.name+" style="+title.fontStyle+" size="+title.fontSize);}
    yield return new WaitForEndOfFrame();ScreenCapture.CaptureScreenshot(stem+"-loading.png");
    if(File.Exists("loading-only")){yield return new WaitForSecondsRealtime(1);log("LOADING only finished");yield break;}
   }
   float deadline=Time.realtimeSinceStartup+120f, observeUntil=float.PositiveInfinity;
   float nextPress=0f, nextState=0f, shotEarliest=0f;
   int stable=0, lines=0, presses=0;
   bool loaded=false, ready=false, pendingShot=false;
   string last="";
   var keyboard=Keyboard.current;
   bool createdKeyboard=keyboard==null;
   if(createdKeyboard)keyboard=InputSystem.AddDevice<Keyboard>("SceneTestKeyboard");
   try {
    // Reuse the current keyboard so the game's existing action bindings see the events.
    var input=Resources.FindObjectsOfTypeAll<PlayerInput>()
      .FirstOrDefault(x=>x!=null && x.enabled && x.gameObject.scene.IsValid() && x.user.valid);
    if(input!=null) {
     if(input.currentControlScheme!="KeyboardAndMouse" && Mouse.current!=null) {
      bool hasScheme=false;
      foreach(var scheme in input.actions.controlSchemes)
       if(scheme.name=="KeyboardAndMouse")hasScheme=true;
      if(hasScheme) {
       input.SwitchCurrentControlScheme("KeyboardAndMouse",keyboard,Mouse.current);
       log("SCENES switched PlayerInput to KeyboardAndMouse");
      }
     }
     bool paired=false;
     foreach(var device in input.user.pairedDevices)if(device==keyboard)paired=true;
     if(!paired) {
      InputUser.PerformPairingWithDevice(keyboard,input.user);
      log("SCENES paired keyboard with PlayerInput");
     }
    }
    while(Time.realtimeSinceStartup<deadline && Time.realtimeSinceStartup<observeUntil) {
     if(Time.realtimeSinceStartup>=nextState) {
      var gi=Get(TypeNamed("Game"),"INSTANCE");
      log("SCENES STATE loading="+Bool(TypeNamed("Bootstrap"),"IsLoadingLevel")+" game="+(gi!=null)+" scene="+Name(Get(Get(gi,"levelDescription"),"sceneData"))+" dialogue="+Bool(TypeNamed("DialogueUI"),"IsInDialogue"));
      nextState=Time.realtimeSinceStartup+10f;
     }
     bool nowLoaded=false, nowReady=false;
     try {nowLoaded=Loaded(scene);nowReady=nowLoaded && Ready(scene);}
     catch(Exception e) {log("SCENES readiness error "+e.Message);break;}
     if(nowLoaded && !loaded) {
      loaded=true; log("SCENES loaded "+name+" (intro may still be active)");
      yield return new WaitForEndOfFrame();
      ScreenCapture.CaptureScreenshot(stem+"-loaded.png");
     }
     stable=nowReady?stable+1:0;
     if(stable>=30 && !ready) {
      ready=true; log("SCENES ready "+index+" "+name+" (visit only)");
      observeUntil=Time.realtimeSinceStartup+12f;
      yield return new WaitForEndOfFrame();
      ScreenCapture.CaptureScreenshot(stem+".png");
     }
     bool inDialog=nowLoaded && Bool(TypeNamed("DialogueUI"),"IsInDialogue");
     if(ready && (!nowReady || inDialog))observeUntil=Time.realtimeSinceStartup+12f;
     string line=inDialog?DialogueText():"";
     if(line.Length>0 && line!=last) {
      last=line; lines++; log("SCENES DIALOGUE "+name+" | "+line);
      pendingShot=true;shotEarliest=Time.realtimeSinceStartup+.1f;
     }
     if(pendingShot && Time.realtimeSinceStartup>=shotEarliest) {
      var dialogue=Resources.FindObjectsOfTypeAll<DialogueUI>().FirstOrDefault(d=>d.gameObject.scene.IsValid() && d.gameObject.activeInHierarchy);
      if(dialogue!=null && Bool(dialogue,"lineShowed")) {
       yield return new WaitForEndOfFrame();
       ScreenCapture.CaptureScreenshot(stem+"-dialog-"+lines.ToString("D2")+".png");pendingShot=false;
       log("SCENES fully shown dialogue captured "+name+" #"+lines);
      }
     }
     if(inDialog && Time.realtimeSinceStartup>=nextPress) {
      InputSystem.QueueStateEvent(keyboard,new KeyboardState(Key.Space));
      presses++; log("SCENES virtual Space "+name+" #"+presses);
      yield return null;
      InputSystem.QueueStateEvent(keyboard,new KeyboardState());
      nextPress=Time.realtimeSinceStartup+2f;
     }
     if(!inDialog)last="";
     yield return null;
    }
    ready=ready && Ready(scene) && !Bool(TypeNamed("DialogueUI"),"IsInDialogue");
    if(!ready) {
     log("SCENES TIMEOUT or not ready "+name+" loaded="+loaded+" (visit incomplete)");
     yield return new WaitForEndOfFrame();
     ScreenCapture.CaptureScreenshot(stem+"-incomplete.png");
    }
   } finally {
    if(createdKeyboard && keyboard!=null && keyboard.added)InputSystem.RemoveDevice(keyboard);
   }
   if(ready)yield return SettingsShot(log,stem);
   log("SCENES visited "+name+" loaded="+loaded+" ready="+ready+" dialogueLines="+lines+" presses="+presses+" (not full playthrough)");
   // Give screenshot and scene operations time to settle before the next transition.
   yield return new WaitForSecondsRealtime(1f);
  }
  log("SCENES finished (requested visits only)");
 }
}
