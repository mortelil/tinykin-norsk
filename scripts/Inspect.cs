using System;
using System.Linq;
using System.Collections.Generic;
using Mono.Cecil;
class Inspect {
 static IEnumerable<TypeDefinition> Walk(TypeDefinition t) {yield return t; foreach(var n in t.NestedTypes) foreach(var x in Walk(n)) yield return x;}
 static void Main(string[] args) {
 var m=ModuleDefinition.ReadModule(args[0]);
 foreach(var t in m.Types.SelectMany(Walk).Where(t=>args.Length==1 || args.Skip(1).Any(n=>t.FullName.Contains(n)))) {
 Console.WriteLine("TYPE "+t.FullName);
 foreach(var f in t.Fields) Console.WriteLine("FIELD "+f+(f.HasConstant?" = "+f.Constant:""));
 foreach(var x in t.Methods){Console.WriteLine("METHOD "+x); if(args.Length>1&&x.HasBody) foreach(var i in x.Body.Instructions) Console.WriteLine(i);}
 }
 }
}
