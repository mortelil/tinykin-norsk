using System;
using System.IO;
using System.Text;
using System.Linq;
using System.Collections;
using System.Security.Cryptography;
using BepInEx;
using I2.Loc;
using UnityEngine;
using TMPro;
[BepInPlugin("local.tinykin.probe","Isolated Tinykin test","1.0")]
public class Probe:BaseUnityPlugin {
 static void Log(string s){File.AppendAllText("probe.log",s+"\n");}
 static void Check(bool ok,string msg){Log((ok?"PASS ":"FAIL ")+msg);if(!ok)throw new Exception(msg);}
 static string Text(string key){return LocalizationManager.GetTranslation(key);}
 static string Hash(string s){using(var h=SHA256.Create())return BitConverter.ToString(h.ComputeHash(Encoding.UTF8.GetBytes(s))).Replace("-","").ToLowerInvariant();}
 void Awake(){Application.runInBackground=true;
  new HarmonyLib.Harmony("local.tinykin.probe").Patch(HarmonyLib.AccessTools.Method(typeof(Bootstrap),"Awake"),prefix:new HarmonyLib.HarmonyMethod(typeof(Probe),"SkipVideo"));
 }
 static void SkipVideo(Bootstrap __instance){HarmonyLib.AccessTools.Field(typeof(Bootstrap),"dontPlayVideo").SetValue(__instance,true);}
 IEnumerator Start() {
  Log("PROFILE "+Application.persistentDataPath);
  yield return null;
  if(UnityEngine.InputSystem.Keyboard.current==null)UnityEngine.InputSystem.InputSystem.AddDevice<UnityEngine.InputSystem.Keyboard>();
  if(UnityEngine.InputSystem.Mouse.current==null)UnityEngine.InputSystem.InputSystem.AddDevice<UnityEngine.InputSystem.Mouse>();

  yield return new WaitForSecondsRealtime(30);
  if(File.Exists("scene-test")){Screen.SetResolution(1280,800,false);yield return new WaitForSecondsRealtime(2);var opening=Resources.FindObjectsOfTypeAll<DialogueUI>().FirstOrDefault(d=>d.gameObject.scene.IsValid() && d.gameObject.activeInHierarchy);
   if(opening!=null && (bool)HarmonyLib.AccessTools.Field(typeof(DialogueUI),"lineShowed").GetValue(opening)) {
    yield return new WaitForEndOfFrame();ScreenCapture.CaptureScreenshot("dialogue.png");yield return new WaitForSecondsRealtime(1);Log("SCENES opening dialogue fully shown screenshot");
   }
   yield return Scenes.Run(Log);Log("DONE");Application.Quit();yield break;}
  try {
   var langs=LocalizationManager.GetAllLanguages();
   Log("START "+LocalizationManager.CurrentLanguage+" languages="+string.Join(",",langs.ToArray()));
   if(File.Exists("expected-start.txt"))Check(LocalizationManager.CurrentLanguage==File.ReadAllText("expected-start.txt").Trim(),"cold start language");
   var s=LocalizationManager.Sources.First(x=>x.mTerms.Any(t=>t.Term=="Ridmi/Info/Jump"));
   var expected=File.ReadAllLines("original-languages.txt");
   for(int l=0;l<8;l++) {
    var sb=new StringBuilder();foreach(var t in s.mTerms.Where(t=>!t.Term.StartsWith("UI/Settings/Norwegian")))sb.Append(Convert.ToBase64String(Encoding.UTF8.GetBytes(t.Term))).Append('\t').Append(Convert.ToBase64String(Encoding.UTF8.GetBytes(t.Languages[l]??""))).Append('\n');
    Check(Hash(sb.ToString())==expected[l],"original language "+l);
   }
   if(File.Exists("vanilla-test")) {
    Check(langs.Count==8,"removed plugin has eight languages");
    Check(LocalizationManager.CurrentLanguage=="English","removed plugin falls back to English");
    Log("DONE");Application.Quit();yield break;
   }
   var settings=Resources.FindObjectsOfTypeAll<Settings>().FirstOrDefault();
   Check(settings!=null,"Settings instance");
   foreach(var language in File.ReadAllText("plan.txt").Trim().Split(',')) {
    if(language=="")continue;
    settings.SetLanguage(language);
    Check(LocalizationManager.CurrentLanguage==language,"selected "+language);
    Log("TEXT "+Text("Ridmi/Info/Jump"));
    if(language=="Norwegian Bokmal") {
     if(!File.Exists("production-test"))Check(Text("Ridmi/Info/Jump").Contains("TEST ÆØÅ æøå"),"test text and UTF-8");
     Check(Text("UI/Settings/Norwegian Bokmal")=="Norsk bokmål","language label");
     Check(s.GetTermData("UI/Settings/FlagImage").Languages[8]=="TinykinNbFlag","flag reference");
    }
   }
   SaveGameSystem.SavePreferenceToFile();PlayerPrefs.Save();
   Log("SAVED I2="+PlayerPrefs.GetString("I2 Language")+" preference="+SaveGameSystem.LoadPreference<string>("Language","")+" flag="+PlayerPrefs.GetInt("mortelil.tinykin.nb"));
   foreach(var f in Resources.FindObjectsOfTypeAll<TMP_FontAsset>())
    if(f.name.StartsWith("CCDigital") || f.name.StartsWith("Balsamiq")) Check("æøåÆØÅ".All(c=>f.HasCharacter(c)),"font "+f.name);
   Log("UI "+string.Join("|",Resources.FindObjectsOfTypeAll<TMP_Text>().Take(20).Select(t=>t.text).ToArray()));
   if(File.Exists("production-test")) {
    int translated=0;
    foreach(var line in File.ReadAllLines("BepInEx/plugins/TinykinNorsk/nb.tsv")) {
     var parts=line.Split('\t');var key=Encoding.UTF8.GetString(Convert.FromBase64String(parts[0]));var val=Encoding.UTF8.GetString(Convert.FromBase64String(parts[1]));
     Check(s.GetTermData(key).Languages[8]==val,"value "+key);translated++;
    }
    Log("TRANSLATED "+translated);
   }
   foreach(var picker in Resources.FindObjectsOfTypeAll<SettingsLanguagePicker>()) {
    picker.InitValue(LocalizationManager.CurrentLanguage);
    Check(picker.languageText.text=="Norsk bokmål","picker label");
    Log("PICKER scene="+picker.gameObject.scene.name+" active="+picker.gameObject.activeInHierarchy);
   }
   if(File.Exists("screenshot-test")) {
    var gui=Resources.FindObjectsOfTypeAll<GameGUI>().First(x=>x.gameObject.scene.IsValid());
    gui.ShowPause(true);
   }
  } catch(Exception ex){Log("ERROR "+ex);}
  yield return new WaitForSecondsRealtime(2);
  if(File.Exists("screenshot-test")) {
   try {
    var gui=Resources.FindObjectsOfTypeAll<GameGUI>().First(x=>x.gameObject.scene.IsValid());gui.SetPauseTab(5);
    var pause=(PauseMenu)HarmonyLib.AccessTools.Field(typeof(GameGUI),"pauseMenu").GetValue(gui);
    HarmonyLib.AccessTools.Method(typeof(TabGroup),"SelectCurrentTab").Invoke(pause.tabGroup,null);
    var picker=Resources.FindObjectsOfTypeAll<SettingsLanguagePicker>().First(x=>x.gameObject.scene.IsValid());
    picker.InitValue("Norwegian Bokmal");
    HarmonyLib.AccessTools.Method(typeof(SettingsLanguagePicker),"NextLanguage").Invoke(picker,null);
    Check(LocalizationManager.CurrentLanguage=="English","picker next wraps to English");
    HarmonyLib.AccessTools.Method(typeof(SettingsLanguagePicker),"PreviousLanguage").Invoke(picker,null);
    Check(LocalizationManager.CurrentLanguage=="Norwegian Bokmal","picker previous selects Bokmal");
    Check(picker.languageText.text=="Norsk bokmål","live picker label");
    SaveGameSystem.SavePreferenceToFile();PlayerPrefs.Save();
    Screen.SetResolution(1280,800,false);
   } catch(Exception ex){Log("ERROR UI "+ex);}
   yield return new WaitForSecondsRealtime(3);
   foreach(var t in Resources.FindObjectsOfTypeAll<TMP_Text>().Where(t=>t.gameObject.activeInHierarchy && t.gameObject.scene.IsValid())) {
    t.ForceMeshUpdate();Log("VISIBLE "+t.name+" | "+t.text+" | overflow="+t.isTextOverflowing);
   }
   ScreenCapture.CaptureScreenshot("probe-screen.png");
   yield return new WaitForSecondsRealtime(3);
  }
  if(File.Exists("screenshot-test")) {
   var tabs=Resources.FindObjectsOfTypeAll<TabButton>().Where(x=>x.gameObject.scene.IsValid() && x.GetComponentsInChildren<TMP_Text>(true).Any(t=>new[]{"Lyd","Video","Kontroller"}.Contains(t.text))).ToArray();
   Log("SETTINGS TABS "+string.Join(",",tabs.Select(x=>x.name).ToArray()));
   foreach(var tab in tabs) {
    TabButton.Select(tab);yield return new WaitForSecondsRealtime(1);
    ScreenCapture.CaptureScreenshot("tab-"+tab.name+".png");yield return new WaitForSecondsRealtime(1);
   }
   var gui=Resources.FindObjectsOfTypeAll<GameGUI>().First(x=>x.gameObject.scene.IsValid());gui.ShowPause(false);
   yield return new WaitForSecondsRealtime(2);
   ScreenCapture.CaptureScreenshot("dialogue.png");yield return new WaitForSecondsRealtime(1);
   var dialogue=Resources.FindObjectsOfTypeAll<DialogueUI>().First(x=>x.gameObject.scene.IsValid());
   var player=HarmonyLib.AccessTools.Field(typeof(DialogueUI),"textPlayer").GetValue(dialogue);
   HarmonyLib.AccessTools.Method(player.GetType(),"ShowText",new[]{typeof(string)}).Invoke(player,new object[]{"TEST ÆØÅ æøå"});
   yield return new WaitForSecondsRealtime(3);
   ScreenCapture.CaptureScreenshot("glyphs.png");yield return new WaitForSecondsRealtime(1);
  }
  if(File.Exists("layout-ids.txt")) {
   var dialogue=Resources.FindObjectsOfTypeAll<DialogueUI>().First(x=>x.gameObject.scene.IsValid());
   var player=HarmonyLib.AccessTools.Field(typeof(DialogueUI),"textPlayer").GetValue(dialogue);
   var text=(TMP_Text)HarmonyLib.AccessTools.Field(typeof(DialogueUI),"dialogue_LineText").GetValue(dialogue);
   var icons=(InputIconsData)HarmonyLib.AccessTools.PropertyGetter(typeof(InputIconsData),"DATA").Invoke(null,null);
   int index=0;
   foreach(var id in File.ReadAllLines("layout-ids.txt")) {
    HarmonyLib.AccessTools.Method(player.GetType(),"ShowText",new[]{typeof(string)}).Invoke(player,new object[]{icons.ReplaceInputsInText(Text(id))});
    HarmonyLib.AccessTools.Method(player.GetType(),"SkipTypewriter").Invoke(player,null);
    yield return null;
    HarmonyLib.AccessTools.Method(typeof(DialogueUI),"UpdateLineLayout").Invoke(dialogue,null);
    yield return new WaitForSecondsRealtime(.5f);
    text.ForceMeshUpdate();
    Log("LAYOUT "+id+" | lines="+text.textInfo.lineCount+" | height="+text.preferredHeight+"/"+text.rectTransform.rect.height+" | overflow="+text.isTextOverflowing);
    ScreenCapture.CaptureScreenshot("layout-"+(index++).ToString("D2")+".png");
    yield return new WaitForSecondsRealtime(.5f);
   }
  }
  if(File.Exists("views-test")) {
   var gui=Resources.FindObjectsOfTypeAll<GameGUI>().First(x=>x.gameObject.scene.IsValid());
   gui.ShowPause(true);yield return new WaitForSecondsRealtime(1);gui.SetPauseTab(1);
   var pause=(PauseMenu)HarmonyLib.AccessTools.Field(typeof(GameGUI),"pauseMenu").GetValue(gui);
   HarmonyLib.AccessTools.Method(typeof(TabGroup),"SelectCurrentTab").Invoke(pause.tabGroup,null);
   yield return new WaitForSecondsRealtime(1);
   foreach(var v in Resources.FindObjectsOfTypeAll<LevelProgress>().Where(x=>x.gameObject.scene.IsValid())) {
    var container=(GameObject)HarmonyLib.AccessTools.Field(typeof(LevelProgress),"mainQuestContainer").GetValue(v);
    container.SetActive(true);
   }
   yield return Views.Run(Log);
  }
  if(File.Exists("credits-test")) {
   Bootstrap.ToCredits();
   TMP_Text credit=null;
   for(int i=0;i<25 && credit==null;i++) {
    yield return new WaitForSecondsRealtime(1);
    credit=Resources.FindObjectsOfTypeAll<TMP_Text>().FirstOrDefault(t=>t.gameObject.scene.name=="Credits" && t.name=="CreditName" && t.transform.parent!=null && t.transform.parent.name=="Partner_SockMonkey");
   }
   Check(credit!=null,"live static credit block");
   string norwegian=credit.text;
   Check(norwegian.EndsWith("\r\nog Minnie the Pug\r"),"static credit conjunction in Bokmal");
   PlayerPrefs.SetInt("mortelil.tinykin.nb",0);LocalizationManager.CurrentLanguage="English";
   yield return new WaitForSecondsRealtime(1);
   string english=credit.text;
   Check(english.EndsWith("\r\nand Minnie the Pug\r"),"static credit restored in English");
   Check(norwegian==english.Replace("\r\nand Minnie the Pug\r","\r\nog Minnie the Pug\r"),"all credit names and CRLF preserved");
   PlayerPrefs.SetInt("mortelil.tinykin.nb",1);LocalizationManager.CurrentLanguage="Norwegian Bokmal";PlayerPrefs.Save();
   yield return new WaitForSecondsRealtime(1);
   Check(credit.text==norwegian,"static credit switches back to Bokmal");
  }
  Log("DONE");
  Application.Quit();
 }
}
