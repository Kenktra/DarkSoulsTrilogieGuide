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

FEX_DS2 = "https://darksouls2.wiki.fextralife.com/Game+Progress+Route"
FEX_DS2_TG = "https://darksouls2.wiki.fextralife.com/Trophy+%26+Achievement+Guide"
WIK_DS2_T = "https://darksouls2.wikidot.com/trophies"
WIK_DS2_C = "https://darksouls2.wikidot.com/covenants"
WIK_DS2_G = "https://darksouls2.wikidot.com/gestures"
WIK_DS2_SO = "https://darksouls2.wikidot.com/sorceries"
WIK_DS2_MI = "https://darksouls2.wikidot.com/miracles"
WIK_DS2_PY = "https://darksouls2.wikidot.com/pyromancies"
WIK_DS2_HE = "https://darksouls2.wikidot.com/hexes"

DS2_SRC = [
    {"label": "Wikidot DS2 — Trophies", "url": WIK_DS2_T, "status": "verifie"},
    {"label": "Fextralife DS2 — Trophy & Achievement Guide", "url": FEX_DS2_TG, "status": "verifie"},
]

DS2_MAPS = {
    "ds2_zone_02": {
        "schematic_note": "Schéma non contractuel de la zone hub (2 niveaux : surface/falaise et puits/manoir). Positions logiques vérifiées sur Wikidot DS2 & Fextralife DS2.",
        "reference_map_url": "https://darksouls2.wiki.fextralife.com/Majula",
        "floors": [
            {
                "id": "f1",
                "label": "Surface & Falaise",
                "shapes": [
                    {"t": "rect", "x": 12, "y": 42, "w": 22, "h": 24, "lbl": "Feu & Guide"},
                    {"t": "rect", "x": 40, "y": 36, "w": 24, "h": 28, "lbl": "Obélisque"},
                    {"t": "rect", "x": 70, "y": 24, "w": 20, "h": 24, "lbl": "Falaise pierre"},
                    {"t": "rect", "x": 40, "y": 68, "w": 26, "h": 18, "lbl": "Forgeron / Chat"}
                ],
                "pins": [
                    pin(1, "fire", 23, 54, "Feu central", "Feu de Majula (montée de niveau & lancement manuel NG+)", "Base principale de tout le jeu.", WIK_DS2_T, "Feu central face à la mer", True, DS2_SRC, "ds2_z2_pickup_1"),
                    pin(2, "npc", 52, 50, "Guerrier à l'obélisque", "Saulden (Serment 4 + geste Welcome)", "Épuise ses dialogues.", WIK_DS2_G, "Monument sur la hauteur du village", True, [{"label": "Wikidot DS2 — Gestures", "url": WIK_DS2_G, "status": "verifie"}, {"label": "Wikidot DS2 — Covenants", "url": WIK_DS2_C, "status": "verifie"}], "ds2_z2_npc_1"),
                    pin(3, "danger", 80, 36, "Pierre de serment (DÉFI)", "Company of Champions — QUITTER après le trophée !", "Rend le jeu plus dur et coupe la coop. Utile uniquement pour farm infini hors ligne.", WIK_DS2_C, "Tablette en pierre en bord de falaise", True, DS2_SRC, "ds2_z2_alert_1"),
                    pin(4, "npc", 53, 77, "Chat marchand & forge", "Shalquoir (quitter serment / anneau murmures) & Lenigrast", "La clé de la forge se trouve en zone 3.", WIK_DS2_C, "Cabanes du bas du village", True, DS2_SRC, "ds2_z2_npc_1")
                ]
            },
            {
                "id": "f2",
                "label": "Puits & Manoir",
                "shapes": [
                    {"t": "rect", "x": 18, "y": 30, "w": 28, "h": 34, "lbl": "Grand puits"},
                    {"t": "rect", "x": 54, "y": 26, "w": 30, "h": 40, "lbl": "Manoir carte"}
                ],
                "pins": [
                    pin(1, "item", 32, 46, "Fragment d'Estus & échelle", "Frappe la pierre au bord du puits ; achète la plus chère échelle (12 000 âmes)", "Débloque aussi le trophée de l'échelliste + son geste.", WIK_DS2_T, "Bord du grand puits central", True, DS2_SRC, "ds2_z2_pickup_1"),
                    pin(2, "item", 69, 46, "Carte à 8 flammes", "Manoir de Cale (trophée Carte curieuse)", "La clé s'obtient en zone 3.", WIK_DS2_T, "Sous-sol du manoir", True, DS2_SRC, "ds2_t_map")
                ]
            }
        ]
    },
    "ds2_zone_03": {
        "schematic_note": "Schéma non contractuel (2 niveaux : remparts/marchande et souterrain/cartographe).",
        "reference_map_url": "https://darksouls2.wiki.fextralife.com/Forest+of+Fallen+Giants",
        "floors": [
            {
                "id": "f1",
                "label": "Fort & Remparts",
                "shapes": [
                    {"t": "rect", "x": 14, "y": 32, "w": 28, "h": 28, "lbl": "Feu tour cardinale"},
                    {"t": "rect", "x": 48, "y": 22, "w": 36, "h": 26, "lbl": "Terrasse 2e boss"},
                    {"t": "rect", "x": 48, "y": 54, "w": 36, "h": 24, "lbl": "Raccourci / échelle"}
                ],
                "pins": [
                    pin(1, "npc", 28, 46, "Vieille marchande", "Melentia (clé du forgeron 1 000 âmes + anneau âmes)", "Dépense 10 000 âmes puis parle-lui pour l'anneau +20 % âmes.", WIK_DS2_T, "Près du feu principal du fort", True, DS2_SRC, "ds2_z3_todo_1"),
                    pin(2, "item", 66, 35, "Bouclier 100 % physique", "Bouclier Drangleic (juste après le 2e boss)", "Très utile pendant toute la première moitié du jeu.", FEX_DS2, "Brèche après l'arène en hauteur", True, DS2_SRC, "ds2_z3_todo_1")
                ]
            },
            {
                "id": "f2",
                "label": "Sous-sol & Caverne",
                "shapes": [
                    {"t": "rect", "x": 18, "y": 30, "w": 30, "h": 34, "lbl": "Caverne carte"},
                    {"t": "rect", "x": 54, "y": 30, "w": 30, "h": 34, "lbl": "Ascenseur boss 1"}
                ],
                "pins": [
                    pin(1, "npc", 33, 47, "Cartographe", "Cale (clé du manoir + trophée Carte curieuse)", "Épuise ses dialogues.", WIK_DS2_T, "Petite grotte près du tunnel", True, DS2_SRC, "ds2_z3_npc_1"),
                    pin(2, "danger", 69, 47, "Premier boss", "The Last Giant (trophée Bronze)", "Reste derrière ses chevilles.", WIK_DS2_T, "Grande salle souterraine", True, DS2_SRC, "ds2_z3_todo_1")
                ]
            }
        ]
    },
    "ds2_zone_06": {
        "schematic_note": "Schéma non contractuel (2 niveaux : remparts/forgeron/beffroi et cellule/feu primordial 1).",
        "reference_map_url": "https://darksouls2.wiki.fextralife.com/The+Lost+Bastille",
        "floors": [
            {
                "id": "f1",
                "label": "Forteresse & Forgeron",
                "shapes": [
                    {"t": "rect", "x": 12, "y": 24, "w": 26, "h": 28, "lbl": "Atelier forge"},
                    {"t": "rect", "x": 44, "y": 24, "w": 22, "h": 28, "lbl": "Cellule haute"},
                    {"t": "rect", "x": 70, "y": 24, "w": 22, "h": 50, "lbl": "Beffroi annexe"}
                ],
                "pins": [
                    pin(1, "npc", 25, 38, "Forgeron (braise + torche)", "McDuff (Dull Ember + ~14 000 âmes dépensées)", "Allume le brasero de sa salle pour le faire bouger du coffre.", WIK_DS2_T, "Atelier rez-de-chaussée de la forteresse", True, DS2_SRC, "ds2_z6_todo_1"),
                    pin(2, "npc", 55, 38, "Vendeur pétrifié (sorts)", "Straid (échanges âmes de boss + geste Mock)", "Branche odorante requise.", WIK_DS2_G, "Cellule haute de la forteresse", True, [{"label": "Wikidot DS2 — Sorceries", "url": WIK_DS2_SO, "status": "verifie"}, {"label": "Wikidot DS2 — Gestures", "url": WIK_DS2_G, "status": "verifie"}], "ds2_z6_todo_1"),
                    pin(3, "npc", 81, 49, "Serment des clocheurs", "Bell Keepers (rang 2 = sorcellerie obligatoire)", "Mur illusoire sous le feu (Pharros Lockstone).", WIK_DS2_C, "Entrée du beffroi", True, DS2_SRC, "ds2_t_cov_bell")
                ]
            },
            {
                "id": "f2",
                "label": "Bassin & Feu primordial 1",
                "shapes": [
                    {"t": "rect", "x": 20, "y": 30, "w": 28, "h": 30, "lbl": "Cellules eau"},
                    {"t": "rect", "x": 54, "y": 30, "w": 28, "h": 30, "lbl": "Arène boss 1"}
                ],
                "pins": [
                    pin(1, "npc", 34, 45, "Invocation PNJ (2/3)", "Lucatiel de Mirrah (doit survivre !)", "Garde son invocation active jusqu'à la fin.", FEX_DS2_TG, "Salle sous l'ascenseur", True, DS2_SRC, "ds2_z6_todo_1"),
                    pin(2, "fire", 68, 45, "Feu primordial 1", "Lost Sinner (âme NG+ pour pyromancie)", "En NG+ (ou Ascète), lâche une âme spéciale obligatoire.", WIK_DS2_PY, "Arène sombre au fond de la tour", True, DS2_SRC, "ds2_z6_todo_1")
                ]
            }
        ]
    },
    "ds2_zone_09": {
        "schematic_note": "Schéma non contractuel (2 niveaux : forteresse de lave et beffroi de farm hors ligne).",
        "reference_map_url": "https://darksouls2.wiki.fextralife.com/Iron+Keep",
        "floors": [
            {
                "id": "f1",
                "label": "Pont & Forteresse",
                "shapes": [
                    {"t": "rect", "x": 12, "y": 40, "w": 26, "h": 24, "lbl": "Pont / Marchand"},
                    {"t": "rect", "x": 44, "y": 32, "w": 24, "h": 36, "lbl": "Cour centrale"},
                    {"t": "rect", "x": 72, "y": 24, "w": 20, "h": 32, "lbl": "Arène lave"}
                ],
                "pins": [
                    pin(1, "npc", 25, 52, "Marchand (serment 7)", "Magerold (sorts + Œuf pétrifié plus tard)", "Donne le trophée des anciens une fois l'œuf ramené.", WIK_DS2_C, "Première salle après le pont", True, DS2_SRC, "ds2_t_cov_dragon"),
                    pin(2, "danger", 82, 40, "Feu primordial 2", "Old Iron King (attention au trou de lave)", "En NG+ : âme spéciale pour miracle obligatoire.", WIK_DS2_MI, "Plateforme au bord de la lave", True, DS2_SRC, "ds2_z9_todo_1")
                ]
            },
            {
                "id": "f2",
                "label": "Beffroi annexe (farm)",
                "shapes": [
                    {"t": "rect", "x": 22, "y": 28, "w": 56, "h": 36, "lbl": "Toit / Spot farm clocheurs"}
                ],
                "pins": [
                    pin(1, "item", 50, 46, "Spot hors ligne rang 2", "Mad Warrior (30 kills → Hidden Weapon)", "Alternative hors ligne fiable aux 30 victoires PvP.", WIK_DS2_SO, "Plateforme supérieure du second beffroi", True, [{"label": "Wikidot DS2 — Sorceries", "url": WIK_DS2_SO, "status": "verifie"}, {"label": "Wikidot DS2 — Covenants", "url": WIK_DS2_C, "status": "verifie"}], "ds2_z9_todo_1")
                ]
            }
        ]
    },
    "ds2_zone_10": {
        "schematic_note": "Schéma non contractuel (2 niveaux : échafaudages/tombe et gouffre noir/feu primordial 3).",
        "reference_map_url": "https://darksouls2.wiki.fextralife.com/Black+Gulch",
        "floors": [
            {
                "id": "f1",
                "label": "Tombe & Ravin sombre",
                "shapes": [
                    {"t": "rect", "x": 16, "y": 28, "w": 30, "h": 34, "lbl": "Tombe (serment)"},
                    {"t": "rect", "x": 52, "y": 28, "w": 32, "h": 34, "lbl": "Échafaudages"}
                ],
                "pins": [
                    pin(1, "npc", 31, 45, "Serment des rongeurs", "Rat King (après le boss)", "Débloque le trophée Bronze.", WIK_DS2_C, "Salle après l'arène souterraine", True, DS2_SRC, "ds2_t_cov_rat"),
                    pin(2, "item", 68, 45, "Sorts cachés", "Dark Fog, Scraps of Life, Great Magic Weapon", "Allume la torche pour repérer les braseros.", WIK_DS2_HE, "Passerelles sombres en bois", True, [{"label": "Wikidot DS2 — Hexes", "url": WIK_DS2_HE, "status": "verifie"}], "ds2_z10_todo_1")
                ]
            },
            {
                "id": "f2",
                "label": "Gouffre noir & Boss 3",
                "shapes": [
                    {"t": "rect", "x": 14, "y": 30, "w": 28, "h": 30, "lbl": "Corniche secrète"},
                    {"t": "rect", "x": 48, "y": 30, "w": 36, "h": 30, "lbl": "Feu primordial 3"}
                ],
                "pins": [
                    pin(1, "npc", 28, 45, "Rencontre 1/3 + clé DLC 1", "Grandahl (abyssal 1/3) + 2 géants (âme + clé DLC)", "Laisse-toi tomber sous le rebord pour les trouver.", WIK_DS2_C, "Corniche cachée au bord de la falaise", True, DS2_SRC, "ds2_z10_todo_1"),
                    pin(2, "fire", 66, 45, "Feu primordial 3", "The Rotten (Lucatiel 3/3 + âme NG+ maléfice)", "Détruis les statues poison avant de courir.", WIK_DS2_HE, "Arène en fond de caverne", True, DS2_SRC, "ds2_z10_todo_1")
                ]
            }
        ]
    },
    "ds2_zone_13": {
        "schematic_note": "Schéma non contractuel de la cible NG++ (2 niveaux : hall royal/chancelier et sous-sol abyssal/toit).",
        "reference_map_url": "https://darksouls2.wiki.fextralife.com/Drangleic+Castle",
        "floors": [
            {
                "id": "f1",
                "label": "Hall royal (CIBLE NG++)",
                "shapes": [
                    {"t": "rect", "x": 16, "y": 30, "w": 30, "h": 34, "lbl": "Entrée 2 golems"},
                    {"t": "rect", "x": 52, "y": 26, "w": 32, "h": 40, "lbl": "Escalier fantôme"}
                ],
                "pins": [
                    pin(1, "item", 31, 47, "Porte à âmes", "Tue des ennemis devant les 2 statues pour ouvrir", "Valable à chaque cycle.", FEX_DS2, "Grande façade du château sous la pluie", True, DS2_SRC, "ds2_z13_alert_1"),
                    pin(2, "npc", 68, 46, "MARCHAND VRAI NG++", "Wellager (geste en NG ; 3 sorts serments en vrai NG++)", "Les Ascètes de feu NE fonctionnent PAS ici !", FEX_DS2_TG, "Palier d'escalier monumental", True, DS2_SRC, "ds2_z13_alert_1")
                ]
            },
            {
                "id": "f2",
                "label": "Sous-sol & Toit",
                "shapes": [
                    {"t": "rect", "x": 16, "y": 30, "w": 30, "h": 34, "lbl": "Salle aux portes"},
                    {"t": "rect", "x": 52, "y": 30, "w": 32, "h": 34, "lbl": "Toit orage"}
                ],
                "pins": [
                    pin(1, "npc", 31, 47, "Abyssal 3/3 (donjons)", "Grandahl (3/3) — serment Pilgrims of Dark", "Ouvre l'accès aux 3 donjons + boss caché (maléfice).", WIK_DS2_C, "Pièce cachée sous la trappe", True, DS2_SRC, "ds2_t_cov_dark"),
                    pin(2, "danger", 68, 47, "Boss majeur + PNJ (2/3)", "Looking Glass Knight (Benhart 2/3)", "Invoque le guerrier à épée bleue devant le brouillard.", WIK_DS2_T, "Cour circulaire sous la pluie", True, DS2_SRC, "ds2_z13_alert_1")
                ]
            }
        ]
    },
    "ds2_zone_15": {
        "schematic_note": "Schéma non contractuel de la zone à double alerte critique PNJ.",
        "reference_map_url": "https://darksouls2.wiki.fextralife.com/Aldia%27s+Keep",
        "floors": [
            {
                "id": "f1",
                "label": "Entrée & Hall du savant",
                "shapes": [
                    {"t": "rect", "x": 12, "y": 36, "w": 22, "h": 26, "lbl": "Feu entrée"},
                    {"t": "rect", "x": 40, "y": 30, "w": 24, "h": 36, "lbl": "Hall / Levier"},
                    {"t": "rect", "x": 68, "y": 36, "w": 22, "h": 26, "lbl": "Cellule sorcier"}
                ],
                "pins": [
                    pin(1, "danger", 23, 49, "POINT FINAL PNJ", "Lucatiel — vérifier 3 invocations AVANT de parler !", "Sinon trophée raté jusqu'au NG+.", FEX_DS2_TG, "Cabane du premier feu", True, DS2_SRC, "ds2_z15_alert_1"),
                    pin(2, "danger", 52, 48, "LEVIER INTERDIT !", "Ne tire PAS le levier (libère le sorcier) !", "Parle-lui en carcasse de l'autre côté pour les 2 sorts.", WIK_DS2_SO, "Couloir latéral du hall", True, DS2_SRC, "ds2_z15_alert_1"),
                    pin(3, "npc", 79, 49, "Sorcier royal (2 sorts)", "Navlaan — montrer les preuves SANS tuer les PNJ", "Donne Unleash Magic + Forbidden Sun.", WIK_DS2_PY, "Cellule fermée du rez-de-chaussée", True, DS2_SRC, "ds2_z15_alert_1")
                ]
            }
        ]
    },
    "ds2_zone_17": {
        "schematic_note": "Schéma non contractuel du DLC 1 OBLIGATOIRE sur Scholar of the First Sin (4 sorts requis).",
        "reference_map_url": "https://darksouls2.wiki.fextralife.com/Shulva,+Sanctum+City",
        "floors": [
            {
                "id": "f1",
                "label": "Cité & Sanctuaire (4 sorts)",
                "shapes": [
                    {"t": "rect", "x": 14, "y": 28, "w": 32, "h": 34, "lbl": "Cité-sanctuaire"},
                    {"t": "rect", "x": 52, "y": 28, "w": 34, "h": 34, "lbl": "Temple intérieur"}
                ],
                "pins": [
                    pin(1, "item", 30, 45, "Maléfice DLC 1", "Promised Walk of Peace (obligatoire SotFS)", "Accès depuis la clé du ravin noir.", WIK_DS2_HE, "Secteur extérieur de la cité", True, DS2_SRC, "ds2_z17_pickup_1"),
                    pin(2, "item", 62, 38, "Sorcellerie DLC 1", "Focus Souls (obligatoire SotFS)", "Derrière une porte activée par mécanisme.", WIK_DS2_SO, "Intérieur du temple", True, DS2_SRC, "ds2_z17_pickup_1"),
                    pin(3, "item", 74, 52, "Miracle + Maléfice DLC 1", "Denial + Dark Greatsword (obligatoires SotFS)", "Explore bien chaque salle piégée du temple.", WIK_DS2_MI, "Zone basse du sanctuaire", True, DS2_SRC, "ds2_z17_pickup_1")
                ]
            }
        ]
    },
    "ds2_zone_18": {
        "schematic_note": "Schéma non contractuel du DLC 2 OBLIGATOIRE sur Scholar of the First Sin (4 sorts dont 1 âme complète à 12 fragments).",
        "reference_map_url": "https://darksouls2.wiki.fextralife.com/Brume+Tower",
        "floors": [
            {
                "id": "f1",
                "label": "Tour & Sous-sols (4 sorts)",
                "shapes": [
                    {"t": "rect", "x": 16, "y": 26, "w": 30, "h": 38, "lbl": "Tour haute"},
                    {"t": "rect", "x": 52, "y": 26, "w": 32, "h": 38, "lbl": "Fond / Grand boss"}
                ],
                "pins": [
                    pin(1, "item", 31, 40, "2 pyromancies + 1 maléfice DLC 2", "Dance of Fire, Fire Snake, Recollection", "Obligatoires pour les trophées de magie SotFS.", WIK_DS2_PY, "Niveaux intermédiaires de la tour", True, DS2_SRC, "ds2_z18_pickup_1"),
                    pin(2, "danger", 68, 45, "12e fragment d'âme (pyromancie)", "Âme complète → Outcry (garde au moins 1 coin !)", "Échange l'âme complète auprès du vendeur pétrifié.", WIK_DS2_PY, "Arène tout en bas de la tour", True, DS2_SRC, "ds2_z18_pickup_1")
                ]
            }
        ]
    },
    "ds2_zone_19": {
        "schematic_note": "Schéma non contractuel du DLC 3 OBLIGATOIRE sur Scholar of the First Sin (3 sorts requis).",
        "reference_map_url": "https://darksouls2.wiki.fextralife.com/Frozen+Eleum+Loyce",
        "floors": [
            {
                "id": "f1",
                "label": "Cité gelée (3 sorts)",
                "shapes": [
                    {"t": "rect", "x": 16, "y": 28, "w": 30, "h": 34, "lbl": "Cité (après dégel)"},
                    {"t": "rect", "x": 52, "y": 28, "w": 32, "h": 34, "lbl": "Chemin secondaire"}
                ],
                "pins": [
                    pin(1, "item", 31, 45, "Sorcellerie + Miracle DLC 3", "Soul Flash + Splintering Lightning Spear", "Arrête d'abord le vent glacial pour ouvrir tous les coffres.", WIK_DS2_SO, "Toits et salles dégelées", True, DS2_SRC, "ds2_z19_pickup_1"),
                    pin(2, "item", 68, 45, "Maléfice DLC 3", "Dark Dance (obligatoire SotFS)", "Zone annexe enneigée.", WIK_DS2_HE, "Secteur latéral de la cité", True, DS2_SRC, "ds2_z19_pickup_1")
                ]
            }
        ]
    }
}

FEX_DS3 = "https://darksouls3.wiki.fextralife.com/Game+Progress+Route"
WIK_DS3_T = "https://darksouls3.wikidot.com/trophies"
WIK_DS3_C = "https://darksouls3.wikidot.com/covenants"
WIK_DS3_G = "https://darksouls3.wikidot.com/gestures"
WIK_DS3_R = "https://darksouls3.wikidot.com/rings"

DS3_SRC = [
    {"label": "Wikidot DS3 — Trophies", "url": WIK_DS3_T, "status": "verifie"},
    {"label": "Fextralife DS3 — Game Progress Route", "url": FEX_DS3, "status": "verifie"},
]

DS3_MAPS = {
    "ds3_zone_01": {
        "schematic_note": "Schéma non contractuel (2 niveaux : arène tutoriel et sanctuaire/toit). Positions logiques vérifiées sur Wikidot DS3 & Fextralife DS3.",
        "reference_map_url": "https://darksouls3.wiki.fextralife.com/Firelink+Shrine",
        "floors": [
            {
                "id": "f1",
                "label": "Cimetière & Arène",
                "shapes": [
                    {"t": "rect", "x": 16, "y": 32, "w": 26, "h": 28, "lbl": "Feu départ"},
                    {"t": "rect", "x": 50, "y": 28, "w": 34, "h": 34, "lbl": "Arène boss 1"}
                ],
                "pins": [
                    pin(1, "fire", 29, 46, "Premier feu", "Cimetière des cendres (trophée Bronze)", "Impossible à rater.", WIK_DS3_T, "Allée de départ", True, DS3_SRC, "ds3_z1_todo_1"),
                    pin(2, "danger", 67, 45, "Boss tutoriel", "Iudex Gundyr", "Reste collé derrière lui ; ouvre le hub.", WIK_DS3_T, "Arène circulaire", True, DS3_SRC, "ds3_z1_todo_1")
                ]
            },
            {
                "id": "f2",
                "label": "Sanctuaire & Toit",
                "shapes": [
                    {"t": "rect", "x": 20, "y": 30, "w": 38, "h": 34, "lbl": "5 trônes & PNJ"},
                    {"t": "rect", "x": 64, "y": 26, "w": 24, "h": 36, "lbl": "Toit / Nid"}
                ],
                "pins": [
                    pin(1, "npc", 39, 47, "Forgeron & alliés", "Andre (geste Hurrah), Hawkwood (Collapse), Ludleth (transposition)", "Pense à parler deux fois au forgeron.", WIK_DS3_G, "Intérieur du sanctuaire", True, [{"label": "Wikidot DS3 — Gestures", "url": WIK_DS3_G, "status": "verifie"}, {"label": "Wikidot DS3 — Trophies", "url": WIK_DS3_T, "status": "verifie"}], "ds3_z1_todo_1"),
                    pin(2, "item", 76, 44, "Fragment Estus + geste nid", "Échange un os du retour au nid sur le toit (geste Call Over)", "Accessible via la clé de la tour ou le saut depuis l'arbre.", WIK_DS3_G, "Toit extérieur du sanctuaire", True, DS3_SRC, "ds3_z1_todo_1")
                ]
            }
        ]
    },
    "ds3_zone_02": {
        "schematic_note": "Schéma non contractuel (2 niveaux : remparts/prison et cathédrale basse/boss).",
        "reference_map_url": "https://darksouls3.wiki.fextralife.com/High+Wall+of+Lothric",
        "floors": [
            {
                "id": "f1",
                "label": "Remparts & Prison",
                "shapes": [
                    {"t": "rect", "x": 16, "y": 28, "w": 34, "h": 34, "lbl": "Tour haute"},
                    {"t": "rect", "x": 56, "y": 28, "w": 28, "h": 34, "lbl": "Cellule basse"}
                ],
                "pins": [
                    pin(1, "npc", 70, 45, "Voleur prisonnier", "Greirat (geste Curl Up après l'os)", "La clé de cellule est au niveau inférieur.", WIK_DS3_G, "Cellule fermée de la tour", True, DS3_SRC, "ds3_z2_todo_1")
                ]
            },
            {
                "id": "f2",
                "label": "Cathédrale & Boss",
                "shapes": [
                    {"t": "rect", "x": 16, "y": 30, "w": 28, "h": 30, "lbl": "Prêtresse (Serment)"},
                    {"t": "rect", "x": 54, "y": 30, "w": 30, "h": 30, "lbl": "Arène porte"}
                ],
                "pins": [
                    pin(1, "npc", 30, 45, "Serment 2", "Emma — Voie bleue (bannière + insigne)", "Parle-lui face à l'escalier.", WIK_DS3_C, "Petite église haute", True, DS3_SRC, "ds3_t_cov_wob"),
                    pin(2, "danger", 69, 45, "Boss zone 2", "Vordt (garde son âme pour un anneau !)", "Glisse-toi sous son ventre.", WIK_DS3_T, "Cour face au pont", True, DS3_SRC, "ds3_z2_todo_1")
                ]
            }
        ]
    },
    "ds3_zone_03": {
        "schematic_note": "Schéma non contractuel de la zone critique (2 niveaux : pont/PNJ et cage secrète/boss).",
        "reference_map_url": "https://darksouls3.wiki.fextralife.com/Undead+Settlement",
        "floors": [
            {
                "id": "f1",
                "label": "Pont & Village haut",
                "shapes": [
                    {"t": "rect", "x": 12, "y": 28, "w": 24, "h": 32, "lbl": "Pont brisé"},
                    {"t": "rect", "x": 42, "y": 24, "w": 22, "h": 36, "lbl": "Maisons / Sol"},
                    {"t": "rect", "x": 70, "y": 28, "w": 20, "h": 32, "lbl": "Tour / Prêtresse"}
                ],
                "pins": [
                    pin(1, "npc", 24, 44, "PÈLERIN RATABLE !", "Yoel de Londor (5 niveaux + geste AVANT le 1er seigneur)", "Point de départ de la fin C !", WIK_DS3_G, "Bout du pont brisé", True, DS3_SRC, "ds3_z3_alert_1"),
                    pin(2, "item", 53, 42, "Insigne solaire + pyromancien", "Warrior of Sunlight (sous le plancher) + Cornyx (geste Welcome)", "Explore les maisons avant de descendre.", WIK_DS3_C, "Maisons du village", True, DS3_SRC, "ds3_t_cov_sun"),
                    pin(3, "npc", 80, 44, "Prêtresse (geste Prayer)", "Irina (tomes divins uniquement pour sa bonne fin !)", "Dans l'égout/cellule vers la tour.", WIK_DS3_G, "Sous-sol près de la tour", True, DS3_SRC, "ds3_z3_alert_1")
                ]
            },
            {
                "id": "f2",
                "label": "Cage secrète & Boss",
                "shapes": [
                    {"t": "rect", "x": 16, "y": 30, "w": 30, "h": 32, "lbl": "Ennemi à cage"},
                    {"t": "rect", "x": 52, "y": 30, "w": 32, "h": 32, "lbl": "Arène arbre"}
                ],
                "pins": [
                    pin(1, "danger", 31, 46, "SERMENT 6 RATABLE !", "Mound-makers — monte dans la cage AVANT de battre le boss !", "Apporte 30 vertèbres plus tard pour la pyromancie Warmth.", WIK_DS3_C, "Cour derrière les toits", True, DS3_SRC, "ds3_z3_alert_1"),
                    pin(2, "danger", 68, 46, "Boss optionnel indispensable", "Curse-rotted Greatwood (donne le fourneau de transposition !)", "Vise les sacs blancs.", WIK_DS3_T, "Cour effondrée du village", True, DS3_SRC, "ds3_t_b_tree")
                ]
            }
        ]
    },
    "ds3_zone_04": {
        "schematic_note": "Schéma non contractuel (2 niveaux : route des sacrifices et marais/1er Seigneur).",
        "reference_map_url": "https://darksouls3.wiki.fextralife.com/Farron+Keep",
        "floors": [
            {
                "id": "f1",
                "label": "Route des sacrifices",
                "shapes": [
                    {"t": "rect", "x": 16, "y": 30, "w": 30, "h": 30, "lbl": "Ruines (serment)"},
                    {"t": "rect", "x": 52, "y": 30, "w": 32, "h": 30, "lbl": "Fort & Mage"}
                ],
                "pins": [
                    pin(1, "npc", 31, 45, "Serment 3 + voyageurs", "Horace (Blue Sentinels) + Anri", "Près du feu de la forteresse en ruines.", WIK_DS3_C, "Salle près du feu", True, DS3_SRC, "ds3_t_cov_blue"),
                    pin(2, "npc", 68, 45, "Sorcier & Boss mage", "Orbeck (donne 1 parchemin vite !) + Crystal Sage (âme sort)", "Vise le mage violet en phase 2.", WIK_DS3_T, "Cour et ruines supérieures", True, DS3_SRC, "ds3_t_b_sage")
                ]
            },
            {
                "id": "f2",
                "label": "Marais & 1er Seigneur",
                "shapes": [
                    {"t": "rect", "x": 14, "y": 32, "w": 28, "h": 32, "lbl": "Tour du loup"},
                    {"t": "rect", "x": 48, "y": 24, "w": 18, "h": 44, "lbl": "Marais (3 feux)"},
                    {"t": "rect", "x": 72, "y": 30, "w": 20, "h": 32, "lbl": "Seigneur 1"}
                ],
                "pins": [
                    pin(1, "npc", 28, 48, "Serment 7 + geste", "Watchdogs of Farron (geste Legion Etiquette)", "Monte la longue échelle centrale (30 herbes → Wolf Ring).", WIK_DS3_C, "Plateforme haute du marais", True, DS3_SRC, "ds3_t_cov_far"),
                    pin(2, "item", 57, 46, "Cendres & Invocations", "Dreamchaser's Ashes (geste Sirris !) + Heysel (en NG+)", "Conflit PNJ : sécurise Sirris AVANT toute offrande à Rosaria !", WIK_DS3_G, "Secteur central du marais", True, DS3_SRC, "ds3_z4_alert_1"),
                    pin(3, "danger", 82, 46, "1er Seigneur des Cendres", "Abyss Watchers (vérifie Yoel AVANT !)", "Invoque Gotthard / Londor pour les gestes.", WIK_DS3_T, "Grande porte en haut des escaliers", True, DS3_SRC, "ds3_z4_alert_1")
                ]
            }
        ]
    },
    "ds3_zone_05": {
        "schematic_note": "Schéma non contractuel (2 niveaux : nef/puits et balcon du serment).",
        "reference_map_url": "https://darksouls3.wiki.fextralife.com/Cathedral+of+the+Deep",
        "floors": [
            {
                "id": "f1",
                "label": "Nef, Puits & Boss",
                "shapes": [
                    {"t": "rect", "x": 16, "y": 32, "w": 26, "h": 28, "lbl": "Puits chapelle"},
                    {"t": "rect", "x": 50, "y": 26, "w": 34, "h": 36, "lbl": "Nef & Diacres"}
                ],
                "pins": [
                    pin(1, "npc", 29, 46, "Chevalier dans le puits", "Siegward (geste Rejoice après retour de son armure)", "Achète son armure au marchand malicieux.", WIK_DS3_G, "Puits juste dehors de la chapelle", True, DS3_SRC, "ds3_z5_alert_1"),
                    pin(2, "danger", 67, 44, "Boss prêtres", "Deacons of the Deep (âme sorcellerie + poupée d'accès)", "Frappe l'ennemi à lueur rouge.", WIK_DS3_T, "Autel central de la nef", True, DS3_SRC, "ds3_z5_alert_1")
                ]
            },
            {
                "id": "f2",
                "label": "Hauteur serment",
                "shapes": [
                    {"t": "rect", "x": 22, "y": 28, "w": 56, "h": 36, "lbl": "Chambre de serment (NE RIEN OFFRIR !)"}
                ],
                "pins": [
                    pin(1, "danger", 50, 46, "SERMENT 5 (alerte conflit !)", "Rosaria's Fingers — prends l'insigne SANS offrir de langue !", "Une offrande casse définitivement la quête alliée (anneau Silvercat) jusqu'au cycle suivant.", WIK_DS3_C, "Chambre haute accessible par les chevrons", True, DS3_SRC, "ds3_t_cov_ros")
                ]
            }
        ]
    },
    "ds3_zone_06": {
        "schematic_note": "Schéma non contractuel (2 niveaux : catacombes et lac optionnel).",
        "reference_map_url": "https://darksouls3.wiki.fextralife.com/Catacombs+of+Carthus",
        "floors": [
            {
                "id": "f1",
                "label": "Catacombes",
                "shapes": [
                    {"t": "rect", "x": 16, "y": 30, "w": 30, "h": 32, "lbl": "Couloirs farm"},
                    {"t": "rect", "x": 52, "y": 30, "w": 32, "h": 32, "lbl": "Pont & Boss"}
                ],
                "pins": [
                    pin(1, "item", 31, 46, "Spot vertèbres (hors ligne)", "Squelettes rouges (30 vertèbres → Warmth)", "Très rapide aussi à deux en ligne avec mot de passe.", WIK_DS3_C, "Escalier près du feu", True, DS3_SRC, "ds3_z6_todo_1"),
                    pin(2, "danger", 68, 46, "Boss des bracelets", "Wolnir (âme pyromancie) + pont cassable", "Brise le pont pour descendre au lac optionnel.", WIK_DS3_T, "Bout du pont de bois", True, DS3_SRC, "ds3_z6_todo_1")
                ]
            },
            {
                "id": "f2",
                "label": "Lac incandescent (optionnel)",
                "shapes": [
                    {"t": "rect", "x": 20, "y": 28, "w": 60, "h": 36, "lbl": "Ruines souterraines"}
                ],
                "pins": [
                    pin(1, "danger", 50, 46, "Boss optionnel & tomes", "Old Demon King (âme pyromancie très forte en PvE !)", "Recul à bas PV avant l'explosion finale.", WIK_DS3_T, "Arène en bord de lac", True, DS3_SRC, "ds3_t_b_odk")
                ]
            }
        ]
    },
    "ds3_zone_07": {
        "schematic_note": "Schéma non contractuel (2 niveaux : vallée gelée et cour/tour secrète/farm Preuves).",
        "reference_map_url": "https://darksouls3.wiki.fextralife.com/Irithyll+of+the+Boreal+Valley",
        "floors": [
            {
                "id": "f1",
                "label": "Vallée gelée & Pont",
                "shapes": [
                    {"t": "rect", "x": 12, "y": 32, "w": 24, "h": 28, "lbl": "Pont entrée"},
                    {"t": "rect", "x": 42, "y": 32, "w": 20, "h": 28, "lbl": "Église"},
                    {"t": "rect", "x": 68, "y": 32, "w": 22, "h": 28, "lbl": "Cathédrale"}
                ],
                "pins": [
                    pin(1, "npc", 24, 46, "Marque alliée (anneau !)", "Sirris (Silvercat Ring — aide-la sur le pont)", "Indispensable pour la collection des 107 anneaux.", WIK_DS3_R, "Pont gelé à l'entrée", True, DS3_SRC, "ds3_z7_todo_1"),
                    pin(2, "npc", 52, 46, "Voyageur (geste)", "Anri (geste Quiet Resolve)", "À l'intérieur de l'église du feu.", WIK_DS3_G, "Petite église du milieu", True, DS3_SRC, "ds3_z7_todo_1"),
                    pin(3, "danger", 79, 46, "Boss épées", "Pontiff Sulyvahn (invocations de gestes devant !)", "Parades efficaces en phase 1.", WIK_DS3_T, "Grande cathédrale haute", True, DS3_SRC, "ds3_t_b_pontiff")
                ]
            },
            {
                "id": "f2",
                "label": "Cour, Serments & Farm n°1",
                "shapes": [
                    {"t": "rect", "x": 14, "y": 28, "w": 24, "h": 34, "lbl": "Mur illusoire"},
                    {"t": "rect", "x": 42, "y": 28, "w": 22, "h": 34, "lbl": "Pont invisible"},
                    {"t": "rect", "x": 68, "y": 28, "w": 22, "h": 34, "lbl": "Escalier farm"}
                ],
                "pins": [
                    pin(1, "npc", 26, 45, "Serment 8", "Aldrich Faithful (10 résidus → Great Deep Soul)", "Derrière le mur illusoire + longue échelle.", WIK_DS3_C, "Salle inondée cachée", True, DS3_SRC, "ds3_t_cov_ald"),
                    pin(2, "npc", 53, 45, "Serment 4 (geste requis)", "Blade of the Darkmoon (geste Darkmoon Loyalty)", "Marche droit vers la tour sur le pont invisible !", WIK_DS3_C, "Tour isolée en face du mécanisme", True, DS3_SRC, "ds3_t_cov_dm"),
                    pin(3, "danger", 79, 45, "FARM N°1 + 3e Seigneur", "2 chevaliers d'argent (30 preuves) + Aldrich", "Le farm hors ligne le plus long du platine — maximise la Découverte d'objets.", WIK_DS3_C, "Grand escalier monumental", True, DS3_SRC, "ds3_z7_todo_1")
                ]
            }
        ]
    },
    "ds3_zone_08": {
        "schematic_note": "Schéma non contractuel du donjon et de la capitale profanée.",
        "reference_map_url": "https://darksouls3.wiki.fextralife.com/Profaned+Capital",
        "floors": [
            {
                "id": "f1",
                "label": "Donjon & Capitale",
                "shapes": [
                    {"t": "rect", "x": 12, "y": 28, "w": 26, "h": 34, "lbl": "Tapis / Cellule"},
                    {"t": "rect", "x": 44, "y": 28, "w": 20, "h": 34, "lbl": "Feu geste"},
                    {"t": "rect", "x": 68, "y": 28, "w": 22, "h": 34, "lbl": "Seigneur 2"}
                ],
                "pins": [
                    pin(1, "npc", 25, 45, "Pyromancienne + Tapis secret", "Karla (tomes sombres) & tapis vers zone 11", "Note bien l'emplacement du tapis pour revenir après la zone 9 !", WIK_DS3_T, "Cellules du fond du donjon", True, DS3_SRC, "ds3_z8_todo_1"),
                    pin(2, "item", 54, 45, "Geste & Braise", "Stretch Out + Profaned Coal", "Sur le cadavre près du feu de la capitale.", WIK_DS3_G, "Tour centrale", True, DS3_SRC, "ds3_z8_todo_1"),
                    pin(3, "danger", 79, 45, "2e Seigneur", "Yhorm (arme spéciale près du trône)", "Charge L2 puis frappe R2.", WIK_DS3_T, "Grande salle du trône", True, DS3_SRC, "ds3_t_lord_yhorm")
                ]
            }
        ]
    },
    "ds3_zone_09": {
        "schematic_note": "Schéma non contractuel (2 niveaux : château/jardin et archives/4e Seigneur).",
        "reference_map_url": "https://darksouls3.wiki.fextralife.com/Lothric+Castle",
        "floors": [
            {
                "id": "f1",
                "label": "Château & Jardin",
                "shapes": [
                    {"t": "rect", "x": 14, "y": 30, "w": 30, "h": 32, "lbl": "Jardin roi"},
                    {"t": "rect", "x": 52, "y": 30, "w": 32, "h": 32, "lbl": "Pont & Autel"}
                ],
                "pins": [
                    pin(1, "danger", 29, 46, "Roi caché & geste dragon", "Oceiros (âme sort + geste Path of the Dragon + mur illusoire zone 10)", "Garde un bouclier 100 % physique.", WIK_DS3_G, "Jardin latéral gauche", True, DS3_SRC, "ds3_t_b_oceiros"),
                    pin(2, "item", 68, 46, "Autel solaire (geste)", "Dragonslayer Armour + Praise the Sun + offrandes", "Offre les 30 médailles solaires ici.", WIK_DS3_C, "Salle juste après le pont du boss", True, DS3_SRC, "ds3_z9_todo_1")
                ]
            },
            {
                "id": "f2",
                "label": "Grandes Archives",
                "shapes": [
                    {"t": "rect", "x": 18, "y": 28, "w": 30, "h": 34, "lbl": "Parchemins / Toit"},
                    {"t": "rect", "x": 54, "y": 28, "w": 28, "h": 34, "lbl": "Seigneur 4"}
                ],
                "pins": [
                    pin(1, "item", 33, 45, "Dernier parchemin + anneaux", "Crystal Scroll + anneaux NG/NG+/NG++", "Pense aussi au toit au-dessus de la nef.", WIK_DS3_R, "Étages des bibliothèques", True, DS3_SRC, "ds3_z9_todo_1"),
                    pin(2, "danger", 68, 45, "4e Seigneur", "Twin Princes (vise le dos en phase 2)", "Ouvre ensuite la zone finale.", WIK_DS3_T, "Salle royale haute", True, DS3_SRC, "ds3_t_lord_lothric")
                ]
            }
        ]
    },
    "ds3_zone_10": {
        "schematic_note": "Schéma non contractuel de la zone secrète 1 (indispensable pour fin B et anneau clé).",
        "reference_map_url": "https://darksouls3.wiki.fextralife.com/Untended+Graves",
        "floors": [
            {
                "id": "f1",
                "label": "Sépultures & Hub sombre",
                "shapes": [
                    {"t": "rect", "x": 16, "y": 30, "w": 30, "h": 32, "lbl": "Arène sombre"},
                    {"t": "rect", "x": 52, "y": 30, "w": 32, "h": 32, "lbl": "Sanctuaire sombre"}
                ],
                "pins": [
                    pin(1, "danger", 31, 46, "Boss optionnel (anneau !)", "Champion Gundyr (âme → Prisoner's Chain)", "Très sensible à la parade.", WIK_DS3_T, "Arène sombre miroir de zone 1", True, DS3_SRC, "ds3_z10_pickup_1"),
                    pin(2, "item", 68, 46, "Objet Fin B & anneaux", "Eyes of a Fire Keeper (derrière mur illusoire) + Hornet Ring", "Remets les yeux à la gardienne pour la fin B.", WIK_DS3_T, "Version sombre du hub central", True, DS3_SRC, "ds3_z10_pickup_1")
                ]
            }
        ]
    },
    "ds3_zone_11": {
        "schematic_note": "Schéma non contractuel de la zone secrète 2 (2 boss, cendres titanite & anneau NG++).",
        "reference_map_url": "https://darksouls3.wiki.fextralife.com/Archdragon+Peak",
        "floors": [
            {
                "id": "f1",
                "label": "Montagne secrète",
                "shapes": [
                    {"t": "rect", "x": 12, "y": 30, "w": 22, "h": 32, "lbl": "Wyverne"},
                    {"t": "rect", "x": 40, "y": 30, "w": 22, "h": 32, "lbl": "Cendres"},
                    {"t": "rect", "x": 68, "y": 30, "w": 22, "h": 32, "lbl": "Cloche / Boss 2"}
                ],
                "pins": [
                    pin(1, "danger", 23, 46, "Boss 1 (plongeant)", "Ancient Wyvern (parcours la corniche à gauche)", "Fais une attaque plongeante depuis en haut.", WIK_DS3_T, "Cour d'entrée du sommet", True, DS3_SRC, "ds3_t_b_wyvern"),
                    pin(2, "item", 51, 46, "Cendres matériaux infinis", "Dragon Chaser's Ashes", "Débloque l'achat de titanites chez la marchande du hub.", FEX_DS3, "Terrasse latérale des hauteurs", True, DS3_SRC, "ds3_z11_todo_1"),
                    pin(3, "danger", 79, 46, "Boss 2 + anneau NG++", "Nameless King (âme miracle) + Gold Serpent Ring +2", "Beaucoup plus abordable en NG.", WIK_DS3_R, "Arène nuageuse après la grande cloche", True, DS3_SRC, "ds3_z11_todo_1")
                ]
            }
        ]
    },
    "ds3_zone_12": {
        "schematic_note": "Schéma non contractuel de la zone finale (ne lance PAS le NG+ automatiquement).",
        "reference_map_url": "https://darksouls3.wiki.fextralife.com/Kiln+of+the+First+Flame",
        "floors": [
            {
                "id": "f1",
                "label": "Arène finale (3 fins)",
                "shapes": [
                    {"t": "rect", "x": 20, "y": 28, "w": 60, "h": 36, "lbl": "Arène Finale (Sauvegarde avant !)"}
                ],
                "pins": [
                    pin(1, "fire", 50, 46, "Choix des 3 fins", "A = standard | B = marque invoquée (yeux) | C = 8 marques sombres", "Pense à faire une copie de sauvegarde USB/Cloud avant !", WIK_DS3_T, "Colline du feu final", True, DS3_SRC, "ds3_z12_todo_1")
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
        elif gid == "ds2" and z["id"] in DS2_MAPS:
            maps[z["id"]] = DS2_MAPS[z["id"]]
        elif gid == "ds3" and z["id"] in DS3_MAPS:
            maps[z["id"]] = DS3_MAPS[z["id"]]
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
    "version": "1.2.0",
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
