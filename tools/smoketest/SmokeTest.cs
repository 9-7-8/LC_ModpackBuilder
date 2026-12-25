using System;
using System.Collections;
using System.IO;
using System.Linq;
using System.Text;
using BepInEx;
using UnityEngine;

namespace ModpackBuilderSmokeTest
{
    /// <summary>One quick run through a profile, only with --mb-smoke on the command line (test profiles only):
    /// host a LAN game on a throwaway save, land on the first moon, die, wait for the ship to leave, quit.
    /// Writes BepInEx/mb-smoke.txt (steps, plus every error and exception the game logged, tagged with the step).</summary>
    [BepInPlugin("modpackbuilder.smoketest", "Modpack Builder smoke test", "1.0.0")]
    public partial class SmokeTest : BaseUnityPlugin
    {
        internal static string Out => Path.Combine(Paths.BepInExRootPath, "mb-smoke.txt");

        void Awake()
        {
            if (!Environment.GetCommandLineArgs().Contains("--mb-smoke")) return;
            File.WriteAllText(Out, "RUNNING\n");
            var go = new GameObject("MBSmokeTest") { hideFlags = HideFlags.HideAndDontSave };
            DontDestroyOnLoad(go);
            var driver = go.AddComponent<Driver>();
            UnityEngine.SceneManagement.SceneManager.sceneLoaded += (s, m) => { CheckTerminal("before Terminal.Start"); driver.StartCoroutine(CheckLater()); };
        }

        /// <summary>Runs after scene Awakes, before Terminal.Start: names every terminal keyword other mods left broken
        /// (null entry, no word, info/buy nouns with no noun or result), which crash mods that read them all (DawnLib).</summary>
        static IEnumerator CheckLater() { yield return null; yield return null; CheckTerminal("after Terminal.Start"); }

        static void CheckTerminal(string when)
        {
            var t = FindObjectOfType<Terminal>();
            if (t == null || t.terminalNodes == null) return;
            var log = BepInEx.Logging.Logger.CreateLogSource("MB terminal check");
            var all = t.terminalNodes.allKeywords ?? new TerminalKeyword[0];
            for (int i = 0; i < all.Length; i++)
            {
                var k = all[i];
                if (k == null) { log.LogWarning($"{when}: allKeywords[{i}] is null"); continue; }
                if (string.IsNullOrEmpty(k.word)) log.LogWarning($"{when}: allKeywords[{i}] '{k.name}' has no word");
                if (k.compatibleNouns == null) continue;
                for (int j = 0; j < k.compatibleNouns.Length; j++)
                {
                    var c = k.compatibleNouns[j];
                    if (c != null && c.noun != null && c.result != null && c.result.displayText == null)
                        log.LogWarning($"{when}: '{k.word}' -> '{c.noun.word}' result '{c.result.name}' has no displayText");
                    if (c == null || c.noun == null || c.result == null)
                        log.LogWarning($"{when}: '{k.word}' compatibleNouns[{j}]: {(c == null ? "null" : c.noun == null ? "no noun (result '" + c.result?.name + "')" : "no result (noun '" + c.noun.word + "')")}");
                }
            }
            log.LogInfo($"{when}: checked {all.Length} keywords");
        }

        internal partial class Driver : MonoBehaviour
        {
            const string SaveName = "MBSmokeTest";
            static float GiveUpAfter => LanScenario ? 1500f : KillTestsWanted ? 2400f : Arg("--mb-moons=") != null ? 1750f : Environment.GetCommandLineArgs().Contains("--mb-late-join") ? 1500f : 900f;
            readonly StringBuilder steps = new StringBuilder(), errors = new StringBuilder();
            string phase = "loading";
            int errorCount, exceptionCount;
            bool quitting;
            // --mb-stop-on-error: end the run at the first error or exception (2026-12-04, her ask: don't sit through a whole
            // run once a pack is known to be broken). Waits 3 s so Blame Finder can name the mod, then writes and quits.
            static readonly bool StopOnError = Environment.GetCommandLineArgs().Contains("--mb-stop-on-error");
            volatile string firstError; float firstErrorAt = -1f;
            readonly StringBuilder early = new StringBuilder();   // what ReadEarlyErrors found (or why it couldn't)

            // Three ways an error reaches us (2026-12-04, QUEUE 5j: a Sell Bodies run counted 0 errors though it had two):
            // Unity's log; BepInEx log sources (a plugin's Logger.LogError never reaches Unity's log); and everything
            // logged before this Awake (BepInEx loads plugins in GUID order, so most mods' Awake runs before ours),
            // read back from BepInEx's LogOutput.log.
            void Awake()
            {
                OwnHarmonyLog();
                WatchScenarioLogs();
                Application.logMessageReceivedThreaded += OnLog;
                BepInEx.Logging.Logger.Listeners.Add(new BepListener(this));
                try { ReadEarlyErrors(); } catch (Exception e) { early.AppendLine($"couldn't read the errors logged before the smoke test loaded: {e.GetType().Name}: {e.Message}"); }
            }

            void OnLog(string msg, string stack, LogType type)
            {
                if (type != LogType.Error && type != LogType.Exception && type != LogType.Assert) return;
                Count(phase, type == LogType.Exception, type.ToString(), msg, stack);
            }

            void Count(string when, bool exception, string kind, string msg, string stack)
            {
                lock (errors)
                {
                    if (exception) exceptionCount++; else errorCount++;
                    if (firstError == null) firstError = $"[{when}] {kind}: {(msg ?? "").Split('\n')[0]}";
                    if (errors.Length < 400000)
                        errors.AppendLine($"[{when}] {kind}: {msg}\n    {string.Join("\n    ", (stack ?? "").Split('\n').Where(l => l.Trim().Length > 0).Take(6))}");
                }
            }

            /// <summary>Errors from BepInEx log sources (plugins' own loggers, BepInEx itself). Unity's own messages
            /// come to OnLog directly, so BepInEx's copy of them ("Unity Log") is skipped.</summary>
            sealed class BepListener : BepInEx.Logging.ILogListener
            {
                readonly Driver d;
                [ThreadStatic] static bool busy;
                internal BepListener(Driver d) { this.d = d; }
                public void LogEvent(object sender, BepInEx.Logging.LogEventArgs e)
                {
                    if ((e.Level & (BepInEx.Logging.LogLevel.Error | BepInEx.Logging.LogLevel.Fatal)) == 0 || busy) return;
                    if (e.Source == null || e.Source is BepInEx.Logging.UnityLogSource || e.Source.SourceName == "Unity Log") return;
                    busy = true;
                    try { d.Count(d.phase, false, $"{e.Level} from {e.Source.SourceName}", e.Data?.ToString() ?? "", ""); }
                    catch { }
                    finally { busy = false; }
                }
                public void Dispose() { }
            }

            /// <summary>Every Error/Fatal entry already in this game's LogOutput.log (written before this Awake).</summary>
            void ReadEarlyErrors()
            {
                var disk = BepInEx.Logging.Logger.Listeners.OfType<BepInEx.Logging.DiskLogListener>().FirstOrDefault();
                if (disk?.LogWriter == null) { early.AppendLine("BepInEx's disk log is off: errors logged before the smoke test loaded aren't counted"); return; }
                if (!disk.WriteFromUnityLog) early.AppendLine("BepInEx.cfg WriteUnityLog is off: Unity errors logged before the smoke test loaded aren't counted");
                disk.LogWriter.Flush();
                string path = LogFileOf(disk.LogWriter) ?? Path.Combine(Paths.BepInExRootPath, "LogOutput.log");
                var entry = new System.Text.RegularExpressions.Regex(@"^\[(Error|Fatal) *: *([^\]]*?)\] ?(.*)$");
                int found = 0;
                // The log is read a line at a time, keeping only the entry being put together. Reading it whole (then a copy
                // without '\r', then every line as a string) took about 6 times its size on disk, 6 to 30 MB for a 1 to 5 MB log,
                // and Mono rarely gives a heap's high-water mark back: every commit figure of the run read higher for it.
                System.Text.RegularExpressions.Match open = null;   // the Error/Fatal entry whose lines are being gathered
                var body = new StringBuilder();
                void Close()
                {
                    if (open == null) return;
                    string msg = body.ToString().TrimEnd(), stack = "";
                    int st = msg.IndexOf("\nStack trace:\n", StringComparison.Ordinal);
                    if (st >= 0) { stack = msg.Substring(st + 14); msg = msg.Substring(0, st); }
                    string source = open.Groups[2].Value.Trim();
                    bool unity = source == "Unity Log";
                    Count("before the smoke test loaded", unity && st >= 0, unity ? (st >= 0 ? "Exception" : "Error") : $"{open.Groups[1].Value} from {source}", msg, stack);
                    found++;
                    open = null;
                }
                using (var fs = new FileStream(path, FileMode.Open, FileAccess.Read, FileShare.ReadWrite | FileShare.Delete))
                using (var r = new StreamReader(fs))
                    foreach (var line in LinesOf(r))
                    {
                        // an entry runs on until the next line that starts a log entry
                        if (open != null && !line.StartsWith("[")) { body.Append('\n').Append(line); continue; }
                        Close();
                        var m = entry.Match(line);
                        if (!m.Success) continue;
                        open = m;
                        body.Clear().Append(m.Groups[3].Value);
                    }
                Close();
                early.AppendLine($"{found} error(s) logged before the smoke test loaded (read from {Path.GetFileName(path)})");
            }

            /// <summary>A text's lines one at a time, split at '\n' with every '\r' dropped, and a last line (empty after a final
            /// line break): what Replace("\r", "").Split('\n') gives, without holding the text.</summary>
            static System.Collections.Generic.IEnumerable<string> LinesOf(TextReader r)
            {
                var line = new StringBuilder();
                var buffer = new char[4096];
                int n;
                while ((n = r.Read(buffer, 0, buffer.Length)) > 0)
                    for (int i = 0; i < n; i++)
                    {
                        if (buffer[i] == '\n') { yield return line.ToString(); line.Clear(); }
                        else if (buffer[i] != '\r') line.Append(buffer[i]);
                    }
                yield return line.ToString();
            }

            /// <summary>The file BepInEx's disk log writes to: LogOutput.log, or LogOutput.log.1... when another game
            /// on this PC (lan.py's second client) has the first one open.</summary>
            static string LogFileOf(TextWriter w)
            {
                for (int depth = 0; w != null && depth < 3; depth++)
                {
                    if (w is StreamWriter sw) return (sw.BaseStream as FileStream)?.Name;
                    var inner = w.GetType().GetFields(System.Reflection.BindingFlags.Instance | System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Public)
                        .FirstOrDefault(f => typeof(TextWriter).IsAssignableFrom(f.FieldType));
                    w = inner?.GetValue(w) as TextWriter;
                }
                return null;
            }

            static string Arg(string prefix) => Environment.GetCommandLineArgs().FirstOrDefault(a => a.StartsWith(prefix))?.Substring(prefix.Length);

            void Step(bool ok, string what) => steps.AppendLine($"{Time.realtimeSinceStartup,7:0.0} s  {(ok ? "OK  " : "FAIL")} {what}");

            void Start() => StartCoroutine(LanWanted ? LanRun() : Run());

            void Update()
            {
                Heartbeat();
                if (!quitting && Time.realtimeSinceStartup > GiveUpAfter) Finish($"GAVE UP after {GiveUpAfter:0} s during '{phase}'");
                if (StopOnError && !quitting && firstError != null)
                {
                    if (firstErrorAt < 0f) firstErrorAt = Time.realtimeSinceStartup;
                    else if (Time.realtimeSinceStartup - firstErrorAt > 3f) Finish($"STOPPED AT FIRST ERROR ({firstError})");
                }
            }

            static void DeleteSave()
            {
                foreach (var n in new[] { SaveName, SaveName + ".moddata" })
                    try { var f = Path.Combine(Application.persistentDataPath, n); if (File.Exists(f)) File.Delete(f); } catch { }
            }

            IEnumerator Run()
            {
                phase = "main menu";
                PreInitSceneScript pre = null;
                for (float t = 0; t < 300 && pre == null; t += 0.5f) { pre = FindObjectOfType<PreInitSceneScript>(); yield return new WaitForSecondsRealtime(0.5f); }
                // IngamePlayerSettings.waitToLoadSettings needs PreInitSceneScript 0.5 s after start; choosing at once
                // left the scene first and logged a NullReferenceException in every run (2026-12-04).
                if (pre != null) { yield return new WaitForSecondsRealtime(2f); pre = FindObjectOfType<PreInitSceneScript>(); }
                if (pre != null) pre.ChooseLaunchOption(false);
                MenuManager menu = null;
                for (float t = 0; t < 180; t += 0.5f)
                {
                    menu = FindObjectOfType<MenuManager>();
                    if (menu != null && !menu.isInitScene) break;
                    menu = null;
                    yield return new WaitForSecondsRealtime(0.5f);
                }
                Step(menu != null, "reached the main menu");
                if (menu == null) { Finish("INCOMPLETE"); yield break; }
                yield return new WaitForSecondsRealtime(20f);

                phase = "hosting";
                DeleteSave();
                var gnm = GameNetworkManager.Instance;
                gnm.currentSaveFileName = SaveName;
                gnm.lobbyHostSettings = new HostSettings("Modpack Builder test", false);
                gnm.StartHost();
                for (float t = 0; t < 180; t += 0.5f)
                {
                    var s0 = StartOfRound.Instance;
                    if (s0 != null && s0.localPlayerController != null && s0.inShipPhase && TimeOfDay.Instance != null) break;
                    yield return new WaitForSecondsRealtime(0.5f);
                }
                var sor = StartOfRound.Instance;
                Step(sor != null && sor.localPlayerController != null, "new save, in the ship");
                if (sor == null || sor.localPlayerController == null) { Finish("INCOMPLETE"); yield break; }
                yield return new WaitForSecondsRealtime(15f);

                // --mb-moons=A,B,C: a moon tour instead of the one landing (2026-12-06, friends pack D2: land on each new moon)
                string tour = Arg("--mb-moons=");
                if (tour != null) { yield return MoonTour(sor, tour.Split(',').Select(s => s.Trim()).Where(s => s.Length > 0).ToArray()); yield break; }

                string moon = Arg("--mb-moon="), find = Arg("--mb-find=");
                if (moon != null)
                {
                    phase = "routing";
                    int id = Array.FindIndex(sor.levels, l => l != null && l.sceneName == moon);
                    // modded moons that share a scene (LethalExpansion's are all "InitSceneLaunchOptions"): match the planet name
                    if (id < 0) id = Array.FindIndex(sor.levels, l => l != null && l.PlanetName != null && l.PlanetName.IndexOf(moon, StringComparison.OrdinalIgnoreCase) >= 0);
                    Step(id >= 0, $"found moon scene {moon}");
                    if (id >= 0)
                    {
                        var term = FindObjectOfType<Terminal>();
                        sor.ChangeLevelServerRpc(id, term != null ? term.groupCredits : 0);
                        yield return new WaitForSecondsRealtime(2f);
                        for (float t = 0; t < 30 && sor.travellingToNewLevel; t += 0.5f) yield return new WaitForSecondsRealtime(0.5f);
                        yield return new WaitForSecondsRealtime(3f);
                    }
                }

                phase = "landing";
                bool company = sor.currentLevel != null && sor.currentLevel.sceneName == "CompanyBuilding";
                sor.StartGameServerRpc();
                for (float t = 0; t < 240 && !(sor.shipHasLanded && (company || RoundManager.Instance.dungeonCompletedGenerating)); t += 1f) yield return new WaitForSecondsRealtime(1f);
                bool landed = sor.shipHasLanded && (company || RoundManager.Instance.dungeonCompletedGenerating);
                Step(landed, $"landed on {sor.currentLevel?.PlanetName} (interior built: {RoundManager.Instance.dungeonCompletedGenerating})");
                if (!sor.shipHasLanded) { Finish("INCOMPLETE"); yield break; }

                phase = "on the moon";
                // --mb-stay=<seconds>: stay longer on the moon before dying (default 20), for test plugins that need the time
                yield return new WaitForSecondsRealtime(float.TryParse(Arg("--mb-stay="), System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out var stay) && stay > 0 ? stay : 20f);
                if (find != null)
                {
                    // Not for memory runs: this makes a managed object for every GameObject loaded, prefabs included (tens of MB
                    // of garbage in a full pack) between commit readings. Walking the loaded scenes' roots would be lighter, but
                    // isn't known to find the same objects (DontDestroyOnLoad, hidden ones), so the check is left as it is.
                    var hits = Resources.FindObjectsOfTypeAll<GameObject>().Where(g => g.scene.IsValid() && g.name.IndexOf(find, StringComparison.OrdinalIgnoreCase) >= 0).ToList();
                    Step(hits.Count > 0, $"objects named *{find}* in the world: {hits.Count} ({string.Join(", ", hits.Select(h => h.name).Distinct().Take(8))})");
                }
                if (KillTestsWanted) { phase = "kill tests"; yield return KillTests(sor); }
                phase = "dying";
                sor.allowLocalPlayerDeath = true;
                // (the kill tests may have ended the round already: an enemy killed the player; then there's nothing to kill)
                if (!sor.localPlayerController.isPlayerDead && !sor.inShipPhase) sor.localPlayerController.KillPlayer(Vector3.zero);
                yield return new WaitForSecondsRealtime(3f);
                Step(sor.localPlayerController.isPlayerDead || sor.inShipPhase, "died");

                phase = "ship leaving";
                for (float t = 0; t < 180 && !sor.inShipPhase; t += 1f) yield return new WaitForSecondsRealtime(1f);
                Step(sor.inShipPhase, "ship took off, back in orbit");
                phase = "in orbit";
                // --mb-orbit=<seconds>: stay longer in orbit before quitting (default 20), for test plugins that run after the return
                yield return new WaitForSecondsRealtime(float.TryParse(Arg("--mb-orbit="), System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out var orbitWait) && orbitWait > 0 ? orbitWait : 20f);
                Step(sor.localPlayerController != null && !sor.localPlayerController.isPlayerDead, "alive again in orbit");
                Finish(sor.inShipPhase ? "DONE" : "INCOMPLETE");
            }

            /// <summary>The game's commit (private bytes) this instant: no settling time and no collection first, so a figure
            /// read as the ship lands or reaches orbit includes loading peaks and garbage not yet collected, and differs from run
            /// to run. For a memory measurement, wait a fixed few seconds and read it twice.</summary>
            static string Commit() { try { return $"{System.Diagnostics.Process.GetCurrentProcess().PrivateMemorySize64 / 1048576:N0} MB"; } catch { return "?"; } }

            /// <summary>--mb-moons: for each moon, route there, land, check the interior was built, stay a few seconds
            /// (--mb-stay=, default 12), pull the lever (EndGameServerRpc as host) and wait until the ship is back in orbit.
            /// Nobody dies. The throwaway save's deadline is pushed back before each landing so the crew is never fired
            /// mid-tour. Each step line gives the game's commit (private bytes) at that moment.</summary>
            IEnumerator MoonTour(StartOfRound sor, string[] names)
            {
                int ok = 0;
                float stay = float.TryParse(Arg("--mb-stay="), System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out var s) && s > 0 ? s : 12f;
                foreach (var moon in names)
                {
                    phase = $"routing to {moon}";
                    if (TimeOfDay.Instance != null) TimeOfDay.Instance.timeUntilDeadline = TimeOfDay.Instance.totalTime * 3f;
                    int id = Array.FindIndex(sor.levels, l => l != null && l.sceneName == moon);
                    if (id < 0) id = Array.FindIndex(sor.levels, l => l != null && l.PlanetName != null && l.PlanetName.IndexOf(moon, StringComparison.OrdinalIgnoreCase) >= 0);
                    if (id < 0) { Step(false, $"{moon}: no moon by that name"); continue; }
                    var term = FindObjectOfType<Terminal>();
                    sor.ChangeLevelServerRpc(id, term != null ? term.groupCredits : 0);
                    yield return new WaitForSecondsRealtime(2f);
                    for (float t = 0; t < 30 && sor.travellingToNewLevel; t += 0.5f) yield return new WaitForSecondsRealtime(0.5f);
                    yield return new WaitForSecondsRealtime(3f);
                    string planet = sor.currentLevel?.PlanetName ?? moon;
                    if (sor.currentLevel == null || sor.currentLevel.levelID != sor.levels[id].levelID) { Step(false, $"{moon}: routing didn't reach it (now at {planet})"); continue; }

                    phase = $"landing on {planet}";
                    sor.StartGameServerRpc();
                    for (float t = 0; t < 240 && !(sor.shipHasLanded && RoundManager.Instance.dungeonCompletedGenerating); t += 1f) yield return new WaitForSecondsRealtime(1f);
                    bool built = RoundManager.Instance.dungeonCompletedGenerating;
                    string flow = "?";
                    try   // by reflection: DunGen isn't referenced
                    {
                        object g = typeof(RoundManager).GetField("dungeonGenerator")?.GetValue(RoundManager.Instance);
                        object gen = g?.GetType().GetProperty("Generator")?.GetValue(g);
                        object fl = gen?.GetType().GetProperty("DungeonFlow")?.GetValue(gen) ?? gen?.GetType().GetField("DungeonFlow")?.GetValue(gen);
                        flow = (fl as UnityEngine.Object)?.name ?? "?";
                    }
                    catch { }
                    Step(sor.shipHasLanded && built, $"landed on {planet} (interior built: {built}, {flow}); commit {Commit()}");
                    if (!sor.shipHasLanded) { Finish("INCOMPLETE"); yield break; }

                    phase = $"on {planet}";
                    yield return new WaitForSecondsRealtime(stay);
                    phase = $"taking off from {planet}";
                    sor.EndGameServerRpc(0);
                    for (float t = 0; t < 180 && !sor.inShipPhase; t += 1f) yield return new WaitForSecondsRealtime(1f);
                    yield return new WaitForSecondsRealtime(12f);
                    bool orbit = sor.inShipPhase && sor.localPlayerController != null && !sor.localPlayerController.isPlayerDead;
                    Step(orbit, $"took off from {planet}, back in orbit; commit {Commit()}");
                    if (!orbit) { Finish("INCOMPLETE"); yield break; }
                    if (built) ok++;
                }
                phase = "in orbit";
                Finish(ok == names.Length ? "DONE" : "INCOMPLETE");
            }

            void Finish(string how)
            {
                if (quitting) return;
                quitting = true;
                phase = "quitting";
                WriteOut(how);
                Application.quitting += DeleteSave;
                DeleteSave();
                Application.Quit();
            }

            /// <summary>Writes mb-smoke.txt (also before a planned crash, LanScenarios.cs, so the killed copy leaves its lines).</summary>
            void WriteOut(string how)
            {
                string body;
                lock (errors) body = $"{how}\n{exceptionCount} exceptions, {errorCount} errors\n{early}\n{steps}{(facts.Length > 0 ? "\n--- facts ---\n" + facts : "")}{(kills.Length > 0 ? "\n--- kill tests ---\n" + kills : "")}\n--- errors and exceptions ---\n{errors}";
                File.WriteAllText(Out, body);
            }
        }
    }
}
