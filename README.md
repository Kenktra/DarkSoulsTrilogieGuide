# Dark Souls Trilogie Guide (PS4 / PS5)

Application **Rust + Slint** ultra-légère, **100 % hors ligne**, **sans pub ni traçage**, et **zéro spoil par défaut** pour suivre le platine, les builds, les prévisions et l'histoire de la trilogie *Dark Souls* (pack *Dark Souls Trilogy* sur PS4/PS5).

> **État actuel (jalon 2)** : **Dark Souls Remastered (41 trophées)** et **Dark Souls II: Scholar of the First Sin (38 trophées, 3 DLC obligatoires inclus)** sont intégrés en entier. **Dark Souls III** sera ajouté après ta validation de DS1/DS2 et le test d'installation sur téléphone Samsung Android.

## Ce que fait l'application

- **Guide par zone & cycle (NG / NG+ / NG++)** dans l'ordre exact :
  1. Alertes (ratables & points de non-retour)
  2. À faire avant de partir
  3. À ramasser (armes, sorts, matériaux, serments)
  4. PNJ à voir & ce qu'il ne faut pas faire
  5. Astuces (combat, exploration, farm, gain de temps)
  6. Conseil build pour ce moment du jeu
- **Anti-spoil intelligent 3 niveaux** (Indice → Précis → Complet) + **adaptation automatique** quand tu coches un trophée ou une zone visitée + bouton permanent **Tout masquer** + avertissement avant ouverture d'un lien source.
- **Trophées** : progression globale, pourcentage, filtre *Ratables*, enregistrement rapide des trophées déjà obtenus.
- **Build & Méta** : préférences cochables (corps à corps, bouclier, magie, distance), saisie niveau/stats/arme, conseil des prochains points, séparation **Méta Solo** / **Méta En ligne**, alternatives et divergences signalées.
- **Prévisions & NG+** : temps restant estimé avec calcul expliqué, feuille de route adaptée **PS Plus** / **aide en ligne**, ressources de boss à usage unique par cycle, checklist pré-NG+, méthodes et limites des copies de sauvegarde **PS4 / PS5**.
- **Histoire & Lore progressif** : coche « Je l'ai vu », zéro spoil futur, modes *En bref* / *En détail*, séparation **Faits / Déductions / Théories**, lexique progressif, *L'histoire jusqu'ici*.
- **Confort** : thème sombre fort contraste (mode Samsung AMOLED — C2), navigation pile Retour (Android & `Échap`), annulation (`Annuler` / `Ctrl+Z`), raccourci `M` (Tout masquer — C1), sauvegarde locale atomique + export/import JSON avec confirmation avant écrasement.

## Architecture technique

- **Logique métier, anti-spoil, stockage, build, lore** : 100 % **Rust** (`src/`).
- **Interface** : **Slint** (`ui/*.slint`, compilé en natif GPU/logiciel — **aucun WebView**).
- **Données** : strictement séparées du code dans `data/ds1/*.json` (et embarquées à la compilation pour fonctionner 100 % hors ligne).
- **Partie non-Rust** : fichiers déclaratifs `.slint` + fine couche Android (`NativeActivity`) générée lors du packaging APK.
- **Licence UI** : Slint (`LicenseRef-Slint-Royalty-free-2.0` — compatible projet privé avec attribution).

## Installation

### PC (Windows 11 — version portable)
1. Télécharge `DarkSoulsTrilogieGuide-Windows11-portable.exe` (onglet *Actions* ou future *Release*).
2. Double-clique dessus — aucune installation, aucun serveur, aucune commande.
3. Ta progression est stockée dans `%APPDATA%\Kenktra\DarkSoulsTrilogieGuide\` (remplacer le `.exe` par une nouvelle version ne l'efface jamais).

### Téléphone Android (Samsung / arm64-v8a)
1. Télécharge le fichier `.apk` depuis GitHub.
2. Ouvre-le sur ton téléphone Samsung. Si Android te le demande, autorise l'installation depuis cette source (*Paramètres → Applications → Installer des applis inconnues*).
3. Touche **Installer** : l'appli a son icône dédiée, s'ouvre en plein écran et fonctionne hors ligne.
4. Une mise à jour installée par-dessus conserve ta progression locale.

### Transférer ta progression Téléphone ↔ PC
Ouvre l'onglet **Profil** → **Exporter JSON**, copie le texte, puis colle-le sur l'autre appareil → **Vérifier import** → lis le résumé → confirme le remplacement (une copie de secours locale est conservée automatiquement).

## Compiler en local (optionnel)

```powershell
cargo test
cargo build --release --bin dark-souls-trilogie-guide
```

## Sources principales & transparence

- `https://darksouls.wikidot.com/trophies` — liste complète des 41 trophées PS avec rareté exacte (1 Platine, 2 Or, 20 Argent, 18 Bronze).
- `https://darksouls.wiki.fextralife.com/Trophy+and+Achievement+Guide` — recoupement complet trophées et guides.
- `https://darksouls.wikidot.com/rare-weapons`, `sorceries`, `miracles`, `pyromancies`, `covenants`, `classes`, `gifts`, `new-game-plus`, `story`.
- `https://darksouls.wiki.fextralife.com/Game+Progress+Route`, `Knight's Honor`, `Boss Soul Weapons`.
- PlayStation Support — sauvegardes PS4/PS5 (USB & Cloud PS Plus).
- *Transparence* : `psnprofiles.com`, `psthc.fr` et `exophase.com` retournent HTTP 403 aux lectures automatisées ; les intitulés français exacts PSN non confirmés directement sont explicitement marqués « non vérifié » dans l'application.
