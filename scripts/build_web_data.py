"""Génère web/data.js à partir des données vérifiées data/ds{1,2,3}/*.json
et ajoute les cartes schématiques SVG multi-étages à pins numérotés (avec 2 sources).
Aucune donnée inventée, aucune image protégée embarquée."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
WEB.mkdir(exist_ok=True)
(WEB / "icons").mkdir(exist_ok=True)

FEX_DS1 = "https://darksouls.wiki.fextralife.com/Game+Progress+Route"
WIK_DS1_T = "https://darksouls.wikidot.com/trophies"
WIK_DS1_R = "https://darksouls.wikidot.com/rare-weapons"
WIK_DS1_C = "https://darksouls.wikidot.com/covenants"
WIK_DS1_S = "https://darksouls.wikidot.com/sorceries"
WIK_DS1_P = "https://darksouls.wikidot.com/pyromancies"
WIK_DS1_M = "https://darksouls.wikidot.com/miracles"

def pin(num, ptype, x, y, safe_title, real_title, howto, img_url, img_alt, verified=True, sources=None, item_id=None):
    return {
        "num": num,
        "type": ptype,  # fire | item | npc | danger
        "x": x,
        "y": y,
        "safe_title": safe_title,
        "real_title": real_title,
        "howto": howto,
        "image_ref_url": img_url,
        "image_alt_safe": img_alt,
        "verified": verified,
        "related_item_id": item_id,
        "sources": sources or [
            {"label": "Fextralife — Game Progress Route", "url": FEX_DS1, "status": "verifie"},
            {"label": "Wikidot — Areas / Trophies", "url": WIK_DS1_T, "status": "verifie"}
        ]
    }

# Cartes schématiques SVG (vue de dessus indicative, clairement étiquetées « Schéma non contractuel »).
# Les coordonnées placent l'ordre logique/étage (jamais prétendues pixel-exactes du moteur du jeu).
DS1_MAPS = {
    "zone_01": {
        "schematic_note": "Schéma non contractuel (organisation par étage et ordre logique, pas à l'échelle du jeu). Ajoute une capture de référence côte à côte pour comparer.",
        "reference_map_url": "https://darksouls.wiki.fextralife.com/Undead+Asylum",
        "floors": [
            {
                "id": "f1",
                "label": "Rez-de-chaussée / Cour",
                "shapes": [
                    {"t": "rect", "x": 12, "y": 64, "w": 22, "h": 22, "lbl": "Cellules"},
                    {"t": "rect", "x": 40, "y": 54, "w": 18, "h": 26, "lbl": "Cour"},
                    {"t": "rect", "x": 40, "y": 18, "w": 36, "h": 28, "lbl": "Grande salle"},
                    {"t": "rect", "x": 80, "y": 24, "w": 14, "h": 16, "lbl": "Falaise"}
                ],
                "pins": [
                    pin(1, "fire", 49, 68, "Premier feu", "Feu de la cour de l'Asile", "Interagis avec le feu pour ton premier trophée.", "https://darksouls.wiki.fextralife.com/Undead+Asylum", "Lieu du premier feu de repos de la zone 1", True, None, "z1_todo_1"),
                    pin(2, "danger", 58, 32, "Premier boss (porte gauche)", "Asylum Demon — fuis par la gauche la 1re fois", "Fuis par la petite porte latérale pour récupérer ton arme.", "https://darksouls.wiki.fextralife.com/Asylum+Demon", "Arène de la grande salle de la zone 1", True, None, "z1_tip_1"),
                    pin(3, "item", 20, 74, "Objet de retour (plus tard)", "Clé / Poupée de ta cellule (retour zone 8)", "Accessible lors de ton retour en zone 8.", "https://darksouls.wiki.fextralife.com/Peculiar+Doll", "Cellule de départ vue de dessus", True, None, "z8_pickup_1"),
                    pin(4, "danger", 87, 32, "Sortie cinématique", "Transport vers la zone 2", "Traverse les grandes portes après le boss.", "https://darksouls.wiki.fextralife.com/Undead+Asylum", "Sortie en bord de falaise de la zone 1", True, None, "z1_todo_1")
                ]
            },
            {
                "id": "f2",
                "label": "Étage / Balcon",
                "shapes": [
                    {"t": "rect", "x": 20, "y": 22, "w": 24, "h": 54, "lbl": "Couloir haut"},
                    {"t": "rect", "x": 48, "y": 22, "w": 32, "h": 24, "lbl": "Balcon boss"},
                    {"t": "rect", "x": 52, "y": 54, "w": 24, "h": 22, "lbl": "Salle décombres"}
                ],
                "pins": [
                    pin(1, "npc", 64, 65, "Personnage blessé", "Oscar d'Astora (remet le soin)", "Épuise ses dialogues pour recevoir ta fiole de soin.", "https://darksouls.wiki.fextralife.com/Oscar+of+Astora", "Personnage assis dans la salle des décombres", True, None, "z1_npc_1"),
                    pin(2, "item", 32, 48, "Arme de départ", "Reste de ton équipement de classe", "Ne jette surtout pas l'épée brisée de départ !", WIK_DS1_R, "Équipement de départ de la zone 1", True, [{"label": "Wikidot — Rare Weapons", "url": WIK_DS1_R, "status": "verifie"}], "z1_pickup_1"),
                    pin(3, "danger", 64, 34, "Rebord plongeant", "Position d'attaque plongeante", "Laisse-toi tomber en appuyant sur R1.", FEX_DS1, "Balcon surplombant la grande salle", True, None, "z1_tip_1")
                ]
            }
        ]
    },
    "zone_02": {
        "schematic_note": "Schéma non contractuel de la zone hub (2 niveaux : surface et sous-sol). Ajoute une carte de référence si tu veux comparer.",
        "reference_map_url": "https://darksouls.wiki.fextralife.com/Firelink+Shrine",
        "floors": [
            {
                "id": "f1",
                "label": "Surface (Sanctuaire)",
                "shapes": [
                    {"t": "rect", "x": 36, "y": 38, "w": 28, "h": 28, "lbl": "Feu central"},
                    {"t": "rect", "x": 70, "y": 32, "w": 20, "h": 34, "lbl": "Ruines haut"},
                    {"t": "rect", "x": 10, "y": 24, "w": 22, "h": 48, "lbl": "Cimetière"},
                    {"t": "rect", "x": 42, "y": 10, "w": 22, "h": 20, "lbl": "Vers zone 3"}
                ],
                "pins": [
                    pin(1, "fire", 50, 52, "Feu principal", "Feu du Sanctuaire", "Point central relié à de nombreux raccourcis.", FEX_DS1, "Feu central du point de repos", True, None, "z2_alert_1"),
                    pin(2, "npc", 46, 44, "Guerrier assis", "Guerrier déprimé", "Te donne la direction des deux cloches.", FEX_DS1, "Personnage assis près du feu", True, None, "z2_npc_1"),
                    pin(3, "npc", 78, 46, "Personnage clerc", "Petrus (serment 1)", "Rejoins le premier serment de coopération dès ton arrivée.", WIK_DS1_C, "Personnage debout dans les ruines hautes", True, [{"label": "Wikidot — Covenants", "url": WIK_DS1_C, "status": "verifie"}], "z2_todo_1"),
                    pin(4, "item", 20, 48, "Objets rapides (cimetière)", "Objets à ramasser en courant (ennemis forts)", "Évite le combat au début : passe en courant si tu veux les objets.", FEX_DS1, "Allée ouest avec tombes", True, None, "z2_pickup_1")
                ]
            },
            {
                "id": "f2",
                "label": "Sous-sol / Accès",
                "shapes": [
                    {"t": "rect", "x": 20, "y": 24, "w": 30, "h": 24, "lbl": "Ascenseur zone 4"},
                    {"t": "rect", "x": 54, "y": 54, "w": 30, "h": 24, "lbl": "Vers zone 13"}
                ],
                "pins": [
                    pin(1, "item", 35, 36, "Raccourci ascenseur", "Lien direct vers zone 4 (et accès toit retour zone 1)", "Saute sur le rebord bas dès que l'ascenseur décolle.", FEX_DS1, "Cage d'ascenseur verticale", True, None, "z2_pickup_1"),
                    pin(2, "danger", 69, 66, "Descente tardive", "Ascenseur vers les ruines inondées", "À garder pour plus tard (sauf achat sort initial).", FEX_DS1, "Escalier descendant sous le sanctuaire", True, None, "z2_alert_1")
                ]
            }
        ]
    },
    "zone_03": {
        "schematic_note": "Schéma non contractuel (2 niveaux : village haut et pont/dessous). Positions logiques vérifiées sur Fextralife & Wikidot.",
        "reference_map_url": "https://darksouls.wiki.fextralife.com/Undead+Burg",
        "floors": [
            {
                "id": "f1",
                "label": "Village haut",
                "shapes": [
                    {"t": "rect", "x": 12, "y": 60, "w": 24, "h": 20, "lbl": "Arrivée"},
                    {"t": "rect", "x": 40, "y": 46, "w": 22, "h": 22, "lbl": "Feu"},
                    {"t": "rect", "x": 66, "y": 28, "w": 22, "h": 24, "lbl": "Escalier bas"}
                ],
                "pins": [
                    pin(1, "fire", 51, 57, "Feu principal", "Feu du village", "Bon point d'appui pour explorer.", FEX_DS1, "Pièce de feu du village", True, None, "z3_todo_1"),
                    pin(2, "npc", 58, 72, "Marchand caché", "Marchand mort-vivant (clé résidence + coffre)", "Brise les caisses près des deux ennemis à lance.", WIK_DS1_S, "Petit balcon caché derrière des caisses", True, [{"label": "Wikidot — Sorceries", "url": WIK_DS1_S, "status": "verifie"}], "z3_pickup_1"),
                    pin(3, "danger", 77, 40, "Chevalier puissant", "Chevalier noir (drops rares)", "Optionnel maintenant : farmable en zone finale.", WIK_DS1_R, "Escalier descendant gardé", True, [{"label": "Wikidot — Rare Weapons", "url": WIK_DS1_R, "status": "verifie"}], "z3_alert_1")
                ]
            },
            {
                "id": "f2",
                "label": "Pont & Dessous",
                "shapes": [
                    {"t": "rect", "x": 14, "y": 40, "w": 72, "h": 18, "lbl": "Grand pont"},
                    {"t": "rect", "x": 34, "y": 64, "w": 30, "h": 18, "lbl": "Dessous du pont"}
                ],
                "pins": [
                    pin(1, "npc", 20, 49, "Chevalier du soleil", "Solaire d'Astora", "Épuise son dialogue pour recevoir l'objet de coop.", FEX_DS1, "Balcon face à l'horizon", True, None, "z3_npc_1"),
                    pin(2, "item", 49, 73, "Arme rare (queue)", "Épée draconique (tirs à l'arc sous le pont)", "Vise la queue qui pend sous le pont.", WIK_DS1_R, "Passage inférieur sous le pont", True, [{"label": "Wikidot — Rare Weapons", "url": WIK_DS1_R, "status": "verifie"}], "z3_pickup_2"),
                    pin(3, "fire", 80, 49, "Feu + autel caché", "Autel solaire (Serment 4)", "25 Foi requis (-5 par boss aidé en coop).", WIK_DS1_C, "Extrémité protégée du pont", True, [{"label": "Wikidot — Covenants", "url": WIK_DS1_C, "status": "verifie"}], "z3_build_1")
                ]
            }
        ]
    },
    "zone_04": {
        "schematic_note": "Schéma non contractuel (2 niveaux : église/toit et sous-sol forgeron).",
        "reference_map_url": "https://darksouls.wiki.fextralife.com/Undead+Parish",
        "floors": [
            {
                "id": "f1",
                "label": "Église & Clocher",
                "shapes": [
                    {"t": "rect", "x": 14, "y": 54, "w": 24, "h": 24, "lbl": "Parvis / Grille"},
                    {"t": "rect", "x": 42, "y": 36, "w": 28, "h": 38, "lbl": "Nef église"},
                    {"t": "rect", "x": 74, "y": 16, "w": 18, "h": 24, "lbl": "Toit / Cloche"}
                ],
                "pins": [
                    pin(1, "item", 24, 66, "Clés importantes", "Clé sous-sol + Clé mystère", "Devant la grille principale et vers le côté.", FEX_DS1, "Parvis d'entrée de la paroisse", True, None, "z4_pickup_1"),
                    pin(2, "item", 48, 56, "Ascenseur raccourci", "Lien direct vers zone 2", "Active-le tout de suite.", FEX_DS1, "Intérieur latéral de la nef", True, None, "z4_todo_1"),
                    pin(3, "danger", 82, 28, "Boss toit & Cloche 1", "Gargouilles + Première cloche", "Sonne la cloche après la victoire.", WIK_DS1_T, "Toit du bâtiment principal", True, None, "z4_todo_1")
                ]
            },
            {
                "id": "f2",
                "label": "Couloir latéral & Forgeron",
                "shapes": [
                    {"t": "rect", "x": 18, "y": 32, "w": 28, "h": 32, "lbl": "Feu latéral"},
                    {"t": "rect", "x": 54, "y": 32, "w": 28, "h": 32, "lbl": "Atelier bas"}
                ],
                "pins": [
                    pin(1, "fire", 32, 48, "Feu base principale", "Feu de la paroisse", "Embrase-le pour les allers-retours.", FEX_DS1, "Salle de feu entre église et atelier", True, None, "z4_tip_1"),
                    pin(2, "npc", 68, 48, "Forgeron principal", "Andre (voies standard, brute, divine, occulte)", "Améliore ton arme en +5 dès que possible !", FEX_DS1, "Atelier sous le feu", True, None, "z4_npc_1")
                ]
            }
        ]
    },
    "zone_07": {
        "schematic_note": "Schéma non contractuel (2 niveaux : marais inférieur et sortie/2e cloche).",
        "reference_map_url": "https://darksouls.wiki.fextralife.com/Blighttown",
        "floors": [
            {
                "id": "f1",
                "label": "Marais inférieur",
                "shapes": [
                    {"t": "rect", "x": 12, "y": 18, "w": 76, "h": 64, "lbl": "Marais poison"}
                ],
                "pins": [
                    pin(1, "fire", 50, 70, "Feu du marais", "Feu égout inférieur", "Base de farm des grands éclats.", FEX_DS1, "Tunnel abrité au bord du marais", True, None, "z7_tip_1"),
                    pin(2, "npc", 40, 42, "Formatrice cachée", "Quelana (flamme +10 requise !)", "Achète tout avant le boss des ruines volcaniques.", WIK_DS1_P, "Pilier au milieu du marais", True, [{"label": "Wikidot — Pyromancies", "url": WIK_DS1_P, "status": "verifie"}], "z7_npc_1"),
                    pin(3, "item", 20, 56, "Spot grands éclats", "Sangsues du marais", "À gauche du feu du bas.", FEX_DS1, "Côté gauche du bassin", True, None, "z7_tip_1"),
                    pin(4, "danger", 76, 30, "Colline blanche", "Entrée boss 2e cloche", "Garde son âme (×2 exemplaires !).", WIK_DS1_R, "Montée vers l'arène du marais", True, None, "z7_todo_1")
                ]
            },
            {
                "id": "f2",
                "label": "2e cloche & Sous-sol secret",
                "shapes": [
                    {"t": "rect", "x": 20, "y": 24, "w": 30, "h": 28, "lbl": "Cloche 2"},
                    {"t": "rect", "x": 56, "y": 50, "w": 30, "h": 28, "lbl": "Mur illusoire"}
                ],
                "pins": [
                    pin(1, "item", 35, 38, "Levier 2e cloche", "Cloche d'éveil n°2", "Ouvre la grande forteresse (zone 9).", WIK_DS1_T, "Salle de la seconde cloche", True, None, "z7_todo_1"),
                    pin(2, "npc", 71, 64, "Serment caché", "Eingyi + Chaos Servant (ne pas attaquer !)", "Réponds Oui au PNJ accroupi.", WIK_DS1_C, "Pièce derrière mur illusoire", True, [{"label": "Wikidot — Covenants", "url": WIK_DS1_C, "status": "verifie"}], "z7_alert_1")
                ]
            }
        ]
    },
    "zone_10": {
        "schematic_note": "Schéma non contractuel de la zone clé du platine (2 niveaux : extérieur/mécanisme et intérieur/chambres).",
        "reference_map_url": "https://darksouls.wiki.fextralife.com/Anor+Londo",
        "floors": [
            {
                "id": "f1",
                "label": "Extérieur & Tombe",
                "shapes": [
                    {"t": "rect", "x": 16, "y": 22, "w": 24, "h": 24, "lbl": "Arrivée"},
                    {"t": "rect", "x": 46, "y": 40, "w": 22, "h": 22, "lbl": "Tour rotative"},
                    {"t": "rect", "x": 72, "y": 60, "w": 20, "h": 20, "lbl": "Tombe basse"}
                ],
                "pins": [
                    pin(1, "fire", 28, 34, "Feu d'arrivée", "Premier feu zone 10", "Point de départ de la grande cité.", FEX_DS1, "Plateforme d'arrivée lumineuse", True, None, "z10_todo_1"),
                    pin(2, "npc", 82, 70, "Serment caché & boss opt. 1", "Blade of the Darkmoon + Gwyndolin", "Monte rang +1 AVANT de franchir le brouillard !", WIK_DS1_C, "Porte secrète en bas de la tour", True, [{"label": "Wikidot — Covenants", "url": WIK_DS1_C, "status": "verifie"}], "z10_todo_1"),
                    pin(3, "item", 56, 72, "Accès grande toile", "Entrée vers zone secrète 11 (poupée requise)", "Dans la chapelle au pied de l'escalier.", FEX_DS1, "Grande toile murale de la chapelle", True, None, "z10_pickup_1")
                ]
            },
            {
                "id": "f2",
                "label": "Château intérieur",
                "shapes": [
                    {"t": "rect", "x": 14, "y": 24, "w": 28, "h": 34, "lbl": "Salles / Coffres"},
                    {"t": "rect", "x": 48, "y": 22, "w": 22, "h": 26, "lbl": "Forgeron"},
                    {"t": "rect", "x": 48, "y": 54, "w": 36, "h": 28, "lbl": "Salle du duo"}
                ],
                "pins": [
                    pin(1, "item", 28, 40, "Mur illusoire coffres", "Armes de Havel + armure lourde", "Frappe la cheminée dans la pièce.", WIK_DS1_R, "Pièce avec cheminée cachée", True, [{"label": "Wikidot — Rare Weapons", "url": WIK_DS1_R, "status": "verifie"}], "z10_pickup_1"),
                    pin(2, "npc", 59, 35, "Forgeron des armes de boss", "Forgeron géant (à atteindre jusqu'en NG++ !)", "Apporte tes armes de base +10.", WIK_DS1_R, "Atelier du forgeron géant", True, None, "z10_todo_1"),
                    pin(3, "danger", 66, 68, "Duo majeur & serment royal", "Ornstein & Smough + Princess's Guard", "Alterne qui tombe en dernier entre NG et NG+ !", WIK_DS1_T, "Grande salle du duo", True, None, "z10_alert_1")
                ]
            }
        ]
    }
}

def make_placeholder_map(zone, game_id):
    base_url = {
        "ds1": "https://darksouls.wiki.fextralife.com/Game+Progress+Route",
        "ds2": "https://darksouls2.wiki.fextralife.com/Game+Progress+Route",
        "ds3": "https://darksouls3.wiki.fextralife.com/Game+Progress+Route",
    }[game_id]
    pins = []
    for idx, item in enumerate(zone["items"], start=1):
        ptype = "danger" if item["section"] == "alert" else ("npc" if item["section"] == "npc" else ("item" if item["section"] in ("pickup", "todo") else "fire"))
        col = (idx - 1) % 3
        row = (idx - 1) // 3
        x = 24 + col * 26
        y = 32 + row * 28
        pins.append(pin(
            idx, ptype, min(88, x), min(82, y),
            item["safe_title"], item["real_title"], item["instruction"],
            item["sources"][0]["url"] if item["sources"] else base_url,
            f"Point d'intérêt {idx} — {zone['safe_label']}",
            False,  # position schématique simplifiée marquée « non vérifiée »
            item["sources"],
            item["id"]
        ))
    return {
        "schematic_note": "Carte schématique simplifiée (position indicative non vérifiée à 2 sources — ordre des points basé sur la checklist vérifiée). Ajoute une capture de référence côte à côte.",
        "reference_map_url": base_url,
        "floors": [
            {
                "id": "f1",
                "label": "Vue synthétique",
                "shapes": [
                    {"t": "rect", "x": 12, "y": 18, "w": 76, "h": 66, "lbl": zone["safe_label"]}
                ],
                "pins": pins
            }
        ]
    }

def load_game(gid):
    base = ROOT / "data" / gid
    meta = json.loads((base / "meta.json").read_text(encoding="utf-8"))
    trophies = json.loads((base / "trophies.json").read_text(encoding="utf-8"))["trophies"]
    zones = json.loads((base / "zones.json").read_text(encoding="utf-8"))["zones"]
    builds = json.loads((base / "builds.json").read_text(encoding="utf-8"))
    planning = json.loads((base / "planning.json").read_text(encoding="utf-8"))
    lore = json.loads((base / "lore.json").read_text(encoding="utf-8"))
    maps = {}
    missing_images = []
    for z in zones:
        if gid == "ds1" and z["id"] in DS1_MAPS:
            maps[z["id"]] = DS1_MAPS[z["id"]]
        else:
            maps[z["id"]] = make_placeholder_map(z, gid)
        missing_images.append({
            "id": f"map:{z['id']}",
            "kind": "Carte de référence (vue de dessus)",
            "safe_label": z["safe_label"],
            "real_label": z["real_name"],
            "wiki_url": maps[z["id"]]["reference_map_url"]
        })
        for it in z["items"]:
            missing_images.append({
                "id": f"item:{it['id']}",
                "kind": "Élément / lieu / PNJ",
                "safe_label": it["safe_title"],
                "real_label": it["real_title"],
                "wiki_url": it["sources"][0]["url"] if it["sources"] else maps[z["id"]]["reference_map_url"]
            })
    for le in lore["entries"]:
        missing_images.append({
            "id": f"lore:{le['id']}",
            "kind": "Illustration lore",
            "safe_label": le["safe_label"],
            "real_label": le["real_title"],
            "wiki_url": le["sources"][0]["url"] if le["sources"] else ""
        })
    return {
        "meta": meta,
        "trophies": trophies,
        "zones": zones,
        "builds": builds,
        "planning": planning,
        "lore": lore,
        "maps": maps,
        "missing_images": missing_images
    }

bundle = {
    "version": "1.0.0",
    "generated_from": "data/ds{1,2,3}/*.json",
    "games": {
        "ds1": load_game("ds1"),
        "ds2": load_game("ds2"),
        "ds3": load_game("ds3"),
    }
}

js = "window.DS_GUIDE_DATA = " + json.dumps(bundle, ensure_ascii=False, separators=(",", ":")) + ";\n"
out = WEB / "data.js"
out.write_text(js, encoding="utf-8")
print(f"Generated {out} ({len(js.encode('utf-8'))} bytes)")
for gid, g in bundle["games"].items():
    print(f"  {gid}: {len(g['trophies'])} trophies, {len(g['zones'])} zones, {len(g['maps'])} maps, {len(g['missing_images'])} image slots")
