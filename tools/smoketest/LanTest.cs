using System;
using System.Collections;
using System.Linq;
using System.Text;
using GameNetcodeStuff;
using Unity.Netcode;
using Unity.Netcode.Transports.UTP;
using UnityEngine;

namespace ModpackBuilderSmokeTest
{
    public partial class SmokeTest
    {
        /// <summary>Two-client LAN run on one PC (added 2026-12-02), only with --mb-smoke plus --mb-lan-host or --mb-lan-join:
        ///   host: LAN mode, host a lobby on 127.0.0.1:7777, wait for the client, land, (with --mb-kill: run BepInEx/mb-kill.txt), move to a scrap item, pick it up, carry it to the ship,
        ///         drop it, pull the lever, wait in orbit for the client to leave, quit.
        ///   join: LAN mode, join 127.0.0.1:7777 (retrying while the host loads), follow along, die on the moon (unless --mb-lan-nodie),
        ///         check it is alive again in orbit, leave, quit.
        /// Both sides write FACT lines (moon, map seed, scrap count and value, enemies, players, --mb-find objects, the collected item)
        /// at the same moments, so lan-compare.py can line up host and client. Nothing here runs without those arguments.</summary>
        internal partial class Driver
        {
            static bool LanHost => Environment.GetCommandLineArgs().Contains("--mb-lan-host");
            static bool LanJoin => Environment.GetCommandLineArgs().Contains("--mb-lan-join");
            static bool LanWanted => LanHost || LanJoin;
            const ushort LanPort = 7777;
            readonly StringBuilder facts = new StringBuilder();

            static string ObjPath(Transform t) { var s = t.name; for (var p = t.parent; p != null; p = p.parent) s = p.name + "/" + s; return s; }

            void Fact(string key, object value) => facts.AppendLine($"FACT {key} = {value}");

            static UnityTransport Transport => NetworkManager.Singleton?.NetworkConfig?.NetworkTransport as UnityTransport;

            IEnumerator ReachMenu()
            {
                phase = "main menu";
                Application.runInBackground = true;   // the window without focus must keep running
                PreInitSceneScript pre = null;
                for (float t = 0; t < 300 && pre == null; t += 0.5f) { pre = FindObjectOfType<PreInitSceneScript>(); yield return new WaitForSecondsRealtime(0.5f); }
                if (pre != null) pre.ChooseLaunchOption(false);   // LAN
                MenuManager menu = null;
                for (float t = 0; t < 180; t += 0.5f)
                {
                    menu = FindObjectOfType<MenuManager>();
                    if (menu != null && !menu.isInitScene) break;
                    menu = null;
                    yield return new WaitForSecondsRealtime(0.5f);
                }
                Step(menu != null, "reached the main menu (LAN mode)");
                Step(GameNetworkManager.Instance != null && GameNetworkManager.Instance.disableSteam, "Steam is off (LAN mode)");
                if (GameNetworkManager.Instance != null) Fact("game_version", GameNetworkManager.Instance.gameVersionNum);
            }

            /// <summary>What both sides record at the same moments.</summary>
            void RecordWorld(string when, StartOfRound sor)
            {
                var items = FindObjectsOfType<GrabbableObject>().Where(g => g.itemProperties != null).ToList();
                var scrap = items.Where(g => g.itemProperties.isScrap).ToList();
                var outside = scrap.Where(g => !g.isInShipRoom && !g.isInElevator).ToList();
                Fact($"{when}.moon", sor.currentLevel != null ? sor.currentLevel.PlanetName : "(none)");
                Fact($"{when}.seed", sor.randomMapSeed);
                Fact($"{when}.players", sor.allPlayerScripts.Count(p => p.isPlayerControlled || p.isPlayerDead));
                Fact($"{when}.scrap_on_moon", outside.Count);
                Fact($"{when}.scrap_on_moon_value", outside.Sum(g => g.scrapValue));
                Fact($"{when}.scrap_in_ship", scrap.Count(g => g.isInShipRoom));
                Fact($"{when}.items_total", items.Count);
                Fact($"{when}.item_names", string.Join(", ", items.GroupBy(g => g.itemProperties.itemName).OrderBy(x => x.Key).Select(x => $"{x.Key} x{x.Count()}")));
                Fact($"{when}.enemies", FindObjectsOfType<EnemyAI>().Count(e => !e.isEnemyDead));
                Fact($"{when}.credits", FindObjectOfType<Terminal>()?.groupCredits);
                string find = Arg("--mb-find=");
                if (find != null)
                    foreach (var word in find.Split(','))
                        Fact($"{when}.objects[{word}]", Resources.FindObjectsOfTypeAll<GameObject>().Count(g => g.scene.IsValid() && g.activeInHierarchy && g.name.IndexOf(word, StringComparison.OrdinalIgnoreCase) >= 0));
            }

            IEnumerator LanRun()
            {
                yield return ReachMenu();
                if (FindObjectOfType<MenuManager>() == null) { Finish("INCOMPLETE"); yield break; }
                yield return new WaitForSecondsRealtime(15f);
                if (LanHost) yield return HostRun(); else yield return JoinRun();
            }

            // ---------------- host ----------------

            IEnumerator HostRun()
            {
                phase = "hosting";
                DeleteSave();
                var gnm = GameNetworkManager.Instance;
                if (Transport != null) { Transport.SetConnectionData("127.0.0.1", LanPort); Transport.ConnectionData.ServerListenAddress = "127.0.0.1"; }
                gnm.currentSaveFileName = SaveName;
                gnm.lobbyHostSettings = new HostSettings("MB LAN test", false);
                gnm.StartHost();
                for (float t = 0; t < 180; t += 0.5f)
                {
                    var s0 = StartOfRound.Instance;
                    if (s0 != null && s0.localPlayerController != null && s0.inShipPhase && TimeOfDay.Instance != null) break;
                    yield return new WaitForSecondsRealtime(0.5f);
                }
                var sor = StartOfRound.Instance;
                Step(sor != null && sor.localPlayerController != null, "hosting a LAN lobby on 127.0.0.1, in the ship");
                if (sor == null || sor.localPlayerController == null) { Finish("INCOMPLETE"); yield break; }

                yield return new WaitForSecondsRealtime(10f);
                // When a client joins, Netcode sends every spawned object, and for each spawned root object with children it also sends
                // every NetworkObject below it (SceneEventData.SortParentedNetworkObjects), spawned or not. One that was never spawned has
                // IsSceneObject == null, and HostCheckForGlobalObjectIdHashOverride throws "Nullable object must have a value": nobody can join.
                var unflagged = NetworkManager.Singleton.SpawnManager.SpawnedObjectsList
                    .Where(o => o != null && o.transform.parent == null && o.transform.childCount > 0)
                    .SelectMany(o => o.GetComponentsInChildren<NetworkObject>())
                    .Where(o => o != null && !o.IsSceneObject.HasValue).Distinct()
                    .Select(o => ObjPath(o.transform)).ToList();
                if (unflagged.Count > 0) Step(true, $"note: {unflagged.Count} unspawned network objects under spawned ones; vanilla Netcode refuses joining players over these unless a mod skips them (see facts)");
                Fact("orbit.unspawned_nested_network_objects", string.Join(" | ", unflagged.Take(20)));
                if (unflagged.Count > 0) System.IO.File.WriteAllText(System.IO.Path.Combine(BepInEx.Paths.BepInExRootPath, "mb-probe.txt"), string.Join("\n", unflagged) + "\n");

                phase = "waiting for the client";
                bool joined = false;
                for (float t = 0; t < 420 && !joined; t += 1f)
                {
                    joined = sor.connectedPlayersAmount >= 1 && sor.allPlayerScripts.Count(p => p.isPlayerControlled) >= 2;
                    yield return new WaitForSecondsRealtime(1f);
                }
                Step(joined, $"the client joined (players connected: {sor.connectedPlayersAmount + 1})");
                if (!joined) { Finish("INCOMPLETE (no client)"); yield break; }
                yield return new WaitForSecondsRealtime(15f);
                RecordWorld("orbit_start", sor);
                if (ClosetWanted) { yield return HostCloset(sor); yield break; }

                string moon = Arg("--mb-moon=");
                if (moon != null)
                {
                    phase = "routing";
                    int id = Array.FindIndex(sor.levels, l => l != null && l.sceneName == moon);
                    if (id < 0) id = Array.FindIndex(sor.levels, l => l != null && l.PlanetName != null && l.PlanetName.IndexOf(moon, StringComparison.OrdinalIgnoreCase) >= 0);
                    Step(id >= 0, $"found moon {moon}");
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
                Step(sor.shipHasLanded, $"landed on {sor.currentLevel?.PlanetName} (interior built: {RoundManager.Instance.dungeonCompletedGenerating})");
                if (!sor.shipHasLanded) { Finish("INCOMPLETE"); yield break; }

                phase = "on the moon";
                yield return new WaitForSecondsRealtime(20f);
                RecordWorld("landed", sor);
                yield return new WaitForSecondsRealtime(20f);
                // --mb-kill also works on the LAN host (2026-12-04): its steps run here, while the client watches
                if (KillTestsWanted) { phase = "kill tests"; yield return KillTests(sor); }

                phase = "collecting";
                if (!company) yield return Collect(sor);
                yield return new WaitForSecondsRealtime(25f);   // the client dies in this window
                RecordWorld("before_leaving", sor);

                phase = "ship leaving";
                sor.EndGameServerRpc((int)sor.localPlayerController.playerClientId);
                for (float t = 0; t < 180 && !sor.inShipPhase; t += 1f) yield return new WaitForSecondsRealtime(1f);
                Step(sor.inShipPhase, "pulled the lever: ship took off, back in orbit");
                phase = "in orbit";
                yield return new WaitForSecondsRealtime(15f);
                RecordWorld("orbit_end", sor);
                Step(sor.allPlayerScripts.Count(p => p.isPlayerControlled && !p.isPlayerDead) >= 2, "both players alive in orbit (host's view)");

                phase = "waiting for the client to leave";
                bool left = false;
                for (float t = 0; t < 120 && !left; t += 1f) { left = sor.connectedPlayersAmount == 0; yield return new WaitForSecondsRealtime(1f); }
                Step(left, "the client left");
                yield return new WaitForSecondsRealtime(5f);
                Finish(sor.inShipPhase ? "DONE" : "INCOMPLETE");
            }

            /// <summary>Moves the host to the nearest scrap item, picks it up the way the game does (minus the aiming raycast),
            /// carries it back into the ship and drops it.</summary>
            IEnumerator Collect(StartOfRound sor)
            {
                var me = sor.localPlayerController;
                var target = FindObjectsOfType<GrabbableObject>()
                    .Where(g => g.itemProperties != null && g.itemProperties.isScrap && g.grabbable && !g.isHeld && !g.isInShipRoom && !g.itemProperties.twoHanded && g.NetworkObject != null && g.NetworkObject.IsSpawned)
                    .OrderBy(g => (g.transform.position - me.transform.position).sqrMagnitude).FirstOrDefault();
                Step(target != null, $"found a scrap item to collect: {target?.itemProperties.itemName}");
                if (target == null) yield break;
                Fact("collect.item", target.itemProperties.itemName);
                Fact("collect.value", target.scrapValue);

                bool inside = target.isInFactory;
                me.TeleportPlayer(target.transform.position + Vector3.up * 0.5f);
                me.isInsideFactory = inside;
                me.isInElevator = false; me.isInHangarShipRoom = false;
                yield return new WaitForSecondsRealtime(2f);

                me.currentlyGrabbingObject = target;
                me.grabInvalidated = false;
                target.InteractItem();
                if (me.FirstEmptyItemSlot(target) != -1)
                {
                    me.playerBodyAnimator.SetBool("GrabInvalidated", false);
                    me.playerBodyAnimator.SetBool("GrabValidated", false);
                    me.playerBodyAnimator.SetBool("cancelHolding", false);
                    me.playerBodyAnimator.ResetTrigger("Throw");
                    me.SetSpecialGrabAnimationBool(true);
                    me.isGrabbingObjectAnimation = true;
                    me.twoHanded = target.itemProperties.twoHanded;
                    me.carryWeight = Mathf.Clamp(me.carryWeight + (target.itemProperties.weight - 1f), 1f, 10f);
                    me.grabObjectAnimationTime = target.itemProperties.grabAnimationTime > 0f ? target.itemProperties.grabAnimationTime : 0.4f;
                    me.GrabObjectServerRpc(target.NetworkObject);
                    if (me.grabObjectCoroutine != null) me.StopCoroutine(me.grabObjectCoroutine);
                    me.grabObjectCoroutine = me.StartCoroutine(me.GrabObject());
                }
                yield return new WaitForSecondsRealtime(3f);
                bool held = me.currentlyHeldObjectServer == target && target.isHeld;
                Step(held, $"picked up {target.itemProperties.itemName}");
                Fact("collect.held_by_host", held);
                if (!held) yield break;

                var spawn = sor.playerSpawnPositions[(int)me.playerClientId].position;
                me.TeleportPlayer(spawn);
                me.isInsideFactory = false; me.isInElevator = true; me.isInHangarShipRoom = true;
                yield return new WaitForSecondsRealtime(3f);
                me.DiscardHeldObject();
                yield return new WaitForSecondsRealtime(4f);
                Step(!target.isHeld && target.isInShipRoom, $"dropped {target.itemProperties.itemName} in the ship (in ship: {target.isInShipRoom})");
                Fact("collect.in_ship", target.isInShipRoom);
            }

            // ---------------- client ----------------

            IEnumerator JoinRun()
            {
                phase = "joining";
                var menu = FindObjectOfType<MenuManager>();
                StartOfRound sor = null;
                int tries = 0;
                for (; tries < 20 && sor == null; tries++)
                {
                    menu = FindObjectOfType<MenuManager>();
                    if (menu == null) break;
                    if (Transport != null) Transport.SetConnectionData("127.0.0.1", LanPort);
                    menu.StartAClient();
                    for (float t = 0; t < 120; t += 0.5f)   // a big pack can take over 30 s to load the ship scene (2026-12-04)
                    {
                        var s0 = StartOfRound.Instance;
                        if (s0 != null && s0.localPlayerController != null) { sor = s0; break; }
                        if (!NetworkManager.Singleton.IsClient && !NetworkManager.Singleton.ShutdownInProgress && t > 3f) break;   // refused: try again
                        yield return new WaitForSecondsRealtime(0.5f);
                    }
                    if (sor == null)
                    {
                        if (NetworkManager.Singleton.IsClient) NetworkManager.Singleton.Shutdown();
                        yield return new WaitForSecondsRealtime(10f);
                    }
                }
                Step(sor != null, $"joined the host at 127.0.0.1:{LanPort} (attempts: {tries})");
                if (sor == null) { Finish("INCOMPLETE (could not join)"); yield break; }
                for (float t = 0; t < 60 && !(TimeOfDay.Instance != null && sor.localPlayerController.isPlayerControlled); t += 0.5f) yield return new WaitForSecondsRealtime(0.5f);
                Step(sor.localPlayerController.playerClientId != 0, $"in the ship as player #{sor.localPlayerController.playerClientId}");
                yield return new WaitForSecondsRealtime(15f);
                RecordWorld("orbit_start", sor);
                if (ClosetWanted) { yield return ClientCloset(sor); yield break; }

                phase = "waiting for landing";
                bool landed = false;
                for (float t = 0; t < 600 && !landed; t += 1f)
                {
                    bool company = sor.currentLevel != null && sor.currentLevel.sceneName == "CompanyBuilding";
                    landed = sor.shipHasLanded && (company || RoundManager.Instance.dungeonCompletedGenerating);
                    if (NetworkManager.Singleton == null || !NetworkManager.Singleton.IsConnectedClient) break;
                    yield return new WaitForSecondsRealtime(1f);
                }
                Step(landed, $"saw the ship land on {sor.currentLevel?.PlanetName}");
                if (!landed) { Finish("INCOMPLETE"); yield break; }

                phase = "on the moon";
                yield return new WaitForSecondsRealtime(20f);
                RecordWorld("landed", sor);
                yield return new WaitForSecondsRealtime(35f);
                // by now the host has carried an item back to the ship (or failed to)
                RecordHostItem(sor);

                if (!Environment.GetCommandLineArgs().Contains("--mb-lan-nodie"))
                {
                    phase = "dying";
                    sor.allowLocalPlayerDeath = true;
                    sor.localPlayerController.KillPlayer(Vector3.zero);
                    yield return new WaitForSecondsRealtime(3f);
                    Step(sor.localPlayerController.isPlayerDead, "client died on the moon");
                    yield return new WaitForSecondsRealtime(5f);
                    var hostDeadView = sor.allPlayerScripts.FirstOrDefault(p => p.playerClientId == 0);
                    Fact("client_dead.spectating", sor.localPlayerController.spectatedPlayerScript != null ? "host" : "nobody");
                    Step(hostDeadView != null && !hostDeadView.isPlayerDead, "host still alive while the client spectates");
                }
                yield return new WaitForSecondsRealtime(5f);
                RecordWorld("before_leaving", sor);

                phase = "ship leaving";
                for (float t = 0; t < 240 && !sor.inShipPhase; t += 1f) yield return new WaitForSecondsRealtime(1f);
                Step(sor.inShipPhase, "ship took off, back in orbit");
                phase = "in orbit";
                yield return new WaitForSecondsRealtime(15f);
                RecordWorld("orbit_end", sor);
                Step(!sor.localPlayerController.isPlayerDead, "client alive again in orbit");

                phase = "leaving the lobby";
                GameNetworkManager.Instance.Disconnect();
                yield return new WaitForSecondsRealtime(8f);
                Finish(sor.inShipPhase ? "DONE" : "INCOMPLETE");
            }

            void RecordHostItem(StartOfRound sor)
            {
                var inShip = FindObjectsOfType<GrabbableObject>().Where(g => g.itemProperties != null && g.itemProperties.isScrap && g.isInShipRoom && !g.isHeld).ToList();
                Fact("collect.scrap_in_ship_seen_by_client", string.Join(", ", inShip.Select(g => g.itemProperties.itemName)));
            }
        }
    }
}
