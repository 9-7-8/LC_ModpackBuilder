using System.Collections;
using System.Linq;
using Unity.Netcode;
using UnityEngine;

namespace ModpackBuilderSmokeTest
{
    public partial class SmokeTest
    {
        /// <summary>Two more steps for BepInEx/mb-kill.txt (added 2026-12-04, for Modpack Harmonizer 0.1.3):
        ///   item|item name or prefab name|scrap value|label   spawn the item inside (host), as the game spawns scrap: Instantiate, Spawn,
        ///        then SetScrapValue (where the game looks for the scan node). Reports its scan node (header, subtext, type, ranges, layer).
        ///   buy|item name|seconds to watch   order one item from the terminal's store list (host, free) and report, from the order on,
        ///        when the item dropship starts its delivery, lands and opens its doors.
        ///   terminal|words   type the words into the ship's terminal (host) and parse them as the game does on Enter, without loading
        ///        the page: reports the page the game (and every mod's patch on ParsePlayerSentence) picked, its text and where it routes.</summary>
        internal partial class Driver
        {
            IEnumerator ItemStep(StartOfRound sor, string[] f)
            {
                string want = f[1];
                int value = f.Length > 2 && int.TryParse(f[2], out int v) ? v : 50;
                string label = f.Length > 3 ? f[3] : want;
                var item = sor.allItemsList.itemsList.FirstOrDefault(i => i != null && i.spawnPrefab != null
                    && (string.Equals(i.itemName, want, System.StringComparison.OrdinalIgnoreCase) || string.Equals(i.spawnPrefab.name, want, System.StringComparison.OrdinalIgnoreCase)));
                if (item == null) { kills.AppendLine($"ITEM {label}: no item or prefab called {want}"); yield break; }
                var rm = RoundManager.Instance;
                var nodes = rm.insideAINodes;
                var at = nodes != null && nodes.Length > 0 ? nodes[(node++ * 7) % nodes.Length].transform.position : sor.localPlayerController.transform.position;
                var prefabNode = item.spawnPrefab.GetComponentInChildren<ScanNodeProperties>(true);
                var go = Instantiate(item.spawnPrefab, at + Vector3.up, Quaternion.identity, rm.spawnedScrapContainer);
                var g = go.GetComponent<GrabbableObject>();
                g.fallTime = 0f;
                go.GetComponent<NetworkObject>().Spawn();
                g.SetScrapValue(value);
                yield return new WaitForSeconds(0.5f);
                var n = go.GetComponentInChildren<ScanNodeProperties>();
                string scan = n == null ? "NO scan node"
                    : $"scan node \"{n.headerText}\" / \"{n.subText}\", type {n.nodeType}, range {n.minRange}-{n.maxRange}, line of sight {n.requiresLineOfSight}, layer {LayerMask.LayerToName(n.gameObject.layer)}, collider {(n.GetComponent<Collider>() != null)}, value {n.scrapValue}";
                kills.AppendLine($"ITEM {label}: {item.itemName} ({item.spawnPrefab.name}) spawned at {P(at)}, scrap value {g.scrapValue}; prefab has a scan node: {prefabNode != null}; spawned one has {scan}");
            }

            IEnumerator BuyStep(StartOfRound sor, string[] f)
            {
                float watch = f.Length > 2 ? float.Parse(f[2], System.Globalization.CultureInfo.InvariantCulture) : 60f;
                var term = FindObjectOfType<Terminal>();
                var ship = FindObjectOfType<ItemDropship>();
                if (term == null || ship == null) { kills.AppendLine($"BUY {f[1]}: no terminal ({term != null}) or no item dropship ({ship != null}) here"); yield break; }
                int index = System.Array.FindIndex(term.buyableItemsList, i => i != null && string.Equals(i.itemName, f[1], System.StringComparison.OrdinalIgnoreCase));
                if (index < 0) { kills.AppendLine($"BUY {f[1]}: not in the store list"); yield break; }
                term.orderedItemsFromTerminal.Add(index);
                kills.AppendLine($"BUY {f[1]}: ordered (store index {index}); dropship timer {ship.shipTimer:0.0}, first order: {ship.playersFirstOrder}");
                float delivering = -1f, landed = -1f, doors = -1f, t = 0f;
                for (; t < watch && !sor.shipIsLeaving; t += 0.25f)
                {
                    if (delivering < 0 && ship.deliveringOrder) delivering = t;
                    if (landed < 0 && ship.shipLanded) landed = t;
                    if (doors < 0 && ship.shipDoorsOpened) doors = t;
                    if (doors >= 0) break;
                    yield return new WaitForSeconds(0.25f);
                }
                if (doors < 0 && ship.shipLanded) { ship.TryOpeningShip(); yield return new WaitForSeconds(1f); if (ship.shipDoorsOpened) doors = t + 1f; }
                string S(float x) => x < 0 ? "never" : $"{x:0.0} s";
                kills.AppendLine($"    delivery started after {S(delivering)}, landed after {S(landed)}, doors open after {S(doors)} (watched {t:0} s)");
            }
        
            IEnumerator TerminalStep(StartOfRound sor, string[] f)
            {
                string words = f[1];
                var term = FindObjectOfType<Terminal>();
                if (term == null) { kills.AppendLine($"TERMINAL {words}: no terminal"); yield break; }
                const System.Reflection.BindingFlags all = System.Reflection.BindingFlags.Instance | System.Reflection.BindingFlags.Public | System.Reflection.BindingFlags.NonPublic;
                string result;
                try
                {
                    var input = typeof(Terminal).GetField("screenText", all).GetValue(term);
                    var text = input.GetType().GetProperty("text");
                    string before = (string)text.GetValue(input) ?? "";
                    text.SetValue(input, before + words);
                    term.textAdded = words.Length;
                    var node = (TerminalNode)typeof(Terminal).GetMethod("ParsePlayerSentence", all).Invoke(term, null);
                    text.SetValue(input, before);
                    term.textAdded = 0;
                    if (node == null) result = "no page";
                    else
                    {
                        var after = node.terminalOptions?.FirstOrDefault(o => o?.noun != null && o.noun.word == "confirm")?.result ?? node;
                        string moon = after.buyRerouteToMoon >= 0 && after.buyRerouteToMoon < sor.levels.Length ? sor.levels[after.buyRerouteToMoon].PlanetName : "none";
                        string shown = node.displayText == null ? "NULL" : node.displayText.Replace('\n', ' ').Trim();
                        result = $"page {node.name}, routes to {moon} (buyRerouteToMoon {after.buyRerouteToMoon}), text: {(shown.Length > 90 ? shown.Substring(0, 90) + "..." : shown)}";
                    }
                }
                catch (System.Exception e) { result = "threw " + (e.InnerException ?? e).GetType().Name + ": " + (e.InnerException ?? e).Message; }
                kills.AppendLine($"TERMINAL \"{words}\": {result}");
                yield return new WaitForSeconds(0.5f);
            }
        }
    }
}
