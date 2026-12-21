using System;
using System.IO;
using System.Linq;
using System.Text;
using System.Collections.Generic;
using System.Security.Cryptography;
using BepInEx;
using HarmonyLib;
using I2.Loc;
using UnityEngine;
using UnityEngine.SceneManagement;
using TMPro;

[BepInPlugin(Id,"Tinykin – Norsk bokmål","0.1.0")]
public sealed class Norsk : BaseUnityPlugin {
 public const string Id="mortelil.tinykin.norsk", Language="Norwegian Bokmal", Code="nb";
 const string Flag="mortelil.tinykin.nb", Label="UI/Settings/"+Language;
 static readonly Dictionary<string,string> Rows=new Dictionary<string,string>(StringComparer.Ordinal);
 static readonly HashSet<LanguageSourceData> Done=new HashSet<LanguageSourceData>();
 static bool ready;
 // This one static credit line is not in I2. Names and line endings stay intact.
 const string CreditEnglish="\r\nand Minnie the Pug\r", CreditNorwegian="\r\nog Minnie the Pug\r";
 static readonly Dictionary<TMP_Text,string> CreditOriginals=new Dictionary<TMP_Text,string>();
 static bool Chosen { get { return PlayerPrefs.GetInt(Flag,0)==1; } }
 static string Hash(string p) {using(var f=File.OpenRead(p))using(var h=SHA256.Create())return BitConverter.ToString(h.ComputeHash(f)).Replace("-","").ToLowerInvariant();}
 static HarmonyMethod Hook(string name) {return new HarmonyMethod(typeof(Norsk),name);}
 void Awake() {
  var h=new Harmony(Id);
  try {
   string dir=Path.GetDirectoryName(Info.Location);
   var meta=File.ReadAllLines(Path.Combine(dir,"build.txt"));
   if(meta.Length!=5 || Hash(typeof(Game).Assembly.Location)!=meta[0] || Hash(typeof(LocalizationManager).Assembly.Location)!=meta[1]
       || Hash(Path.Combine(Application.dataPath,"resources.assets"))!=meta[2] || Hash(Path.Combine(dir,"nb.tsv"))!=meta[3])
     throw new InvalidDataException("Ukjent spillbygg eller endret språkpakke. Bokmål er deaktivert.");
   foreach(var line in File.ReadAllLines(Path.Combine(dir,"nb.tsv"),new UTF8Encoding(false,true))) {
    var parts=line.Split('\t');if(parts.Length!=2)throw new InvalidDataException("Ugyldig tekstfil");
    var utf=new UTF8Encoding(false,true);
    Rows.Add(utf.GetString(Convert.FromBase64String(parts[0])),utf.GetString(Convert.FromBase64String(parts[1])));
   }
   if(Rows.Count!=int.Parse(meta[4]))throw new InvalidDataException("Feil tekstmengde");
   h.Patch(AccessTools.Method(typeof(LocalizationManager),"AddSource"),prefix:Hook(nameof(AddSource)));
   h.Patch(AccessTools.Method(typeof(LocalizationManager),"SelectStartupLanguage"),postfix:Hook(nameof(Startup)));
   h.Patch(AccessTools.Method(typeof(Settings),"SetLanguage"),prefix:Hook(nameof(Select)));
   h.Patch(AccessTools.Method(typeof(Bootstrap),"ToLevel",new[]{typeof(SceneData),typeof(string),typeof(bool)}),postfix:Hook(nameof(LoadingTitle)));
   h.Patch(AccessTools.PropertySetter(typeof(LocalizationManager),"CurrentLanguage"),prefix:Hook(nameof(Change)));
   h.Patch(AccessTools.Method(typeof(PersistentStorage),"SetSetting_String"),prefix:Hook(nameof(SaveI2)));
   ready=true;
   foreach(var s in LocalizationManager.Sources.ToArray())AddSource(s);
   LocalizationManager.OnLocalizeEvent+=ApplyCreditTail;
   SceneManager.sceneLoaded+=SceneLoaded;
   ApplyCreditTail();
   Logger.LogInfo("Bokmålstekster lastet: "+Rows.Count+" felt; registrerer eget språk i I2.");
  } catch(Exception ex) {ready=false;h.UnpatchSelf();Logger.LogError(ex);}
 }
 static void SceneLoaded(Scene scene,LoadSceneMode mode){ApplyCreditTail();}
 static void ApplyCreditTail() {
  if(!ready)return;
  foreach(var t in Resources.FindObjectsOfTypeAll<TMP_Text>()) {
   if(!t.gameObject.scene.IsValid() || t.gameObject.scene.name!="Credits" || t.name!="CreditName" ||
       t.transform.parent==null || t.transform.parent.name!="Partner_SockMonkey")continue;
   if(!CreditOriginals.ContainsKey(t) && t.text.Contains(CreditEnglish))CreditOriginals.Add(t,t.text);
  }
  foreach(var item in CreditOriginals.ToArray()) {
   if(!item.Key){CreditOriginals.Remove(item.Key);continue;}
   string value=LocalizationManager.CurrentLanguage==Language?item.Value.Replace(CreditEnglish,CreditNorwegian):item.Value;
   if(item.Key.text!=value)item.Key.text=value;
  }
 }
 void OnDestroy() {
  LocalizationManager.OnLocalizeEvent-=ApplyCreditTail;
  SceneManager.sceneLoaded-=SceneLoaded;
 }
 static void AddSource(LanguageSourceData __0) {
  if(!ready || Done.Contains(__0))return;
  var s=__0;
  // Only the version-checked central source is owned by this plugin.
  if(!s.mTerms.Any(t=>t.Term=="Ridmi/Info/Jump"))return;
  if(s.mLanguages.Count!=8 || s.mLanguages[0].Code!="en" || s.mTerms.Count!=3650)
   {Debug.LogWarning("Bokmål: uventet I2-tabell; språktillegget brukes ikke på denne kilden.");return;}
  var known=new HashSet<string>(s.mTerms.Select(t=>t.Term),StringComparer.Ordinal);
  if(known.Contains(Label) || known.Count!=s.mTerms.Count || !known.Contains("UI/Settings/FlagImage")) {Debug.LogError("Bokmål: konflikt i I2-tabellen; kilden endres ikke.");return;}
  if(Rows.Keys.Any(k=>!known.Contains(k))){Debug.LogError("Bokmål: ukjent tekst-ID.");return;}
  s.AddLanguage(Language,Code);
  int nb=s.mLanguages.Count-1;
  foreach(var t in s.mTerms) {
   string value; t.Languages[nb]=t.TermType==eTermType.Text && Rows.TryGetValue(t.Term,out value)?value:t.Languages[0];
  }
  var label=s.AddTerm(Label,eTermType.Text,false);
  for(int i=0;i<s.mLanguages.Count;i++)label.Languages[i]="Norsk bokmål";
  // A native-sized Norwegian flag, generated from our code, not copied game art.
  var tex=new Texture2D(22,16,TextureFormat.RGBA32,false);tex.name="TinykinNbFlagTexture";tex.filterMode=FilterMode.Point;
  for(int y=0;y<16;y++)for(int x=0;x<22;x++)tex.SetPixel(x,y,(x>=7&&x<=8)||(y>=7&&y<=8)?new Color32(0,32,91,255):(x>=6&&x<=9)||(y>=6&&y<=9)?Color.white:new Color32(186,12,47,255));
  tex.Apply();var flag=Sprite.Create(tex,new Rect(0,0,22,16),new Vector2(.5f,.5f));flag.name="TinykinNbFlag";
  s.AddAsset(flag);s.GetTermData("UI/Settings/FlagImage",false).Languages[nb]=flag.name;
  s.UpdateDictionary(true);Done.Add(s);
 }
 // CCDigitalDeliveryDisplay has a raised U+002D glyph: center 77.27 vs x-height center 50.56,
 // at face size 158. Keep the actual hyphen and correct only this Norwegian display field.
 static void LoadingTitle(bool __result) {
  if(!ready || !__result || LocalizationManager.CurrentLanguage!=Language)return;
  var bootstrap=AccessTools.Field(typeof(Bootstrap),"_instance").GetValue(null);
  if(bootstrap==null)return;
  var title=AccessTools.Field(typeof(Bootstrap),"levelName").GetValue(bootstrap) as TMP_Text;
  if(title==null || title.font==null || title.font.name!="CCDigitalDeliveryDisplay SDF" || title.text.Contains("<voffset="))return;
  title.text=title.text.Replace("-","<voffset=-0.169em>-</voffset>");
 }
 static void SaveI2(string __0,ref string __1) {if(__0=="I2 Language" && __1==Language)__1="English";}
 static void Startup() {
  if(Chosen && PlayerPrefs.GetString("I2 Language","English")=="English" && Done.Count>0)
   LocalizationManager.SetLanguageAndCode(Language,Code,false,false);
 }
 static void Change(ref string __0) {if(Chosen && __0=="English" && Done.Count>0)__0=Language;}
 static bool Select(string __0) {
  bool norwegian=__0==Language;
  PlayerPrefs.SetInt(Flag,norwegian?1:0);
  if(norwegian) {
   GameGUI.ChangeLanguage(Language);
   SaveGameSystem.SavePreference<string>("Language","English");
   ParseGamecoreLanguage.Language="English";
  }
  PlayerPrefs.Save();return !norwegian;
 }
}
