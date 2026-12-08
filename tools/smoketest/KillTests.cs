using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Text;
using BepInEx;
using BepInEx.Bootstrap;
using BepInEx.Configuration;
using Unity.Netcode;
using UnityEngine;

namespace ModpackBuilderSmokeTest
{
    public partial class SmokeTest
    {
        /// <summary>Kill tests, only with --mb-kill on the command line (added 2026-12-02 for the Kill Enemies Harmonizer). After landing, the host
        /// runs the steps in BepInEx/mb-kill.txt, one per line, fields separated by "|":
        ///   kill|enemy name|player, none, destroy or direct|seconds to watch|label[|seconds alive]   spawn the enemy inside (or outside, for outside enemies) and kill it
        ///        (seconds alive: how long it lives first, 2 by default; with more, it reports how far it moved and its state, to show its AI runs):
        ///        player = hits from the local player, none = hits from nobody (a trap), destroy = KillEnemyOnOwnerClient(true) (a clean-up), direct = KillEnemyOnOwnerClient(false)
        ///   targets|Full.Type.Name|static field or property holding a list of enemies|player or none|seconds   kill every enemy in it (e.g. Huntdown's targets)
        ///   set|plugin GUID|section|key|value   change a plugin's setting while the game runs
        ///   probe|Full.Type.Name|static field   print its value after each kill
        ///   wait|seconds
        ///   list   print every enemy type loaded, whether it can die, and its prefab's HP (to find a mod's enemy names)
        ///   player|near|on or off   (added 2026-12-04) on: each following kill step also puts the local player inside, at the AI node
        ///        nearest the enemy's spawn point that's 3 to 20 m away, right after the enemy spawns (so enemies that only act on a
        ///        player nearby, chase, touch or attack, get to do it)
        ///   player|health|n   set the local player's health to n (e.g. low, to see if an enemy's attack can kill)
        ///   player|report   print the local player's state: where, inside or not, health, dead, the game's cause of death and Coroner's
        ///   hold|enemy name|item name|seconds|label   (added 2026-12-04, for mods that make enemies use items) spawn the enemy inside,
        ///        spawn the item at it and, for a hoarding bug, make it grab the item (host only, its own GrabItem); watch for that many
        ///        seconds (honours player|near), report what it holds, then remove the enemy
        /// Then it reports where the enemy went (hidden at -10000, removed), every item that appeared while watching and where it ended up,
        /// and the ship's credits before and after. Without --mb-kill none of this runs.</summary>
        internal partial class Driver
        {
            static bool KillTestsWanted => Environment.GetCommandLineArgs().Contains("--mb-kill");
            readonly StringBuilder kills = new StringBuilder();
            readonly List<(Type type, string member)> probes = new List<(Type, string)>();
            int node;
            static readonly Vector3 Void = new Vector3(-10000f, -10000f, -10000f);

            static string P(Vector3 v) => $"({v.x:0.0}, {v.y:0.0}, {v.z:0.0})";
            static bool InVoid(Vector3 v) => (v - Void).sqrMagnitude < 500f * 500f;

            static Type FindType(string name) => AppDomain.CurrentDomain.GetAssemblies().Select(a => { try { return a.GetType(name, false); } catch { return null; } }).FirstOrDefault(t => t != null);

            static object Static(Type t, string member)
            {
                const BindingFlags all = BindingFlags.Static | BindingFlags.Public | BindingFlags.NonPublic;
                if (t.GetField(member, all) is FieldInfo f) return f.GetValue(null);
                if (t.GetProperty(member, all) is PropertyInfo p) return p.GetValue(null);
                return "(no such member)";
            }

            IEnumerator KillTests(StartOfRound sor)
            {
                string file = Path.Combine(Paths.BepInExRootPath, "mb-kill.txt");
                if (!File.Exists(file)) { Step(false, "kill tests: no BepInEx/mb-kill.txt"); yield break; }
                int run = 0, failed = 0;
                foreach (string raw in File.ReadAllLines(file))
                {
                    string line = raw.Trim();
                    if (line == "" || line.StartsWith("#")) continue;
                    var f = line.Split('|').Select(x => x.Trim()).ToArray();
                    // The round can end in the middle (an enemy killed the player and the ship left, 2026-12-05 MB-5mTest): the moon's
                    // AI nodes are gone then, so stop here and let the run finish normally instead of throwing in the next step.
                    if (f[0] != "list" && f[0] != "probe" && f[0] != "prefabs" && f[0] != "spawned" && RoundOver(sor) is string over)
                    {
                        kills.AppendLine($"STOPPED before \"{line}\": {over}");
                        failed++;
                        break;
                    }
                    switch (f[0])
                    {
                        case "list":
                            kills.AppendLine("ENEMIES " + string.Join(" ; ", Resources.FindObjectsOfTypeAll<EnemyType>().Select(t => $"{t.enemyName}{(t.isOutsideEnemy ? " (outside)" : "")}{(t.canDie ? "" : " [can't die]")}{(t.enemyPrefab != null && t.enemyPrefab.GetComponent<EnemyAI>() is EnemyAI ai ? $" hp={ai.enemyHP}" : "")}").Distinct().OrderBy(x => x)));
                            break;
                        case "prefabs":
                            // (2026-12-08, QUEUE 5m SCP-999) enemy prefabs that would put a bad entry in RoundManager.SpawnedEnemies:
                            // vanilla adds prefab.GetComponent<EnemyAI>() (the root only), so no EnemyAI on the root = a null entry;
                            // a null eye breaks anything that checks line of sight to other enemies (SnowyLib TargetClosestEnemy).
                            foreach (var t in Resources.FindObjectsOfTypeAll<EnemyType>().Where(t => t.enemyPrefab != null).GroupBy(t => t.enemyPrefab).Select(g => g.First()).OrderBy(t => t.enemyName))
                            {
                                var root = t.enemyPrefab.GetComponent<EnemyAI>();
                                var child = root == null ? t.enemyPrefab.GetComponentInChildren<EnemyAI>(true) : null;
                                if (root == null) kills.AppendLine($"PREFAB {t.enemyName} ({t.enemyPrefab.name}): no EnemyAI on the root{(child != null ? $" (one on child '{child.name}', {child.GetType().FullName}, {child.GetType().Assembly.GetName().Name})" : "")}");
                                else if (root.eye == null) kills.AppendLine($"PREFAB {t.enemyName} ({t.enemyPrefab.name}): eye is null ({root.GetType().FullName}, {root.GetType().Assembly.GetName().Name})");
                            }
                            kills.AppendLine("PREFABS checked");
                            break;
                        case "spawned":
                            {
                                var list = RoundManager.Instance.SpawnedEnemies;
                                int nul = list.Count(e => (object)e == null), gone = list.Count(e => (object)e != null && e == null), noEye = list.Count(e => e != null && e.eye == null);
                                kills.AppendLine($"SPAWNED {list.Count}: {nul} null, {gone} destroyed, {noEye} without eye" + string.Concat(list.Where(e => e != null && e.eye == null).Select(e => $" ; no eye: {e.enemyType?.enemyName} ({e.GetType().FullName})")));
                            }
                            break;
                        case "wait":
                            yield return new WaitForSeconds(float.Parse(f[1], System.Globalization.CultureInfo.InvariantCulture));
                            break;
                        case "probe":
                            var pt = FindType(f[1]);
                            if (pt == null) kills.AppendLine($"PROBE {f[1]}: type not found");
                            else probes.Add((pt, f[2]));
                            break;
                        case "set":
                            kills.AppendLine(Set(f[1], f[2], f[3], f[4]));
                            yield return new WaitForSeconds(1f);
                            break;
                        case "kill":
                            {
                                run++;
                                bool ok = false;
                                yield return KillOne(sor, f[1], f[2], float.Parse(f[3], System.Globalization.CultureInfo.InvariantCulture), f.Length > 4 ? f[4] : f[1], r => ok = r, f.Length > 5 ? float.Parse(f[5], System.Globalization.CultureInfo.InvariantCulture) : 2f);
                                if (!ok) failed++;
                                break;
                            }
                        case "hold":
                            yield return HoldOne(sor, f[1], f[2], float.Parse(f[3], System.Globalization.CultureInfo.InvariantCulture), f.Length > 4 ? f[4] : f[1] + " + " + f[2]);
                            break;
                        case "item":   // ItemSteps.cs
                            yield return ItemStep(sor, f);
                            break;
                        case "buy":   // ItemSteps.cs
                            yield return BuyStep(sor, f);
                            break;
                        case "terminal":   // ItemSteps.cs
                            yield return TerminalStep(sor, f);
                            break;
                        case "player":
                            kills.AppendLine(PlayerStep(sor, f));
                            yield return new WaitForSeconds(0.5f);
                            break;
                        case "targets":
                            {
                                var t = FindType(f[1]);
                                var list = t == null ? null : Static(t, f[2]) as IEnumerable;
                                var enemies = list?.OfType<EnemyAI>().ToList() ?? new List<EnemyAI>();
                                kills.AppendLine($"TARGETS {f[1]}.{f[2]}: {enemies.Count} ({string.Join(", ", enemies.Select(e => e.enemyType.enemyName))})");
                                foreach (var e in enemies)
                                {
                                    run++;
                                    bool ok = false;
                                    yield return Watch(sor, e, f[3], float.Parse(f[4], System.Globalization.CultureInfo.InvariantCulture), "target " + e.enemyType.enemyName, r => ok = r);
                                    if (!ok) failed++;
                                }
                                break;
                            }
                        default:
                            kills.AppendLine("UNKNOWN STEP: " + line);
                            break;
                    }
                }
                Step(failed == 0, $"kill tests: {run} kills, {failed} didn't die or were stopped");
            }

            /// <summary>Why the kill steps can't go on (the round is over or ending), or null while they can.</summary>
            static string RoundOver(StartOfRound sor)
            {
                if (sor == null || RoundManager.Instance == null) return "no round";
                if (sor.inShipPhase) return "the ship is back in orbit";
                if (sor.shipIsLeaving) return "the ship is leaving";
                var p = sor.localPlayerController;
                if (p == null) return "no local player";
                if (p.isPlayerDead) return "the local player is dead" + (p.causeOfDeath != CauseOfDeath.Unknown ? $" ({p.causeOfDeath})" : "");
                return null;
            }

            bool playerNear, playerTouch;

            string PlayerStep(StartOfRound sor, string[] f)
            {
                var p = sor.localPlayerController;
                switch (f.Length > 1 ? f[1] : "")
                {
                    case "near":
                        // on: 3 to 20 m away, in its sight if possible; touch: right where it spawns (to test what its touch does)
                        playerTouch = f.Length > 2 && f[2] == "touch";
                        playerNear = playerTouch || (f.Length > 2 && f[2] == "on");
                        return $"PLAYER near: {(playerTouch ? "touch" : playerNear ? "on" : "off")}";
                    case "health":
                        p.health = int.Parse(f[2], System.Globalization.CultureInfo.InvariantCulture);
                        // as the game does when a hit leaves a player under 10: critically injured, so the next hit can kill
                        // (above that, DamagePlayer leaves a player with 5 health instead of killing them)
                        if (p.health < 10) p.MakeCriticallyInjured(true);
                        HUDManager.Instance?.UpdateHealthUI(p.health, false);
                        return $"PLAYER health set to {p.health} (critically injured: {p.criticallyInjured})";
                    case "report":
                        string coroner = "(Coroner not installed)";
                        var api = FindType("Coroner.API");
                        var get = api?.GetMethods(BindingFlags.Public | BindingFlags.Static).FirstOrDefault(m => m.Name == "GetCauseOfDeath" && m.GetParameters().Length >= 1 && m.GetParameters()[0].ParameterType.Name == "PlayerControllerB");
                        if (get != null)
                        {
                            try { var args = get.GetParameters().Select((x, i) => i == 0 ? (object)p : (x.HasDefaultValue ? x.DefaultValue : null)).ToArray(); coroner = get.Invoke(null, args)?.ToString() ?? "none"; }
                            catch (Exception e) { coroner = "error: " + (e.InnerException ?? e).Message; }
                        }
                        return $"PLAYER at {P(p.transform.position)}, inside: {p.isInsideFactory}, health: {p.health}, dead: {p.isPlayerDead}, cause of death: {p.causeOfDeath}, Coroner: {coroner}";
                    default:
                        return "UNKNOWN PLAYER STEP: " + string.Join("|", f);
                }
            }

            /// <summary>For "player|near|on": the local player goes inside, to the AI node nearest <paramref name="at"/> that's 3 to 20 m away;
            /// for "player|near|touch": onto <paramref name="at"/> itself.</summary>
            void PutPlayerNear(StartOfRound sor, Vector3 at)
            {
                var p = sor.localPlayerController;
                if (playerTouch)
                {
                    p.TeleportPlayer(at);
                    p.isInsideFactory = true;
                    kills.AppendLine($"PLAYER put inside at {P(at)}, where the enemy spawned");
                    return;
                }
                // same floor (within 2 m of height) and in plain sight of the spawn point first, so the enemy can see the player
                var near = RoundManager.Instance.insideAINodes.Where(n => n != null).Select(n => n.transform.position)
                    .Where(v => { float d = Vector3.Distance(v, at); return d >= 3f && d <= 20f; })
                    .OrderBy(v => Vector3.Distance(v, at)).ToList();
                bool InSight(Vector3 v) => Mathf.Abs(v.y - at.y) < 2f && !Physics.Linecast(at + Vector3.up, v + Vector3.up, sor.collidersAndRoomMaskAndDefault, QueryTriggerInteraction.Ignore);
                var spot = near.Where(InSight).Cast<Vector3?>().FirstOrDefault() ?? near.Cast<Vector3?>().FirstOrDefault();
                if (spot == null) { kills.AppendLine($"PLAYER near: no inside AI node 3 to 20 m from {P(at)}"); return; }
                p.TeleportPlayer(spot.Value);
                p.isInsideFactory = true;
                kills.AppendLine($"PLAYER put inside at {P(spot.Value)}, {Vector3.Distance(spot.Value, at):0.0} m from the enemy, {(InSight(spot.Value) ? "in sight of it" : "out of its sight (no node in sight 3 to 20 m away)")}");
            }

            IEnumerator HoldOne(StartOfRound sor, string name, string itemName, float watch, string label)
            {
                var type = Resources.FindObjectsOfTypeAll<EnemyType>().FirstOrDefault(t => t.enemyName == name);
                var item = sor.allItemsList.itemsList.FirstOrDefault(i => i != null && i.itemName == itemName);
                if (type == null || item == null) { kills.AppendLine($"HOLD {label}: no enemy called {name} or no item called {itemName}"); yield break; }
                var rm = RoundManager.Instance;
                var nodes = rm.insideAINodes;
                if (nodes == null || nodes.Length == 0) { kills.AppendLine($"HOLD {label}: no AI nodes"); yield break; }
                var at = nodes[(node++ * 7) % nodes.Length].transform.position;
                var made = rm.SpawnEnemyGameObject(at, 0f, -1, type);
                if (!made.TryGet(out NetworkObject no)) { kills.AppendLine($"HOLD {label}: couldn't spawn {name}"); yield break; }
                var ai = no.GetComponent<EnemyAI>();
                var go = Instantiate(item.spawnPrefab, at + Vector3.up, Quaternion.identity, rm.spawnedScrapContainer);
                var g = go.GetComponent<GrabbableObject>();
                g.fallTime = 0f;
                go.GetComponent<NetworkObject>().Spawn();
                yield return new WaitForSeconds(0.5f);
                string grabbed = "not a hoarding bug: item left at its feet";
                if (ai is HoarderBugAI bug)
                {
                    try { bug.GrabItem(go.GetComponent<NetworkObject>()); grabbed = bug.heldItem?.itemGrabbableObject == g ? "grabbed it" : "DIDN'T grab it"; }
                    catch (Exception ex) { grabbed = "GrabItem threw " + ex.GetType().Name + ": " + ex.Message; }
                }
                kills.AppendLine($"HOLD {label}: {name} spawned at {P(at)} with {itemName}: {grabbed}");
                if (playerNear) PutPlayerNear(sor, at);
                for (float t = 0f; t < watch && ai != null && !sor.shipIsLeaving; t += 0.5f) yield return new WaitForSeconds(0.5f);
                var p = sor.localPlayerController;
                string holds = ai is HoarderBugAI b2 ? (b2.heldItem?.itemGrabbableObject?.itemProperties?.itemName ?? "nothing") : "n/a";
                kills.AppendLine($"    after {watch:0} s: {name} {(ai == null ? "gone" : ai.isEnemyDead ? "dead" : "alive")}, holds {holds}; player health {p.health}, dead: {p.isPlayerDead}");
                if (ai != null && !ai.isEnemyDead) { try { ai.KillEnemyOnOwnerClient(true); } catch (Exception ex) { kills.AppendLine("    removing it threw " + ex.Message); } }
                yield return new WaitForSeconds(1f);
            }

            static string Set(string guid, string section, string key, string value)
            {
                if (!Chainloader.PluginInfos.TryGetValue(guid, out var info) || info.Instance is null) return $"SET {guid}: not installed";
                var cfg = info.Instance.Config;
                var entry = cfg.Keys.Where(k => k.Section == section && k.Key == key).Select(k => cfg[k]).FirstOrDefault();
                if (entry == null) return $"SET {guid} [{section}] {key}: no such setting";
                entry.SetSerializedValue(value);
                return $"SET {info.Metadata.Name} [{section}] {key} = {entry.GetSerializedValue()}";
            }

            IEnumerator KillOne(StartOfRound sor, string name, string how, float watch, string label, Action<bool> done, float alive = 2f)
            {
                var type = Resources.FindObjectsOfTypeAll<EnemyType>().FirstOrDefault(t => t.enemyName == name);
                if (type == null) { kills.AppendLine($"KILL {label}: no enemy called {name}"); done(false); yield break; }
                var rm = RoundManager.Instance;
                var nodes = (type.isOutsideEnemy ? rm.outsideAINodes : rm.insideAINodes)?.Where(n => n != null).ToArray();
                if (nodes == null || nodes.Length == 0) { kills.AppendLine($"KILL {label}: no AI nodes"); done(false); yield break; }
                var at = nodes[(node++ * 7) % nodes.Length].transform.position;
                var made = rm.SpawnEnemyGameObject(at, 0f, -1, type);
                if (!made.TryGet(out NetworkObject no)) { kills.AppendLine($"KILL {label}: couldn't spawn {name}"); done(false); yield break; }
                if (playerNear) PutPlayerNear(sor, at);
                if (alive <= 2f) yield return new WaitForSeconds(2f);
                else
                {
                    var ai = no.GetComponent<EnemyAI>();
                    var from = ai != null ? ai.transform.position : at;
                    float moved = 0f; var last = from; var states = new HashSet<int>(); bool targeted = false;
                    for (float t = 0f; t < alive && ai != null; t += 0.5f)
                    {
                        yield return new WaitForSeconds(0.5f);
                        if (ai == null) break;
                        moved += Vector3.Distance(last, ai.transform.position); last = ai.transform.position;
                        states.Add(ai.currentBehaviourStateIndex); targeted |= ai.targetPlayer != null || ai.movingTowardsTargetPlayer;
                    }
                    kills.AppendLine($"ALIVE {label}: {name} for {alive:0} s: moved {moved:0.0} m, from {P(from)} to {P(last)}; behaviour states {string.Join(",", states)}; targeted a player: {targeted}");
                }
                // the enemy may already be gone (it killed the player, the ship left and the round despawned it)
                if (no == null) { kills.AppendLine($"KILL {label}: {name} was gone before the kill (round over: {sor.inShipPhase || sor.shipIsLeaving})"); done(false); yield break; }
                yield return Watch(sor, no.GetComponent<EnemyAI>(), how, watch, label, done);
            }

            IEnumerator Watch(StartOfRound sor, EnemyAI e, string how, float watch, string label, Action<bool> done)
            {
                if (e == null) { kills.AppendLine($"KILL {label}: the enemy is gone"); done(false); yield break; }
                string name = e.enemyType.enemyName;
                ulong id = e.NetworkObjectId;
                var before = new HashSet<int>(FindObjectsOfType<GrabbableObject>().Select(g => g.GetInstanceID()));
                var term = FindObjectOfType<Terminal>();
                int credits = term != null ? term.groupCredits : -1;
                Vector3 where = e.transform.position;
                float start = Time.time;
                for (int i = 0; i < 12 && e != null && !e.isEnemyDead; i++)
                {
                    where = e.transform.position;
                    // An enemy whose own setup failed can throw here; report it and go on, so one broken enemy doesn't stop the whole run (2026-12-04).
                    string threw = null;
                    try
                    {
                        if (how == "player") e.HitEnemyOnLocalClient(20, Vector3.forward, sor.localPlayerController, true, -1);
                        else if (how == "none") e.HitEnemyOnLocalClient(20, Vector3.forward, null, true, -1);
                        else if (how == "destroy") e.KillEnemyOnOwnerClient(true);
                        else e.KillEnemyOnOwnerClient(false);
                    }
                    catch (Exception ex) { threw = ex.GetType().Name + ": " + ex.Message; }
                    if (threw != null) { kills.AppendLine($"KILL {label}: the kill call threw {threw}"); break; }
                    yield return new WaitForSeconds(0.3f);
                }
                bool dead = e == null || e.isEnemyDead;
                float died = Time.time;
                kills.AppendLine($"KILL {label}: {name} by {how}: {(dead ? "died" : "DIDN'T DIE")} at {P(where)}");
                float hidden = -1, gone = -1;
                var seen = new Dictionary<int, (GrabbableObject item, float when)>();
                while (Time.time - died < watch)
                {
                    if (gone < 0 && e == null) gone = Time.time - died;
                    if (hidden < 0 && e != null && InVoid(e.transform.position)) hidden = Time.time - died;
                    foreach (var g in FindObjectsOfType<GrabbableObject>())
                        if (!before.Contains(g.GetInstanceID()) && !seen.ContainsKey(g.GetInstanceID())) seen[g.GetInstanceID()] = (g, Time.time - died);
                    yield return new WaitForSeconds(0.1f);
                }
                kills.AppendLine($"    enemy: {(hidden >= 0 ? $"hidden at -10000 after {hidden:0.0} s; " : "")}{(gone >= 0 ? $"removed after {gone:0.0} s" : e != null ? $"still there at the end, at {P(e.transform.position)}" : "removed")}");
                if (term != null) kills.AppendLine($"    credits: {credits} -> {term.groupCredits}");
                foreach (var (item, when) in seen.Values)
                {
                    if (item == null) { kills.AppendLine($"    item (gone again), appeared after {when:0.0} s"); continue; }
                    var pos = item.transform.position;
                    string place = InVoid(pos) ? "IN THE VOID" : $"{Vector3.Distance(pos, where):0.0} m from where it died";
                    kills.AppendLine($"    item {item.itemProperties?.itemName} ({item.scrapValue}) appeared after {when:0.0} s, now at {P(pos)}: {place}");
                }
                if (seen.Count == 0) kills.AppendLine("    no items");
                foreach (var (t, member) in probes) kills.AppendLine($"    probe {t.Name}.{member} = {Static(t, member)} (this enemy's NetworkObjectId: {id})");
                done(dead);
            }
        }
    }
}
