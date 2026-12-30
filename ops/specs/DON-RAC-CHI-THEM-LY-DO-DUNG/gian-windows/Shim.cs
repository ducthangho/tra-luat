using System; using System.Diagnostics; using System.IO; using System.Reflection;
class P { static int Main() {
  string ten = Path.GetFileNameWithoutExtension(Assembly.GetExecutingAssembly().Location).ToLower();
  string c = Environment.CommandLine; int i = 0;
  if (c.StartsWith("\"")) { i = c.IndexOf('"', 1) + 1; } else { while (i < c.Length && c[i] != ' ' && c[i] != '\t') i++; }
  string duoi = c.Substring(i);
  Func<string,string> E = Environment.GetEnvironmentVariable;
  string kich = null;
  bool can = ten != "git" || E("DON_RAC_TEST_LS_THEM") != null || E("DON_RAC_TEST_LS_DOI") != null || E("DON_RAC_TEST_PUSH_LOI") != null || E("DON_RAC_TEST_CAS") != null;
  if (can) foreach (string d in (E("PATH") ?? "").Split(';')) { if (d == "") continue; string p; try { p = Path.Combine(d, ten); } catch { continue; }
    if (File.Exists(p)) { using (var f = File.OpenRead(p)) { if (f.ReadByte() == '#' && f.ReadByte() == '!') { kich = p; break; } } } }
  string exe, ds;
  if (kich != null) { exe = E("RIG_PY"); ds = "-B \"" + kich + "\"" + duoi; } else { exe = E("RIG_" + ten.ToUpper()); ds = duoi; }
  if (string.IsNullOrEmpty(exe)) { Console.Error.WriteLine("RIG: khong co " + ten); return 127; }
  var s = new ProcessStartInfo(exe, ds) { UseShellExecute = false };
  using (var p = Process.Start(s)) { p.WaitForExit(); return p.ExitCode; }
} }
