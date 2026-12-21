using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using TMPro;
using UnityEngine;
using I2.Loc;

// Only for the isolated test copy. No quest, collection or race actions are invoked.
public static class Views {
 const BindingFlags Flags = BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance;
 static object Get(object obj, string name) {
  if (obj == null) return null;
  var t = obj.GetType();
  var f = t.GetField(name, Flags);
  if (f != null) return f.GetValue(obj);
  var p = t.GetProperty(name, Flags);
  return p == null ? null : p.GetValue(obj, null);
 }
 static Type TypeNamed(string name) {
  foreach (var a in AppDomain.CurrentDomain.GetAssemblies()) {
   var t = a.GetType(name, false); if (t != null) return t;
  }
  return null;
 }
 static UnityEngine.Object[] Loaded(string name) {
  var type = TypeNamed(name);
  if (type == null || !typeof(UnityEngine.Object).IsAssignableFrom(type)) return new UnityEngine.Object[0];
  return Resources.FindObjectsOfTypeAll(type);
 }
 static IEnumerable<object> Items(object o) {
  var seq = o as IEnumerable; if (seq == null || o is string) yield break;
  foreach (var x in seq) if (x != null) yield return x;
 }
 static bool InScene(UnityEngine.Object o, bool active) {
  var c = o as Component;
  return c != null && c.gameObject.scene.IsValid() && (!active || c.gameObject.activeInHierarchy);
 }
 static string Term(object o) { return Get(o, "mTerm") as string ?? ""; }
 static string Local(object o) { return o == null ? "" : o.ToString(); }
 static string RawTranslation(string term) {
  foreach (var source in LocalizationManager.Sources) {
   var data=source.GetTermData(term);
   if(data==null) continue;
   int i=source.GetLanguageIndex(LocalizationManager.CurrentLanguage,false,false);
   if(i>=0 && i<data.Languages.Length) return data.Languages[i];
  }
  return null;
 }
 class Sample {
  public string label, text;
  public TMP_Text target, title;
  public string titleText;
  public Component layout;
  public object museum;
  public bool hasTime;
 }
 static void Add(List<Sample> list, string label, TMP_Text target, object value,
                 TMP_Text title = null, string titleText = null, Component layout = null, object museum = null) {
  string text = Local(value);
  if (target == null || string.IsNullOrWhiteSpace(text)) return;
  list.Add(new Sample {label=label+" "+Term(value),target=target,text=text,title=title,titleText=titleText,layout=layout,museum=museum});
 }
 static void GatherQuests(List<Sample> list, Action<string> log) {
  var views = Loaded("LevelProgress").Where(x=>InScene(x,true)).ToArray();
  foreach (var v in views) {
   var main = Get(v,"mainQuestDescription") as TMP_Text;
   var title = Get(v,"mainQuestTitle") as TMP_Text;
   var scenes = Loaded("SceneData").Cast<object>().ToArray();
   foreach (var s in scenes) {
    if (!(Get(s,"hasMainQuest") is bool) || !(bool)Get(s,"hasMainQuest")) continue;
    var q=Get(s,"mainQuest");
    Add(list,"quest main",main,Get(q,"description"),title,Local(Get(q,"displayName")));
   }
   var side=Items(Get(v,"sideQuestDescriptions")).OfType<TMP_Text>().ToArray();
   // Same real slots, but use the entire I2 quest catalog to include unloaded rooms.
   var allTerms=LocalizationManager.Sources.SelectMany(source=>source.mTerms).ToArray();
   foreach(var term in allTerms.Where(t=>t.Term.StartsWith("Quests_Name_Descriptions/") && !t.Term.EndsWith("Loading_Screen") &&
       (t.Term.Contains("Description") || t.Term.Contains("Sentence")))) {
    bool isMain=term.Term.Contains("/Main_") || term.Term.Contains("/Hub/Description_");
    var target=isMain?main:side.FirstOrDefault(x=>x.gameObject.activeInHierarchy);
    if(target==null)continue;
    string prefix=term.Term.Substring(0,term.Term.LastIndexOf('/')+1);
    var name=allTerms.FirstOrDefault(t=>t.Term.Equals(prefix+"Main_Name",StringComparison.OrdinalIgnoreCase));
    list.Add(new Sample{label="quest synthetic "+term.Term,target=target,text=RawTranslation(term.Term),title=isMain?title:null,titleText=name==null?null:RawTranslation(name.Term)});
   }
   // Use a real side-quest description slot. Its text is restored after each sample.
   var slot=side.FirstOrDefault(x=>x.gameObject.activeInHierarchy) ?? side.FirstOrDefault();
   if (slot != null)
    foreach (var s in scenes)
     foreach (var q in Items(Get(s,"sideQuests")))
      Add(list,"quest side",slot,Get(q,"description"));
  }
  if (!list.Any(x=>x.label.StartsWith("quest"))) log("SKIP views quests: no initialized LevelProgress and quest data");
 }
 static void GatherMuseum(List<Sample> list, Action<string> log) {
  var ui=Loaded("UniqueCollectibleDisplayUI").FirstOrDefault(x=>InScene(x,true));
  if (ui==null) { log("SKIP views museum: no active collectible display"); return; }
  var title=Get(ui,"title") as TMP_Text; var text=Get(ui,"text") as TMP_Text;
  foreach (var item in Loaded("UniqueCollectible").Where(x=>InScene(x,false))) {
   var ci=Get(item,"collectibleItem");
   var data=Get(ci,"ItemData"); var parent=Get(ci,"ParentData");
   Add(list,"museum",text,Get(data,"displayName"),title,Local(Get(parent,"collectMessage")),museum:ui);
  }
  foreach(var term in LocalizationManager.Sources.SelectMany(source=>source.mTerms).Where(t=>t.Term.StartsWith("Collectibles/Artefact/") && t.Term.EndsWith("_Name")))
   if(text!=null)list.Add(new Sample{label="museum synthetic "+term.Term,target=text,text=RawTranslation(term.Term),title=title,titleText=RawTranslation("UI/ArtifactFound"),museum=ui});
  if (!list.Any(x=>x.label.StartsWith("museum"))) log("SKIP views museum: no loaded collectible data");
 }
 static void GatherDlc(List<Sample> list, Action<string> log) {
  var ui=Loaded("DialogueUI").FirstOrDefault(x=>InScene(x,true)) as Component;
  var target=Get(ui,"dialogue_LineText") as TMP_Text;
  if (target==null) { log("SKIP views DLC: no active dialogue UI"); return; }
  int count=0;
  foreach (var npc in Loaded("RaceNPC").Where(x=>InScene(x,false))) {
   var dialogs=Items(Get(Get(Get(npc,"dialogue"),"dialogData"),"dialogs")).ToArray();
   foreach (int n in Enumerable.Range(0,dialogs.Length)) {
    foreach (var entry in Items(Get(dialogs[n],"dialog")))
     foreach (var line in Items(Get(entry,"lines"))) {
      var value=Get(line,"line"); var term=Term(value);
      if (term.IndexOf("EndRace",StringComparison.OrdinalIgnoreCase)<0 &&
          term.IndexOf("Medal",StringComparison.OrdinalIgnoreCase)<0) continue;
      string text=RawTranslation(term);
      if(string.IsNullOrEmpty(text)) continue;
      // These are the values supplied by EndRaceDialogue, formatted without changing global parameters.
      text=text.Replace("{[time]}","01:23:45").Replace("{[record]}","02:34:56");
      list.Add(new Sample {label="DLC "+term,text=text,target=target,layout=ui}); count++;
     }
   }
  }
  if (count==0) {
   log("INFO views DLC: synthetic result terms; no loaded RaceNPC scenario");
   foreach(var term in LocalizationManager.Sources.SelectMany(source=>source.mTerms).Where(t=>t.Term.StartsWith("DLC Challenges/") && (t.Term.Contains("EndRace") || t.Term.Contains("Medal")))) {
    string text=RawTranslation(term.Term);
    if(string.IsNullOrEmpty(text))continue;
    bool timed=text.Contains("{[time]}") || text.Contains("{[record]}");
    text=text.Replace("{[time]}","123:45:67").Replace("{[record]}","124:56:78");
    list.Add(new Sample{label="DLC synthetic "+term.Term,target=target,text=text,layout=ui,hasTime=timed});
   }
  }
 }
 static string ReplaceInputs(string text) {
  if (!text.Contains("<input")) return text;
  var t=TypeNamed("InputIconsData");
  if(t==null) return text;
  var p=t.GetProperty("DATA",BindingFlags.Public|BindingFlags.NonPublic|BindingFlags.Static|BindingFlags.FlattenHierarchy);
  var instance=p==null?null:p.GetValue(null,null);
  var method=t.GetMethod("ReplaceInputsInText",Flags);
  return instance==null || method==null ? text : (string)method.Invoke(instance,new object[]{text});
 }
 static void Invoke(object o,string name) {
  var m=o==null?null:o.GetType().GetMethod(name,Flags,null,Type.EmptyTypes,null);
  if(m!=null) m.Invoke(o,null);
 }
 public static IEnumerator Run(Action<string> log) {
  var all=new List<Sample>();
  try { GatherQuests(all,log); } catch(Exception e) { log("SKIP views quests: "+e.Message); }
  try { GatherMuseum(all,log); } catch(Exception e) { log("SKIP views museum: "+e.Message); }
  try { GatherDlc(all,log); } catch(Exception e) { log("SKIP views DLC: "+e.Message); }
  // Longest distinct localized terms in each category, so the test remains bounded.
  var samples=all.GroupBy(x=>x.label).Select(g=>g.First())
   .GroupBy(x=>x.label.Split(' ')[0]).SelectMany(g=>g.OrderByDescending(x=>x.hasTime).ThenByDescending(x=>x.text.Length).Take(4)).ToArray();
  int index=0;
  foreach(var s in samples) {
   if(s.target==null || (s.museum==null && !s.target.gameObject.activeInHierarchy)) { log("SKIP views inactive text "+s.label); continue; }
   if(s.museum!=null || s.layout!=null) {
    var gui=Loaded("GameGUI").FirstOrDefault(x=>InScene(x,true));
    if(gui!=null)gui.GetType().GetMethod("ShowPause",Flags).Invoke(gui,new object[]{false});
   }
   string old=s.target.text, oldTitle=s.title==null?null:s.title.text;
   bool shown=false, ready=false;
   try {
    if(s.museum!=null) {
     var animator=Get(s.museum,"containerAnimator") as Animator;
     if(animator!=null) shown=animator.GetBool("SHOWN");
     Invoke(s.museum,"Show");
    }
    string rendered=ReplaceInputs(s.text);
    if(s.layout!=null) {
     var player=Get(s.layout,"textPlayer");
     player.GetType().GetMethod("ShowText",Flags).Invoke(player,new object[]{rendered});
     Invoke(player,"SkipTypewriter");
    } else s.target.text=rendered;
    if(s.title!=null && s.titleText!=null) s.title.text=s.titleText;
    if(s.layout!=null) Invoke(s.layout,"UpdateLineLayout");
    Canvas.ForceUpdateCanvases(); ready=true;
   } catch(Exception e) { log("SKIP views render "+s.label+" "+e.Message); }
   try {
    if(ready) {
     yield return new WaitForSecondsRealtime(1);
     if(s.target!=null) {
      if(!s.target.gameObject.activeInHierarchy){log("SKIP views hidden after showing "+s.label);continue;}
      s.target.ForceMeshUpdate();
      log("VIEWS "+s.label+" lines="+s.target.textInfo.lineCount+" overflow="+s.target.isTextOverflowing+
       " preferredHeight="+s.target.preferredHeight+" rectHeight="+s.target.rectTransform.rect.height);
      ScreenCapture.CaptureScreenshot("views-"+(index++).ToString("D2")+".png");
      yield return new WaitForSecondsRealtime(1);
     }
    }
   } finally {
    if(s.target!=null) s.target.text=old;
    if(s.title!=null && oldTitle!=null) s.title.text=oldTitle;
    if(s.museum!=null) Invoke(s.museum,shown?"Show":"Hide");
   }
  }
  log("VIEWS finished screenshots="+index+" (synthetic layout only)");
 }
}
