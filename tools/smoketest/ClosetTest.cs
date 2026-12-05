using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using GameNetcodeStuff;
using Unity.Netcode;
using UnityEngine;

namespace ModpackBuilderSmokeTest
{
    public partial class SmokeTest
    {
        /// <summary>Storage closet step for the LAN run (added 2026-12-04, a client froze opening the ship's storage closet),
        /// only with --mb-closet. Instead of landing:
        ///   join: (with --mb-moon) route to that moon from the client, as the terminal does, then open the closet as the local
        ///         player (InteractTrigger.Interact, the call a player's interact key makes), wait 20 s, close it, watch the host open it, leave.
        ///   host: wait while the client does that, then open and close the closet itself, wait for the client to leave.
        /// Every side also writes BepInEx/mb-heartbeat.txt every 2 s from Update, so lan.py can tell a frozen game (no new heartbeat) from a slow one.</summary>
        internal partial class Driver
        {
            static bool ClosetWanted => Environment.GetCommandLineArgs().Contains("--mb-closet");
            float lastBeat = -10f;

            void Heartbeat()
            {
                if (Time.realtimeSinceStartup - lastBeat < 2f) return;
                lastBeat = Time.realtimeSinceStartup;
                try { File.WriteAllText(Path.Combine(BepInEx.Paths.BepInExRootPath, "mb-heartbeat.txt"), $"{Time.realtimeSinceStartup:0.0} {phase}\n"); } catch { }
            }

            static List<AnimatedObjectTrigger> ClosetTriggers()
            {
                var closet = GameObject.Find("Environment/HangarShip/StorageCloset");
                if (closet == null) return new List<AnimatedObjectTrigger>();
                return closet.GetComponentsInChildren<AnimatedObjectTrigger>(true).ToList();
            }

            /// <summary>Opens (or closes) the closet the way the local player's interact key does: each door still in the other
            /// state gets its InteractTrigger.Interact (what the interact key calls); a door that didn't move gets TriggerAnimation directly.</summary>
            void UseCloset(PlayerControllerB me, string who, bool open)
            {
                var aots = ClosetTriggers();
                Fact($"closet.{who}.triggers", string.Join(" | ", aots.Select(a => ObjPath(a.transform) + (a.GetComponent<InteractTrigger>() != null ? " (InteractTrigger)" : ""))));
                foreach (var a in aots)
                {
                    if (a.boolValue == open) { Log($"{who}: {ObjPath(a.transform)} already {(open ? "open" : "shut")}"); continue; }
                    var it = a.GetComponent<InteractTrigger>();
                    Log($"{who}: using {ObjPath(a.transform)} (bool now {a.boolValue})");
                    if (it != null) it.Interact(me.transform);
                    if (a.boolValue != open) { Log($"{who}: Interact didn't move it, calling TriggerAnimation"); a.TriggerAnimation(me); }
                    Log($"{who}: {ObjPath(a.transform)} bool now {a.boolValue}");
                }
            }

            static void Log(string s) => Debug.Log("[MB closet] " + s);

            static string ClosetState() => string.Join(",", ClosetTriggers().Select(a => a.boolValue ? "open" : "shut"));

            IEnumerator ClientCloset(StartOfRound sor)
            {
                var me = sor.localPlayerController;
                string moon = Arg("--mb-moon=");
                if (moon != null)
                {
                    phase = "client routing";
                    int id = Array.FindIndex(sor.levels, l => l != null && l.sceneName == moon);
                    if (id < 0) id = Array.FindIndex(sor.levels, l => l != null && l.PlanetName != null && l.PlanetName.IndexOf(moon, StringComparison.OrdinalIgnoreCase) >= 0);
                    Step(id >= 0, $"found moon {moon}");
                    if (id >= 0)
                    {
                        var term = FindObjectOfType<Terminal>();
                        sor.ChangeLevelServerRpc(id, term != null ? term.groupCredits : 0);
                        for (float t = 0; t < 30 && sor.currentLevelID != id; t += 0.5f) yield return new WaitForSecondsRealtime(0.5f);
                        Step(sor.currentLevelID == id, $"client routed the ship to {sor.currentLevel?.PlanetName}");
                        yield return new WaitForSecondsRealtime(2f);
                    }
                }

                phase = "client opens the closet";
                me.TeleportPlayer(GameObject.Find("Environment/HangarShip/StorageCloset").transform.position + Vector3.forward * 1.2f);
                yield return new WaitForSecondsRealtime(1f);
                UseCloset(me, "client", true);
                yield return new WaitForSecondsRealtime(20f);
                Step(true, $"client opened the closet and the game kept running for 20 s (closet: {ClosetState()})");

                phase = "client closes the closet";
                UseCloset(me, "client_close", false);
                yield return new WaitForSecondsRealtime(10f);
                Step(true, $"client closed the closet (closet: {ClosetState()})");

                phase = "client watches the host open the closet";
                bool sawOpen = false;
                for (float t = 0; t < 90 && !sawOpen; t += 1f) { sawOpen = ClosetTriggers().Any(a => a.boolValue); yield return new WaitForSecondsRealtime(1f); }
                Step(sawOpen, "client saw the host open the closet");
                yield return new WaitForSecondsRealtime(20f);
                Step(true, $"client still running 20 s after the host opened the closet (closet: {ClosetState()})");

                phase = "leaving the lobby";
                GameNetworkManager.Instance.Disconnect();
                yield return new WaitForSecondsRealtime(8f);
                Finish("DONE");
            }

            IEnumerator HostCloset(StartOfRound sor)
            {
                var me = sor.localPlayerController;
                phase = "host waits while the client uses the closet";
                bool clientOpened = false;
                for (float t = 0; t < 120; t += 1f)
                {
                    if (ClosetTriggers().Any(a => a.boolValue)) clientOpened = true;
                    if (clientOpened && !ClosetTriggers().Any(a => a.boolValue)) break;   // opened and closed again
                    if (sor.connectedPlayersAmount == 0) break;
                    yield return new WaitForSecondsRealtime(1f);
                }
                Step(clientOpened, $"host saw the client open the closet (moon now {sor.currentLevel?.PlanetName})");
                yield return new WaitForSecondsRealtime(5f);

                phase = "host opens the closet";
                UseCloset(me, "host", true);
                yield return new WaitForSecondsRealtime(20f);
                Step(ClosetTriggers().Any(a => a.boolValue), $"host opened the closet and kept running for 20 s (closet: {ClosetState()})");
                UseCloset(me, "host_close", false);
                yield return new WaitForSecondsRealtime(5f);

                phase = "waiting for the client to leave";
                bool left = false;
                for (float t = 0; t < 120 && !left; t += 1f) { left = sor.connectedPlayersAmount == 0; yield return new WaitForSecondsRealtime(1f); }
                Step(left, "the client left");
                yield return new WaitForSecondsRealtime(5f);
                Finish("DONE");
            }
        }
    }
}
