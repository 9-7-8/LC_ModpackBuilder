using System;
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using BepInEx.Bootstrap;
using GameNetcodeStuff;
using HarmonyLib;
using Unity.Netcode;
using UnityEngine;

namespace ModpackBuilderSmokeTest
{
    public partial class SmokeTest
    {
        /// <summary>Two-copy LAN scenarios (added 2026-12-13, queue item 33), each a flag next to lan.py's --mb-lan-host / --mb-lan-join.
        /// They replace the usual LAN run (LanTest.cs) and print "MBL FACT", "MBL PASS|FAIL check: detail", "MBL SKIP check: why" and one
        /// "MBL RESULT PASSED (...)" or "MBL RESULT FAILED: reason" on each side, in LogOutput.log and in mb-smoke.txt's steps.
        ///   --mb-lan-guest-crash: after landing, the guest says "ready to be killed" (heartbeat phase); lan.py kills its PID and writes the
        ///     time into the host's BepInEx/mb-guest-killed.txt (the guest kills itself with Environment.FailFast after 45 s if lan.py
        ///     didn't). The host times how long the guest stays in the lobby: about 10 s with Host Lifeline 0.2.2 (WaitForGuestSeconds).
        ///   --mb-lan-rejoin: the same crash, but in orbit before the first landing (2026-12-13: vanilla refuses joins once the
        ///     game has started, "Game has already started!"); then the host waits in orbit ("waiting for the rejoiner") and lan.py
        ///     starts a fresh copy of the guest's game (--mb-lan-second) that joins the same lobby. Passes if it gets in at the first try
        ///     and the host logged no "NetworkConfig mismatch" (the game's "error while joining"; Modpack Harmonizer 0.1.35's
        ///     LethalLevelLoader stand-ins). Run it with LethalLevelLoader and an interior that brings its own trap copies (Tomb).
        ///   --mb-lan-desk-leaver: at the Company (Gordion unless --mb-moon says otherwise). The host spawns a marked item; the guest
        ///     puts it on the sell desk, and when the sale comes it drops the sale message (as a crash would) and leaves, so its game
        ///     never answers. Passes if the host's desk still finishes the sale and the credits rose by the pay, once (Harmonizer 0.1.35).
        ///   --mb-lan-teamwipe: needs KeepScrap. The host puts a scrap item in the ship, Extermination Crew monster bodies (kills two
        ///     monsters and carries the bodies in), one item in SelfSortingStorage's Smart Cupboard and one in Ship Inventory, counts
        ///     them, dies; the guest dies when it sees the host dead; after the reset in orbit the host counts again. Each mod is
        ///     found by GUID or type name and skipped with a line when absent.</summary>
        internal partial class Driver
        {
            static bool HasArg(string a) => Environment.GetCommandLineArgs().Contains(a);
            static bool Rejoin => HasArg("--mb-lan-rejoin");
            static bool GuestCrash => HasArg("--mb-lan-guest-crash") || Rejoin;
            static bool SecondCopy => HasArg("--mb-lan-second");
            static bool DeskLeaver => HasArg("--mb-lan-desk-leaver");
            static bool TeamWipe => HasArg("--mb-lan-teamwipe");
            static bool LanScenario => LanWanted && (GuestCrash || DeskLeaver || TeamWipe);
            static string ScenarioName => Rejoin ? "rejoin" : GuestCrash ? "guest-crash" : DeskLeaver ? "desk-leaver" : TeamWipe ? "teamwipe" : "none";

            const string HostLifelineGuid = "nine78.hostlifeline", HarmonizerGuid = "nine78.modpackharmonizer", EcGuid = "nine78.exterminationcrew",
                KeepScrapGuid = "KeepScrap", LllGuid = "imabatby.lethallevelloader", SssGuid = "zigzag.SelfSortingStorage";
            const int DeskValue = 77;   // the desk item's scrap value: how the guest knows which item is its to sell

            // ---------------- lines ----------------

            int mblPass, mblFail; string mblFirstFail; bool mblDone;

            void Mbl(string line)
            {
                Debug.Log("MBL " + line);
                steps.AppendLine($"{Time.realtimeSinceStartup,7:0.0} s  MBL {line}");
            }
            void MFact(string key, object value) { Fact("mbl." + key, value); Mbl($"FACT {key} = {value}"); }
            void MCheck(bool ok, string name, string detail = "")
            {
                if (ok) mblPass++; else { mblFail++; mblFirstFail = mblFirstFail ?? name; }
                Mbl($"{(ok ? "PASS" : "FAIL")} {name}{(detail != "" ? ": " + detail : "")}");
            }
            void MSkip(string name, string why) => Mbl($"SKIP {name}: {why}");
            void MblResult(string abort = null)
            {
                if (mblDone) return;
                mblDone = true;
                if (abort != null) { mblFail++; mblFirstFail = mblFirstFail ?? abort; }
                Mbl(mblFail == 0 && mblPass > 0 ? $"RESULT PASSED ({mblPass} checks, {ScenarioName}, {(LanHost ? "host" : "client")})"
                    : $"RESULT FAILED: {abort ?? (mblFail == 0 ? "no checks ran" : $"{mblFail} of {mblPass + mblFail} failed, first: {mblFirstFail}")}");
            }

            static string ModVersion(string guid) => Chainloader.PluginInfos.TryGetValue(guid, out var p) ? p.Metadata.Version.ToString() : null;
            static bool AtLeast(string guid, string min) => Chainloader.PluginInfos.TryGetValue(guid, out var p) && p.Metadata.Version >= new Version(min);
            static double Epoch => DateTimeOffset.UtcNow.ToUnixTimeMilliseconds() / 1000.0;

            // ---------------- log lines other mods write (Host Lifeline, Harmonizer, Netcode) ----------------

            static readonly string[] Watched = { "Dropped silent guest", "disconnected (last heard", "NetworkConfig mismatch", "A sale at the Company desk was still waiting", "now has an empty stand-in" };
            static readonly System.Diagnostics.Stopwatch clock = System.Diagnostics.Stopwatch.StartNew();
            readonly List<KeyValuePair<double, string>> seen = new List<KeyValuePair<double, string>>();

            /// <summary>Called from Awake: only on scenario runs.</summary>
            void WatchScenarioLogs()
            {
                if (!LanScenario) return;
                Application.logMessageReceivedThreaded += (msg, stack, type) => Seen(msg);
                BepInEx.Logging.Logger.Listeners.Add(new SeenListener(this));
            }

            void Seen(string msg)
            {
                if (string.IsNullOrEmpty(msg)) return;
                foreach (var w in Watched)
                    if (msg.IndexOf(w, StringComparison.Ordinal) >= 0) { lock (seen) seen.Add(new KeyValuePair<double, string>(clock.Elapsed.TotalSeconds, msg.Split('\n')[0])); return; }
            }

            int SeenCount(string w) { lock (seen) return seen.Count(s => s.Value.Contains(w)); }
            string LastSeen(string w) { lock (seen) return seen.LastOrDefault(s => s.Value.Contains(w)).Value; }

            sealed class SeenListener : BepInEx.Logging.ILogListener
            {
                readonly Driver d;
                internal SeenListener(Driver d) { this.d = d; }
                public void LogEvent(object sender, BepInEx.Logging.LogEventArgs e)
                {
                    if (e.Source is BepInEx.Logging.UnityLogSource || e.Source?.SourceName == "Unity Log") return;   // Unity's come to Seen directly
                    try { d.Seen(e.Data?.ToString()); } catch { }
                }
                public void Dispose() { }
            }

            // ---------------- shared steps ----------------

            StartOfRound lobby;
            int joinTries;
            bool landedOk, grabOk;

            static int Others(StartOfRound sor) => sor.allPlayerScripts.Count(p => p != null && p.isPlayerControlled && p != sor.localPlayerController);

            IEnumerator OpenLobby()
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
                lobby = sor != null && sor.localPlayerController != null ? sor : null;
                Step(lobby != null, "hosting a LAN lobby on 127.0.0.1, in the ship");
            }

            IEnumerator JoinLobby()
            {
                phase = "joining";
                lobby = null;
                for (joinTries = 0; joinTries < 20 && lobby == null; joinTries++)
                {
                    var menu = FindObjectOfType<MenuManager>();
                    if (menu == null) break;
                    if (Transport != null) Transport.SetConnectionData("127.0.0.1", LanPort);
                    menu.StartAClient();
                    for (float t = 0; t < 120; t += 0.5f)
                    {
                        var s0 = StartOfRound.Instance;
                        if (s0 != null && s0.localPlayerController != null) { lobby = s0; break; }
                        if (!NetworkManager.Singleton.IsClient && !NetworkManager.Singleton.ShutdownInProgress && t > 3f) break;   // refused: try again
                        yield return new WaitForSecondsRealtime(0.5f);
                    }
                    if (lobby == null)
                    {
                        if (NetworkManager.Singleton.IsClient) NetworkManager.Singleton.Shutdown();
                        yield return new WaitForSecondsRealtime(10f);
                    }
                }
                Step(lobby != null, $"joined the host at 127.0.0.1:{LanPort} (attempts: {joinTries})");
                if (lobby == null) yield break;
                for (float t = 0; t < 60 && !(TimeOfDay.Instance != null && lobby.localPlayerController.isPlayerControlled); t += 0.5f) yield return new WaitForSecondsRealtime(0.5f);
            }

            IEnumerator Land(StartOfRound sor, string moon)
            {
                landedOk = false;
                if (moon != null)
                {
                    phase = "routing";
                    int id = Array.FindIndex(sor.levels, l => l != null && l.sceneName == moon);
                    if (id < 0) id = Array.FindIndex(sor.levels, l => l != null && l.PlanetName != null && l.PlanetName.IndexOf(moon, StringComparison.OrdinalIgnoreCase) >= 0);
                    Step(id >= 0, $"found moon {moon}");
                    if (id >= 0 && (sor.currentLevel == null || sor.currentLevel.levelID != sor.levels[id].levelID))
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
                landedOk = sor.shipHasLanded;
                Step(landedOk, $"landed on {sor.currentLevel?.PlanetName} (interior built: {RoundManager.Instance.dungeonCompletedGenerating})");
            }

            IEnumerator WaitForLanding(StartOfRound sor)
            {
                phase = "waiting for landing";
                landedOk = false;
                for (float t = 0; t < 600 && !landedOk; t += 1f)
                {
                    bool company = sor.currentLevel != null && sor.currentLevel.sceneName == "CompanyBuilding";
                    landedOk = sor.shipHasLanded && (company || RoundManager.Instance.dungeonCompletedGenerating);
                    if (NetworkManager.Singleton == null || !NetworkManager.Singleton.IsConnectedClient) break;
                    yield return new WaitForSecondsRealtime(1f);
                }
                Step(landedOk, $"saw the ship land on {sor.currentLevel?.PlanetName}");
            }

            IEnumerator TakeOff(StartOfRound sor)
            {
                if (sor.inShipPhase) yield break;
                phase = "ship leaving";
                if (!sor.shipIsLeaving && !sor.localPlayerController.isPlayerDead) sor.EndGameServerRpc((int)sor.localPlayerController.playerClientId);
                for (float t = 0; t < 180 && !sor.inShipPhase; t += 1f) yield return new WaitForSecondsRealtime(1f);
                Step(sor.inShipPhase, "ship took off, back in orbit");
            }

            /// <summary>Host: a one-handed scrap item spawned as the game spawns scrap, with its value synced to every game.</summary>
            static GrabbableObject SpawnScrap(StartOfRound sor, Vector3 at, int value)
            {
                string[] liked = { "Golden cup", "Magnifying glass", "Toy cube", "Hair brush", "Tea kettle", "Pill bottle", "Perfume bottle" };
                var items = sor.allItemsList.itemsList.Where(i => i != null && i.isScrap && !i.twoHanded && i.spawnPrefab != null && i.spawnPrefab.GetComponent<GrabbableObject>() != null).ToList();
                var item = liked.Select(n => items.FirstOrDefault(i => i.itemName == n)).FirstOrDefault(i => i != null) ?? items.FirstOrDefault();
                if (item == null) return null;
                var parent = RoundManager.Instance.spawnedScrapContainer != null ? RoundManager.Instance.spawnedScrapContainer : sor.propsContainer;
                var go = Instantiate(item.spawnPrefab, at, Quaternion.identity, parent);
                var g = go.GetComponent<GrabbableObject>();
                g.fallTime = 0f;
                g.isInFactory = false;   // every item here is spawned outside or in the ship (a guest still sees the default, true)
                var no = go.GetComponent<NetworkObject>();
                no.Spawn();
                g.SetScrapValue(value);
                RoundManager.Instance.SyncScrapValuesClientRpc(new NetworkObjectReference[] { no }, new[] { value });
                return g;
            }

            /// <summary>The local player goes to the item and picks it up as Collect does (the game's grab, minus the aiming raycast).</summary>
            IEnumerator GrabItem(PlayerControllerB me, GrabbableObject target, bool? insideFactory = null)
            {
                grabOk = false;
                bool inside = insideFactory ?? target.isInFactory;
                me.TeleportPlayer(target.transform.position + Vector3.up * 0.5f);
                me.isInsideFactory = inside;
                me.isInElevator = false; me.isInHangarShipRoom = false;
                yield return new WaitForSecondsRealtime(1.5f);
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
                for (float t = 0; t < 4f && !(me.currentlyHeldObjectServer == target && target.isHeld && !me.isGrabbingObjectAnimation); t += 0.25f) yield return new WaitForSecondsRealtime(0.25f);
                grabOk = me.currentlyHeldObjectServer == target && target.isHeld;
            }

            /// <summary>The local player carries what it holds to its spawn spot in the ship and drops it there.</summary>
            IEnumerator CarryToShip(StartOfRound sor, PlayerControllerB me)
            {
                var held = me.currentlyHeldObjectServer;
                me.TeleportPlayer(sor.playerSpawnPositions[(int)me.playerClientId].position);
                me.isInsideFactory = false; me.isInElevator = true; me.isInHangarShipRoom = true;
                yield return new WaitForSecondsRealtime(2f);
                me.DiscardHeldObject();
                yield return new WaitForSecondsRealtime(2.5f);
                grabOk = held != null && !held.isHeld && held.isInShipRoom;
            }

            // ---------------- entry points (from LanRun) ----------------

            void ModFacts()
            {
                foreach (var (guid, name) in new[] { (HostLifelineGuid, "host_lifeline"), (HarmonizerGuid, "harmonizer"), (LllGuid, "lethallevelloader"), (EcGuid, "extermination_crew"), (KeepScrapGuid, "keepscrap"), (SssGuid, "selfsortingstorage") })
                    MFact($"mod.{name}", ModVersion(guid) ?? "not loaded");
                MFact("mod.shipinventory", ModType("ShipInventoryUpdated.Scripts.Inventory") != null ? "loaded" : "not loaded");
            }

            IEnumerator ScenarioHost()
            {
                MFact("scenario", ScenarioName + " (host)");
                ModFacts();
                yield return OpenLobby();
                var sor = lobby;
                if (sor == null) { MblResult("couldn't host"); Finish("INCOMPLETE"); yield break; }
                if (TeamWipe && ModVersion(KeepScrapGuid) == null)
                {
                    MCheck(false, "KeepScrap is loaded", "the team wipe check needs Dammsugare-KeepScrap (no settings; installed = on)");
                    MblResult(); Finish("INCOMPLETE (no KeepScrap)"); yield break;
                }
                yield return new WaitForSecondsRealtime(10f);
                phase = "waiting for the client";
                for (float t = 0; t < 420 && !(Others(sor) >= 1 && sor.connectedPlayersAmount >= 1); t += 1f) yield return new WaitForSecondsRealtime(1f);
                bool joined = Others(sor) >= 1;
                Step(joined, $"the client joined (players connected: {sor.connectedPlayersAmount + 1})");
                if (!joined) { MblResult("no client joined"); Finish("INCOMPLETE (no client)"); yield break; }
                yield return new WaitForSecondsRealtime(15f);
                RecordWorld("orbit_start", sor);

                if (!Rejoin)   // the rejoin stays in orbit: the game refuses joins once it has started
                {
                    yield return Land(sor, Arg("--mb-moon=") ?? (DeskLeaver ? "CompanyBuilding" : null));
                    if (!landedOk) { MblResult("didn't land"); Finish("INCOMPLETE"); yield break; }
                    phase = "on the moon";
                    yield return new WaitForSecondsRealtime(15f);
                    RecordWorld("landed", sor);
                }

                if (GuestCrash) yield return HostGuestCrash(sor);
                else if (DeskLeaver) yield return HostDeskLeaver(sor);
                else if (TeamWipe) yield return HostTeamWipe(sor);
                MblResult();

                yield return TakeOff(sor);
                phase = "waiting for the client to leave";
                for (float t = 0; t < 90 && Others(sor) > 0; t += 1f) yield return new WaitForSecondsRealtime(1f);
                yield return new WaitForSecondsRealtime(5f);
                Finish(sor.inShipPhase ? "DONE" : "INCOMPLETE");
            }

            IEnumerator ScenarioJoin()
            {
                MFact("scenario", ScenarioName + (SecondCopy ? " (client, restarted copy)" : " (client)"));
                yield return JoinLobby();
                var sor = lobby;
                if (SecondCopy) { yield return SecondJoin(sor); yield break; }
                if (sor == null) { MblResult("couldn't join"); Finish("INCOMPLETE (could not join)"); yield break; }
                yield return new WaitForSecondsRealtime(15f);
                RecordWorld("orbit_start", sor);
                if (!Rejoin)
                {
                    yield return WaitForLanding(sor);
                    if (!landedOk) { MblResult("didn't see the landing"); Finish("INCOMPLETE"); yield break; }
                    phase = "on the moon";
                    yield return new WaitForSecondsRealtime(15f);
                    RecordWorld("landed", sor);
                }

                if (GuestCrash) { yield return ClientCrash(sor); yield break; }
                if (DeskLeaver) yield return ClientDeskLeaver(sor);
                else if (TeamWipe) yield return ClientTeamWipe(sor);
                MblResult();
                phase = "leaving the lobby";
                if (NetworkManager.Singleton != null && NetworkManager.Singleton.IsConnectedClient) GameNetworkManager.Instance.Disconnect();
                yield return new WaitForSecondsRealtime(8f);
                Finish("DONE");
            }

            // ---------------- 1 + 2: guest crash, rejoin ----------------

            IEnumerator ClientCrash(StartOfRound sor)
            {
                if (Rejoin) MCheck(sor.inShipPhase && !sor.shipHasLanded && Others(sor) >= 1, "in the host's lobby in orbit, before the first landing", $"in orbit {sor.inShipPhase}");
                else MCheck(sor.shipHasLanded && Others(sor) >= 1, "landed with the host before the crash", $"on {sor.currentLevel?.PlanetName}");
                MblResult();
                WriteOut("KILLED (planned guest crash: lan.py kills this copy; its partial result is above)");
                phase = "ready to be killed";   // lan.py watches the heartbeat for this
                yield return new WaitForSecondsRealtime(45f);
                // lan.py didn't: crash this copy by itself, and leave the time for lan.py to pass to the host
                try { File.WriteAllText(Path.Combine(BepInEx.Paths.BepInExRootPath, "mb-killed-at.txt"), Epoch.ToString("0.000", CultureInfo.InvariantCulture)); } catch { }
                Debug.Log("MBL FACT lan.py didn't kill this copy in 45 s: Environment.FailFast");
                Environment.FailFast("Modpack Builder LAN test: planned guest crash");
            }

            IEnumerator HostGuestCrash(StartOfRound sor)
            {
                string hl = ModVersion(HostLifelineGuid);
                var guest = sor.allPlayerScripts.FirstOrDefault(p => p != null && p.isPlayerControlled && p != sor.localPlayerController);
                MFact("guest", guest != null ? $"#{guest.playerClientId} {guest.playerUsername}" : "none");
                string killedFile = Path.Combine(BepInEx.Paths.BepInExRootPath, "mb-guest-killed.txt");
                phase = "waiting for the guest crash";
                double killedAt = -1, goneAt = -1;
                for (float t = 0; t < 150 && killedAt < 0; t += 0.25f)
                {
                    if (goneAt < 0 && Others(sor) == 0) goneAt = Epoch;
                    try { if (File.Exists(killedFile) && double.TryParse(File.ReadAllText(killedFile).Trim(), NumberStyles.Float, CultureInfo.InvariantCulture, out double k)) killedAt = k; } catch { }
                    yield return new WaitForSecondsRealtime(0.25f);
                }
                MCheck(killedAt > 0, "lan.py killed the guest's game", killedAt > 0 ? $"at {killedAt:0.000}" : "no mb-guest-killed.txt in 150 s (run it with lan.py run ... --mb-lan-guest-crash)");
                if (killedAt < 0) yield break;
                phase = "waiting for the crashed guest to leave";
                for (float t = 0; t < 60 && goneAt < 0; t += 0.25f)
                {
                    if (Others(sor) == 0) goneAt = Epoch;
                    yield return new WaitForSecondsRealtime(0.25f);
                }
                double secs = goneAt - killedAt;
                MFact("guest_gone_after_seconds", goneAt > 0 ? secs.ToString("0.0", CultureInfo.InvariantCulture) : "still in the lobby 60 s after the kill");
                string drop = LastSeen("Dropped silent guest") ?? LastSeen("disconnected (last heard");
                MFact("host_lifeline_line", drop ?? "none");
                MCheck(goneAt > 0, "the crashed guest left the lobby", goneAt > 0 ? $"{secs:0.0} s after the kill" : "not within 60 s");
                if (hl == null) MSkip("gone within about 10 s", "Host Lifeline isn't loaded (the game's own wait is about 30 s)");
                else
                {
                    if (!AtLeast(HostLifelineGuid, "0.2.2")) MFact("note", $"Host Lifeline {hl} is older than 0.2.2 (WaitForGuestSeconds came in 0.2.2)");
                    MCheck(goneAt > 0 && secs <= 14.0, "gone within about 10 s (Host Lifeline WaitForGuestSeconds)", goneAt > 0 ? $"{secs:0.0} s" : "not gone");
                    MCheck(drop != null && drop.Contains("Dropped silent guest"), "Host Lifeline logged it as a dropped silent guest", drop ?? "no line");
                }
                if (Rejoin) MCheck(!sor.localPlayerController.isPlayerDead && sor.inShipPhase && !sor.shipHasLanded, "the host carries on in orbit, game not started", $"in orbit {sor.inShipPhase}, landed {sor.shipHasLanded}");
                else MCheck(!sor.localPlayerController.isPlayerDead && sor.shipHasLanded, "the host carries on in the round", $"host alive {!sor.localPlayerController.isPlayerDead}, landed {sor.shipHasLanded}");

                if (!Rejoin) yield break;
                MFact("rejoin.note", ModVersion(LllGuid) == null ? "LethalLevelLoader isn't loaded: the 'error while joining' it causes can't happen here; the rejoin is checked anyway"
                    : "LethalLevelLoader is loaded; the mismatch shows only with an interior that brings its own trap copies (Tomb, LiminalPools, Liminal House, the FNAF moon)");
                MFact("rejoin.harmonizer_stand_ins", SeenCount("now has an empty stand-in") > 0 ? $"{SeenCount("now has an empty stand-in")} lines, last: {LastSeen("now has an empty stand-in")}" : "no stand-in line seen (Harmonizer logs one per deleted trap copy)");
                if (!AtLeast(HarmonizerGuid, "0.1.35")) MFact("rejoin.harmonizer", "0.1.35 or newer isn't loaded: a mismatch here is the known bug");
                yield return TakeOff(sor);
                yield return new WaitForSecondsRealtime(10f);
                int before = SeenCount("NetworkConfig mismatch");
                phase = "waiting for the rejoiner";   // lan.py starts the fresh copy when it sees this
                bool back = false;
                for (float t = 0; t < 420 && !back; t += 1f) { back = Others(sor) >= 1; yield return new WaitForSecondsRealtime(1f); }
                int mismatches = SeenCount("NetworkConfig mismatch") - before;
                MFact("rejoin.mismatch_lines", mismatches);
                MCheck(back, "a fresh copy of the guest's game joined the same lobby", $"players connected: {sor.connectedPlayersAmount + 1}");
                MCheck(mismatches == 0, "no 'error while joining' (no NetworkConfig mismatch in the host log)", mismatches == 0 ? "none" : LastSeen("NetworkConfig mismatch"));
                if (!back) yield break;
                phase = "rejoined";
                yield return new WaitForSecondsRealtime(15f);
                RecordWorld("rejoined", sor);
            }

            IEnumerator SecondJoin(StartOfRound sor)
            {
                MCheck(sor != null, "the restarted guest joined the lobby", $"attempts: {joinTries}");
                if (sor == null) { MblResult(); Finish("INCOMPLETE (could not join)"); yield break; }
                MCheck(joinTries == 1, "it got in at the first try (no 'error while joining')", $"attempts: {joinTries}");
                MCheck(sor.localPlayerController.isPlayerControlled && sor.localPlayerController.playerClientId != 0, "in the ship as a player", $"#{sor.localPlayerController.playerClientId}");
                yield return new WaitForSecondsRealtime(15f);
                RecordWorld("rejoined", sor);
                MCheck(sor.allPlayerScripts.Any(p => p != null && p.playerClientId == 0 && p.isPlayerControlled), "sees the host");
                MblResult();
                phase = "leaving the lobby";
                GameNetworkManager.Instance.Disconnect();
                yield return new WaitForSecondsRealtime(8f);
                Finish("DONE");
            }

            // ---------------- 3: desk leaver ----------------

            static bool saleDropped;

            /// <summary>Guest: the host's "sold" message (SellItemsClientRpc) is dropped, so this game never answers it, as when a
            /// game crashes between the pay and its answer. Patched only on the desk-leaver guest.</summary>
            static bool DropSale(DepositItemsDesk __instance)
            {
                if (__instance == null || __instance.IsServer) return true;
                saleDropped = true;
                Debug.Log("MBL FACT the sale message came; dropped (this game won't answer) and leaving");
                return false;
            }

            IEnumerator ClientDeskLeaver(StartOfRound sor)
            {
                var me = sor.localPlayerController;
                var desk = FindObjectOfType<DepositItemsDesk>();
                MCheck(desk != null, "a sell desk on this moon", sor.currentLevel?.PlanetName);
                if (desk == null) yield break;
                phase = "waiting for the item to sell";
                GrabbableObject item = null;
                for (float t = 0; t < 60 && item == null; t += 0.5f)
                {
                    item = FindObjectsOfType<GrabbableObject>().FirstOrDefault(g => g != null && g.itemProperties != null && g.itemProperties.isScrap && g.scrapValue == DeskValue && !g.isHeld && g.NetworkObject != null && g.NetworkObject.IsSpawned);
                    yield return new WaitForSecondsRealtime(0.5f);
                }
                MCheck(item != null, "the host's item to sell is here", item != null ? $"{item.itemProperties.itemName} ${item.scrapValue}" : "none in 60 s");
                if (item == null) yield break;
                try
                {
                    new Harmony("modpackbuilder.smoketest.deskleaver").Patch(AccessTools.Method(typeof(DepositItemsDesk), nameof(DepositItemsDesk.SellItemsClientRpc)),
                        prefix: new HarmonyMethod(typeof(Driver), nameof(DropSale)));
                }
                catch (Exception e) { MCheck(false, "patched the sale message", e.Message); yield break; }
                phase = "taking the item to the desk";
                yield return GrabItem(me, item, false);
                MCheck(grabOk, "picked it up", item.itemProperties.itemName);
                if (!grabOk) yield break;
                me.TeleportPlayer(desk.triggerCollider.transform.position + desk.triggerCollider.transform.forward * -1.5f);
                for (float t = 0; t < 30 && desk.inGrabbingObjectsAnimation; t += 0.5f) yield return new WaitForSecondsRealtime(0.5f);
                yield return new WaitForSecondsRealtime(1f);
                desk.PlaceItemOnCounter(me);   // what the desk's interact trigger calls
                yield return new WaitForSecondsRealtime(2f);
                MCheck(!item.isHeld && item.transform.IsChildOf(desk.deskObjectsContainer.transform), "put it on the sell desk", $"held {item.isHeld}, on the desk {item.transform.IsChildOf(desk.deskObjectsContainer.transform)}");
                phase = "waiting for the sale";
                for (float t = 0; t < 90 && !saleDropped; t += 0.1f) yield return new WaitForSecondsRealtime(0.1f);
                MCheck(saleDropped, "the sale came and this game left without answering", saleDropped ? "sale message dropped" : "no sale message in 90 s");
                if (saleDropped) { phase = "leaving before answering"; GameNetworkManager.Instance.Disconnect(); }
            }

            IEnumerator HostDeskLeaver(StartOfRound sor)
            {
                string mh = ModVersion(HarmonizerGuid);
                if (!AtLeast(HarmonizerGuid, "0.1.35")) MFact("desk.harmonizer", $"{mh ?? "not loaded"}: 0.1.35's desk fix isn't here, so a stuck sale is the game's own bug");
                var desk = FindObjectOfType<DepositItemsDesk>();
                MCheck(desk != null, "a sell desk on this moon", $"{sor.currentLevel?.PlanetName} (use --mb-moon=Gordion or leave --mb-moon out)");
                if (desk == null) yield break;
                for (float t = 0; t < 30 && desk.inGrabbingObjectsAnimation; t += 0.5f) yield return new WaitForSecondsRealtime(0.5f);
                var term = FindObjectOfType<Terminal>();
                var guest = sor.allPlayerScripts.FirstOrDefault(p => p != null && p.isPlayerControlled && p != sor.localPlayerController);
                if (guest == null) { MCheck(false, "the guest is here"); yield break; }
                var item = SpawnScrap(sor, guest.transform.position + Vector3.up, DeskValue);
                MCheck(item != null, "spawned an item for the guest to sell", item != null ? $"{item.itemProperties.itemName} ${DeskValue}" : "no one-handed scrap item in this game");
                if (item == null) yield break;
                int before = term.groupCredits;
                float rate = sor.companyBuyingRate;
                int expected = (int)(DeskValue * rate);
                MFact("desk.credits_before", before);
                MFact("desk.expected_pay", $"{expected} ({DeskValue} x {rate.ToString("0.00", CultureInfo.InvariantCulture)})");

                phase = "waiting for the guest to use the desk";
                for (float t = 0; t < 90 && desk.itemsOnCounter.Count == 0; t += 0.5f) yield return new WaitForSecondsRealtime(0.5f);
                MCheck(desk.itemsOnCounter.Count > 0, "the guest put the item on the desk", $"{desk.itemsOnCounter.Count} on the counter");
                if (desk.itemsOnCounter.Count == 0) yield break;
                if (!desk.doorOpen) { desk.OpenShutDoorClientRpc(true); MFact("desk.door", "the Company wasn't awake: the test opened the door"); }

                phase = "waiting for the pay";
                float paid = -1f;
                for (float t = 0; t < 60 && paid < 0; t += 0.1f)
                {
                    if (term.groupCredits != before) paid = Time.realtimeSinceStartup;
                    yield return new WaitForSecondsRealtime(0.1f);
                }
                MCheck(paid >= 0, "the Company paid", $"credits {before} -> {term.groupCredits}");
                if (paid < 0) yield break;

                phase = "waiting for the sale to finish";
                float done = -1f;
                for (float t = 0; t < 40 && done < 0; t += 0.25f)
                {
                    if (desk.itemsOnCounter.Count == 0 && !desk.inGrabbingObjectsAnimation) done = Time.realtimeSinceStartup;
                    yield return new WaitForSecondsRealtime(0.25f);
                }
                yield return new WaitForSecondsRealtime(4f);
                int after = term.groupCredits;
                string line = LastSeen("A sale at the Company desk was still waiting");
                MFact("desk.harmonizer_line", line ?? "none");
                MFact("desk.answers_counted", desk.clientsRecievedSellItemsRPC);
                MCheck(Others(sor) == 0, "the guest left during the sale", $"other players {Others(sor)}");
                MCheck(done >= 0, "the desk finished the sale (counter cleared, hand back)",
                    done >= 0 ? $"{done - paid:0.0} s after the pay{(line != null ? ", by Harmonizer" : ", by the game itself")}" : $"still waiting 40 s after the pay: {desk.itemsOnCounter.Count} on the counter, grabbing {desk.inGrabbingObjectsAnimation}");
                MCheck(after - before == expected, "credits rose by the pay, once", $"{before} -> {after} (+{after - before}, expected +{expected})");
            }

            // ---------------- 4: team wipe ----------------

            class Tally { internal int ShipScrap, Bodies = -1, Cupboard = -1, Inventory = -1; internal string BodyNames = ""; public override string ToString() => $"ship scrap {ShipScrap}, bodies {Bodies} ({BodyNames}), Smart Cupboard {Cupboard}, Ship Inventory {Inventory}"; }

            static Type BodyType => ModType("ExterminationCrew.MonsterBody");
            static Type CupboardType => ModType("SelfSortingStorage.Cupboard.SmartCupboard");
            static Type InventoryType => ModType("ShipInventoryUpdated.Scripts.Inventory");

            static readonly Dictionary<string, Type> modTypes = new Dictionary<string, Type>();

            /// <summary>Another mod's type by full name, or null. Each loaded assembly is asked for that one name, and a type
            /// found is kept; one not found is looked for again. (This was AccessTools.TypeByName on every read: it lists every
            /// type of every loaded mod each time, about 0.4 s in a full pack without the fast-lookup patcher.)</summary>
            static Type ModType(string fullName)
            {
                if (modTypes.TryGetValue(fullName, out var t)) return t;
                foreach (var assembly in AppDomain.CurrentDomain.GetAssemblies())
                {
                    try { t = assembly.GetType(fullName, false); }
                    catch (Exception) { /* this assembly can't load it (a missing dependency): the same as not having it */ }
                    if (t != null) return modTypes[fullName] = t;
                }
                return null;
            }

            static bool InShip(GrabbableObject g) => g != null && !g.isHeld && !g.isPocketed && (g.isInShipRoom || g.isInElevator) && g.NetworkObject != null && g.NetworkObject.IsSpawned;

            Tally Count()
            {
                var tally = new Tally();
                var bodyT = BodyType;
                var all = FindObjectsOfType<GrabbableObject>();
                tally.ShipScrap = all.Count(g => InShip(g) && g.itemProperties != null && g.itemProperties.isScrap && (bodyT == null || !bodyT.IsInstanceOfType(g)));
                if (bodyT != null)
                {
                    var bodies = all.Where(g => bodyT.IsInstanceOfType(g) && InShip(g)).ToList();
                    tally.Bodies = bodies.Count;
                    tally.BodyNames = string.Join(", ", bodies.Select(b => $"{b.itemProperties?.itemName} ${b.scrapValue}"));
                }
                tally.Cupboard = CupboardCount();
                tally.Inventory = InventoryCount();
                return tally;
            }

            static int CupboardCount()
            {
                try
                {
                    var memT = ModType("SelfSortingStorage.Cupboard.SmartMemory");
                    var mem = memT != null ? AccessTools.Field(memT, "Instance")?.GetValue(null) : null;
                    if (mem == null) return -1;
                    var rows = AccessTools.Field(memT, "ItemList").GetValue(mem) as IEnumerable;
                    int n = 0;
                    foreach (var row in rows)
                        foreach (var d in (IEnumerable)row)
                            if (d != null && (bool)AccessTools.Method(d.GetType(), "IsValid").Invoke(d, null)) n += (int)AccessTools.Field(d.GetType(), "Quantity").GetValue(d);
                    return n;
                }
                catch { return -1; }
            }

            static int InventoryCount()
            {
                try
                {
                    var invT = InventoryType;
                    if (invT == null || FindObjectOfType(invT) == null) return -1;
                    return ((Array)AccessTools.Property(invT, "Items").GetValue(null)).Length;
                }
                catch { return -1; }
            }

            BepInEx.Configuration.ConfigEntry<bool> siuClear;
            bool siuOld;

            /// <summary>ShipInventoryUpdated's [Inventory] ClearOnWipe, from its plugin's config.</summary>
            static BepInEx.Configuration.ConfigEntry<bool> SiuClearOnWipe()
            {
                var info = Chainloader.PluginInfos.Values.FirstOrDefault(p => p.Metadata.GUID.IndexOf("shipinventoryupdated", StringComparison.OrdinalIgnoreCase) >= 0);
                if (info?.Instance == null) return null;
                return info.Instance.Config.TryGetEntry(new BepInEx.Configuration.ConfigDefinition("Inventory", "ClearOnWipe"), out BepInEx.Configuration.ConfigEntry<bool> e) ? e : null;
            }

            IEnumerator HostTeamWipe(StartOfRound sor)
            {
                var me = sor.localPlayerController;
                bool bodiesOn = false, cupboardOn = false, inventoryOn = false;

                // a plain scrap item in the ship (what KeepScrap keeps)
                phase = "team wipe: scrap to the ship";
                var plain = SpawnScrap(sor, me.transform.position + Vector3.up, 41);
                yield return new WaitForSecondsRealtime(1.5f);
                if (plain != null) { yield return GrabItem(me, plain); if (grabOk) yield return CarryToShip(sor, me); }
                MCheck(plain != null && grabOk, "a scrap item lies in the ship", plain != null ? plain.itemProperties.itemName : "couldn't spawn one");

                // Extermination Crew: two monsters killed outside, their bodies carried in
                var bodyT = BodyType;
                if (ModVersion(EcGuid) == null || bodyT == null) MSkip("monster bodies", "Extermination Crew isn't loaded");
                else
                {
                    phase = "team wipe: monster bodies";
                    var rm = RoundManager.Instance;
                    string[] want = { "Hoarding bug", "Centipede", "Puffer", "Bunker Spider", "Crawler", "Flowerman" };
                    var types = Resources.FindObjectsOfTypeAll<EnemyType>().Where(t => t != null && t.enemyPrefab != null && t.canDie).ToList();
                    var picks = want.Select(n => types.FirstOrDefault(t => t.enemyName == n)).Where(t => t != null).Take(2).ToList();
                    var old = new HashSet<UnityEngine.Object>(FindObjectsOfType(bodyT));
                    var node = rm.outsideAINodes?.Where(n => n != null).OrderBy(n => (n.transform.position - sor.elevatorTransform.position).sqrMagnitude).Skip(2).FirstOrDefault();
                    var spot = node != null ? node.transform.position : sor.shipDoorNode.position + Vector3.forward * 6f;
                    foreach (var type in picks)
                    {
                        var made = rm.SpawnEnemyGameObject(spot, 0f, -1, type);
                        yield return new WaitForSecondsRealtime(1.5f);
                        if (made.TryGet(out NetworkObject no) && no != null)
                        {
                            var ai = no.GetComponent<EnemyAI>();
                            if (ai != null && !ai.isEnemyDead) ai.KillEnemyOnOwnerClient(false);
                        }
                    }
                    List<GrabbableObject> fresh = new List<GrabbableObject>();
                    for (float t = 0; t < 15 && fresh.Count < picks.Count; t += 0.5f)
                    {
                        yield return new WaitForSecondsRealtime(0.5f);
                        fresh = FindObjectsOfType(bodyT).Cast<GrabbableObject>().Where(b => b != null && !old.Contains(b) && b.NetworkObject != null && b.NetworkObject.IsSpawned).ToList();
                    }
                    MCheck(fresh.Count > 0, "killed monsters left bodies", $"{string.Join(", ", picks.Select(p => p.enemyName))} -> {fresh.Count} bodies");
                    int carried = 0;
                    foreach (var b in fresh)
                    {
                        yield return GrabItem(me, b);
                        if (!grabOk) continue;
                        yield return CarryToShip(sor, me);
                        if (grabOk) carried++;
                    }
                    MCheck(carried > 0, "monster bodies lie in the ship", $"{carried} of {fresh.Count} carried in");
                    bodiesOn = carried > 0;
                }

                // SelfSortingStorage: one item stored in the Smart Cupboard (bought if the ship hasn't one)
                var cupT = CupboardType;
                if (cupT == null) MSkip("Smart Cupboard", "SelfSortingStorage isn't loaded");
                else
                {
                    phase = "team wipe: Smart Cupboard";
                    var cup = FindObjectOfType(cupT);
                    if (cup == null)
                    {
                        int id = sor.unlockablesList.unlockables.FindIndex(u => u != null && u.prefabObject != null && u.prefabObject.GetComponentInChildren(cupT, true) != null);
                        if (id >= 0) { sor.BuyShipUnlockableServerRpc(id, FindObjectOfType<Terminal>().groupCredits); yield return new WaitForSecondsRealtime(5f); cup = FindObjectOfType(cupT); }
                    }
                    if (cup == null) MSkip("Smart Cupboard", "loaded, but no cupboard in the ship and it couldn't be unlocked");
                    else
                    {
                        int was = CupboardCount();
                        var g = SpawnScrap(sor, me.transform.position + Vector3.up, 52);
                        yield return new WaitForSecondsRealtime(1.5f);
                        if (g != null) yield return GrabItem(me, g);
                        if (g != null && grabOk)
                        {
                            me.TeleportPlayer(sor.playerSpawnPositions[(int)me.playerClientId].position);
                            me.isInsideFactory = false; me.isInElevator = true; me.isInHangarShipRoom = true;
                            yield return new WaitForSecondsRealtime(1f);
                            try { AccessTools.Method(cupT, "StoreObject").Invoke(cup, new object[] { me }); } catch (Exception e) { MFact("cupboard.store", e.InnerException?.Message ?? e.Message); }
                            yield return new WaitForSecondsRealtime(3f);
                        }
                        int now = CupboardCount();
                        MCheck(now > was, "Smart Cupboard: an item is stored", $"{was} -> {now}");
                        cupboardOn = now > 0;
                    }
                }

                // Ship Inventory: one item stored as its chute stores it (the item's data into the list, the item removed)
                var invT = InventoryType;
                var dataT = ModType("ShipInventoryUpdated.Objects.ItemData");
                if (invT == null || dataT == null) MSkip("Ship Inventory", "ShipInventoryUpdated isn't loaded");
                else if (FindObjectOfType(invT) == null) MSkip("Ship Inventory", "loaded, but its inventory isn't in the game");
                else
                {
                    phase = "team wipe: Ship Inventory";
                    // its [Inventory] ClearOnWipe (default true) empties it on a team wipe by design; the pack sets false (2026-12-13
                    // laptop run: 1 -> 0 with the default). Set false for this run (host's value is the synced one) and put back after.
                    siuClear = SiuClearOnWipe();
                    if (siuClear != null)
                    {
                        siuOld = siuClear.Value;
                        siuClear.Value = false;
                        MFact("shipinventory.clear_on_wipe", $"{siuOld} -> {siuClear.Value} for this run (the pack's setting is false)");
                    }
                    else MFact("shipinventory.clear_on_wipe", "couldn't read [Inventory] ClearOnWipe: with its default (true) a wipe empties Ship Inventory by design");
                    int was = InventoryCount();
                    var g = SpawnScrap(sor, sor.playerSpawnPositions[(int)me.playerClientId].position + Vector3.up, 63);
                    yield return new WaitForSecondsRealtime(1.5f);
                    if (g != null)
                    {
                        try
                        {
                            var one = Array.CreateInstance(dataT, 1);
                            one.SetValue(Activator.CreateInstance(dataT, g, true), 0);
                            AccessTools.Method(invT, "Add").Invoke(null, new object[] { one });
                            g.NetworkObject.Despawn(true);
                        }
                        catch (Exception e) { MFact("inventory.store", e.InnerException?.Message ?? e.Message); }
                    }
                    yield return new WaitForSecondsRealtime(1.5f);
                    int now = InventoryCount();
                    MCheck(now > was, "Ship Inventory: an item is stored", $"{was} -> {now}");
                    inventoryOn = now > 0;
                }

                me.TeleportPlayer(sor.playerSpawnPositions[(int)me.playerClientId].position);
                me.isInsideFactory = false; me.isInElevator = true; me.isInHangarShipRoom = true;
                yield return new WaitForSecondsRealtime(3f);
                var before = Count();
                MFact("teamwipe.before", before);

                phase = "team wipe: host dies";
                sor.allowLocalPlayerDeath = true;
                me.KillPlayer(Vector3.zero);
                yield return new WaitForSecondsRealtime(3f);
                MCheck(me.isPlayerDead, "the host died");
                phase = "team wipe: waiting for the guest to die";   // the guest dies when it sees the host dead
                for (float t = 0; t < 90 && !sor.allPlayersDead && !sor.shipIsLeaving && !sor.inShipPhase; t += 1f) yield return new WaitForSecondsRealtime(1f);
                MCheck(sor.allPlayersDead || sor.shipIsLeaving || sor.inShipPhase, "everyone died (team wipe)", $"living players {sor.livingPlayers}");
                phase = "team wipe: ship leaving";
                for (float t = 0; t < 180 && !sor.inShipPhase; t += 1f) yield return new WaitForSecondsRealtime(1f);
                MCheck(sor.inShipPhase, "back in orbit after the team wipe");
                phase = "team wipe: after the reset";
                yield return new WaitForSecondsRealtime(20f);
                var after = Count();
                MFact("teamwipe.after", after);
                RecordWorld("after_teamwipe", sor);

                MCheck(after.ShipScrap >= before.ShipScrap, "KeepScrap: the scrap in the ship is still there", $"{before.ShipScrap} -> {after.ShipScrap}");
                if (bodiesOn) MCheck(after.Bodies == before.Bodies, "monster bodies are still in the ship (Extermination Crew)", $"{before.Bodies} -> {after.Bodies}; before: {before.BodyNames}; after: {after.BodyNames}");
                if (cupboardOn) MCheck(after.Cupboard == before.Cupboard, "Smart Cupboard still has its stored items", $"{before.Cupboard} -> {after.Cupboard}");
                if (inventoryOn) MCheck(after.Inventory == before.Inventory, "Ship Inventory still has its stored items", $"{before.Inventory} -> {after.Inventory} (ClearOnWipe {(siuClear != null ? siuClear.Value.ToString() : "unknown")})");
                if (siuClear != null) siuClear.Value = siuOld;
                MCheck(!me.isPlayerDead, "the host is alive again in orbit");
            }

            IEnumerator ClientTeamWipe(StartOfRound sor)
            {
                var me = sor.localPlayerController;
                phase = "team wipe: waiting for the host to die";
                var host = sor.allPlayerScripts.FirstOrDefault(p => p != null && p.playerClientId == 0);
                for (float t = 0; t < 360 && host != null && !host.isPlayerDead && !sor.inShipPhase; t += 1f) yield return new WaitForSecondsRealtime(1f);
                MCheck(host != null && host.isPlayerDead, "saw the host die");
                if (host == null || !host.isPlayerDead) yield break;
                yield return new WaitForSecondsRealtime(2f);
                phase = "team wipe: dying";
                sor.allowLocalPlayerDeath = true;
                me.KillPlayer(Vector3.zero);
                yield return new WaitForSecondsRealtime(3f);
                MCheck(me.isPlayerDead, "the guest died too (team wipe)");
                phase = "team wipe: ship leaving";
                for (float t = 0; t < 180 && !sor.inShipPhase; t += 1f) yield return new WaitForSecondsRealtime(1f);
                MCheck(sor.inShipPhase, "back in orbit after the team wipe");
                yield return new WaitForSecondsRealtime(20f);
                MFact("teamwipe.after_client_view", Count());
                RecordWorld("after_teamwipe", sor);
                MCheck(!me.isPlayerDead, "the guest is alive again in orbit");
            }
        }
    }
}
