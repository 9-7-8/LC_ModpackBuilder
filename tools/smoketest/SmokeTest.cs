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
            static float GiveUpAfter => KillTestsWanted ? 2400f : 900f;
            readonly StringBuilder steps = new StringBuilder(), errors = new StringBuilder();
            string phase = "loading";
            int errorCount, exceptionCount;
            bool quitting;
            // --mb-stop-on-error: end the run at the first error or exception (2026-12-04, her ask: don't sit through a whole
            // run once a pack is known to be broken). Waits 3 s so Blame Finder can name the mod, then writes and quits.
            static readonly bool StopOnError = Environment.GetCommandLineArgs().Contains("--mb-stop-on-error");
            volatile string firstError; float firstErrorAt = -1f;

            void Awake() => Application.logMessageReceivedThreaded += OnLog;

            void OnLog(string msg, string stack, LogType type)
            {
                if (type != LogType.Error && type != LogType.Exception && type != LogType.Assert) return;
                lock (errors)
                {
                    if (type == LogType.Exception) exceptionCount++; else errorCount++;
                    if (firstError == null) firstError = $"[{phase}] {type}: {(msg ?? "").Split('\n')[0]}";
                    if (errors.Length < 400000)
                        errors.AppendLine($"[{phase}] {type}: {msg}\n    {string.Join("\n    ", (stack ?? "").Split('\n').Where(l => l.Trim().Length > 0).Take(6))}");
                }
            }

            static string Arg(string prefix) => Environment.GetCommandLineArgs().FirstOrDefault(a => a.StartsWith(prefix))?.Substring(prefix.Length);

            void Step(bool ok, string what) => steps.AppendLine($"{Time.realtimeSinceStartup,7:0.0} s  {(ok ? "OK  " : "FAIL")} {what}");

            void Start() => StartCoroutine(LanWanted ? LanRun() : Run());

            void Update()
            {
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
                yield return new WaitForSecondsRealtime(20f);
                if (find != null)
                {
                    var hits = Resources.FindObjectsOfTypeAll<GameObject>().Where(g => g.scene.IsValid() && g.name.IndexOf(find, StringComparison.OrdinalIgnoreCase) >= 0).ToList();
                    Step(hits.Count > 0, $"objects named *{find}* in the world: {hits.Count} ({string.Join(", ", hits.Select(h => h.name).Distinct().Take(8))})");
                }
                if (KillTestsWanted) { phase = "kill tests"; yield return KillTests(sor); }
                phase = "dying";
                sor.allowLocalPlayerDeath = true;
                sor.localPlayerController.KillPlayer(Vector3.zero);
                yield return new WaitForSecondsRealtime(3f);
                Step(sor.localPlayerController.isPlayerDead, "died");

                phase = "ship leaving";
                for (float t = 0; t < 180 && !sor.inShipPhase; t += 1f) yield return new WaitForSecondsRealtime(1f);
                Step(sor.inShipPhase, "ship took off, back in orbit");
                phase = "in orbit";
                yield return new WaitForSecondsRealtime(20f);
                Step(sor.localPlayerController != null && !sor.localPlayerController.isPlayerDead, "alive again in orbit");
                Finish(sor.inShipPhase ? "DONE" : "INCOMPLETE");
            }

            void Finish(string how)
            {
                if (quitting) return;
                quitting = true;
                phase = "quitting";
                string body;
                lock (errors) body = $"{how}\n{exceptionCount} exceptions, {errorCount} errors\n\n{steps}{(facts.Length > 0 ? "\n--- facts ---\n" + facts : "")}{(kills.Length > 0 ? "\n--- kill tests ---\n" + kills : "")}\n--- errors and exceptions ---\n{errors}";
                File.WriteAllText(Out, body);
                Application.quitting += DeleteSave;
                DeleteSave();
                Application.Quit();
            }
        }
    }
}
