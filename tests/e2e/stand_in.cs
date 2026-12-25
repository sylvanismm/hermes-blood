// Stands in for docker.exe and ssh.exe: notes its arguments, and runs what it's given in Git's bash.
using System; using System.Diagnostics; using System.IO; using System.Linq; using System.Text;
class StandIn {
    static string Quote(string a) {
        var b = new StringBuilder("\""); int s = 0;
        foreach (var c in a) { if (c == '\\') { s++; continue; } b.Append('\\', c == '"' ? s * 2 + 1 : s); s = 0; b.Append(c); }
        return b.Append('\\', s * 2).Append('"').ToString();
    }
    static int Main(string[] args) {
        var me = Path.GetFileNameWithoutExtension(Process.GetCurrentProcess().MainModule.FileName);
        var dir = AppDomain.CurrentDomain.BaseDirectory; var state = Path.Combine(dir, "state.txt");
        for (int i = 0; ; i++) try { File.AppendAllText(Path.Combine(dir, "log.txt"), me + "\t" + string.Join("\t", args).Replace("\n", " ") + "\n"); break; } catch (IOException) { if (i > 50) throw; System.Threading.Thread.Sleep(20); }
        var on = File.Exists(state) && File.ReadAllText(state) == "true";
        if (me == "docker" && args[0] != "exec") {
            if (args[0] == "inspect") { if (!on) { Console.Error.WriteLine("Error: No such object"); return 1; } Console.WriteLine("true"); return 0; }
            File.WriteAllText(state, args[0] == "run" ? "true" : "gone"); Console.WriteLine("0123abc"); return 0;
        }
        if (me == "docker" && !on) { Console.WriteLine("Error response from daemon: No such container: x"); return 1; }
        if (me == "ssh" && args.Contains("me@gone")) { Console.Error.WriteLine("ssh: connect to host gone port 22: Connection refused"); return 255; }
        var p = new ProcessStartInfo(Environment.GetEnvironmentVariable("HERMES_BASH")) { UseShellExecute = false, Arguments = "-c " + Quote(args[args.Length - 1]) };
        using (var run = Process.Start(p)) { run.WaitForExit(); return run.ExitCode; }
    }
}
