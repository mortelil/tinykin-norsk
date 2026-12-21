// TEST ONLY: prevents Steam calls in a private copy. Never ship this patcher.
using System.Collections.Generic;
using Mono.Cecil;
using Mono.Cecil.Cil;
public static class Isolate {
 public static IEnumerable<string> TargetDLLs {get {yield return "Game.dll";}}
 public static void Patch(AssemblyDefinition a) {
  var t=a.MainModule.GetType("SteamManager");
  foreach(var m in t.Methods) {
   if(m.Name=="Awake" || m.Name=="OnEnable" || m.Name=="OnDestroy" || m.Name=="Update") {
    m.Body.Instructions.Clear();m.Body.ExceptionHandlers.Clear();m.Body.Variables.Clear();m.Body.Instructions.Add(Instruction.Create(OpCodes.Ret));
   }
   if(m.Name=="get_Initialized") {m.Body.Instructions.Clear();m.Body.Instructions.Add(Instruction.Create(OpCodes.Ldc_I4_0));m.Body.Instructions.Add(Instruction.Create(OpCodes.Ret));}
  }
 }
}
