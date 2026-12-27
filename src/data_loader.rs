use crate::models::{BuildsData, GameData, GameMeta, LoreData, PlanningData, TrophyDef};

// Données strictement séparées du code dans data/ds1/*.json,
// intégrées à la compilation pour un fonctionnement 100 % hors ligne sans serveur.
const DS1_META_JSON: &str = include_str!("../data/ds1/meta.json");
const DS1_TROPHIES_JSON: &str = include_str!("../data/ds1/trophies.json");
const DS1_ZONES_JSON: &str = include_str!("../data/ds1/zones.json");
const DS1_BUILDS_JSON: &str = include_str!("../data/ds1/builds.json");
const DS1_PLANNING_JSON: &str = include_str!("../data/ds1/planning.json");
const DS1_LORE_JSON: &str = include_str!("../data/ds1/lore.json");

const DS2_META_JSON: &str = include_str!("../data/ds2/meta.json");
const DS2_TROPHIES_JSON: &str = include_str!("../data/ds2/trophies.json");
const DS2_ZONES_JSON: &str = include_str!("../data/ds2/zones.json");
const DS2_BUILDS_JSON: &str = include_str!("../data/ds2/builds.json");
const DS2_PLANNING_JSON: &str = include_str!("../data/ds2/planning.json");
const DS2_LORE_JSON: &str = include_str!("../data/ds2/lore.json");

const DS3_META_JSON: &str = include_str!("../data/ds3/meta.json");
const DS3_TROPHIES_JSON: &str = include_str!("../data/ds3/trophies.json");
const DS3_ZONES_JSON: &str = include_str!("../data/ds3/zones.json");
const DS3_BUILDS_JSON: &str = include_str!("../data/ds3/builds.json");
const DS3_PLANNING_JSON: &str = include_str!("../data/ds3/planning.json");
const DS3_LORE_JSON: &str = include_str!("../data/ds3/lore.json");

#[derive(serde::Deserialize)]
struct TrophiesWrapper {
    trophies: Vec<TrophyDef>,
}

#[derive(serde::Deserialize)]
struct ZonesWrapper {
    zones: Vec<crate::models::ZoneDef>,
}

pub fn load_game(game_id: &str) -> Result<GameData, String> {
    match game_id {
        "ds1" => load_ds1(),
        "ds2" => load_ds2(),
        "ds3" => load_ds3(),
        other => Err(format!("Jeu inconnu : {other}")),
    }
}

pub fn load_ds2() -> Result<GameData, String> {
    let meta: GameMeta =
        serde_json::from_str(DS2_META_JSON).map_err(|e| format!("Erreur meta.json DS2 : {e}"))?;
    let trophies: TrophiesWrapper = serde_json::from_str(DS2_TROPHIES_JSON)
        .map_err(|e| format!("Erreur trophies.json DS2 : {e}"))?;
    let zones: ZonesWrapper =
        serde_json::from_str(DS2_ZONES_JSON).map_err(|e| format!("Erreur zones.json DS2 : {e}"))?;
    let builds: BuildsData = serde_json::from_str(DS2_BUILDS_JSON)
        .map_err(|e| format!("Erreur builds.json DS2 : {e}"))?;
    let planning: PlanningData = serde_json::from_str(DS2_PLANNING_JSON)
        .map_err(|e| format!("Erreur planning.json DS2 : {e}"))?;
    let lore: LoreData =
        serde_json::from_str(DS2_LORE_JSON).map_err(|e| format!("Erreur lore.json DS2 : {e}"))?;

    let data = GameData {
        meta,
        trophies: trophies.trophies,
        zones: zones.zones,
        builds,
        planning,
        lore,
    };
    validate_game_data(&data)?;
    Ok(data)
}

pub fn load_ds1() -> Result<GameData, String> {
    let meta: GameMeta =
        serde_json::from_str(DS1_META_JSON).map_err(|e| format!("Erreur meta.json DS1 : {e}"))?;
    let trophies: TrophiesWrapper = serde_json::from_str(DS1_TROPHIES_JSON)
        .map_err(|e| format!("Erreur trophies.json DS1 : {e}"))?;
    let zones: ZonesWrapper =
        serde_json::from_str(DS1_ZONES_JSON).map_err(|e| format!("Erreur zones.json DS1 : {e}"))?;
    let builds: BuildsData = serde_json::from_str(DS1_BUILDS_JSON)
        .map_err(|e| format!("Erreur builds.json DS1 : {e}"))?;
    let planning: PlanningData = serde_json::from_str(DS1_PLANNING_JSON)
        .map_err(|e| format!("Erreur planning.json DS1 : {e}"))?;
    let lore: LoreData =
        serde_json::from_str(DS1_LORE_JSON).map_err(|e| format!("Erreur lore.json DS1 : {e}"))?;

    let data = GameData {
        meta,
        trophies: trophies.trophies,
        zones: zones.zones,
        builds,
        planning,
        lore,
    };
    validate_game_data(&data)?;
    Ok(data)
}

pub fn load_ds3() -> Result<GameData, String> {
    let meta: GameMeta =
        serde_json::from_str(DS3_META_JSON).map_err(|e| format!("Erreur meta.json DS3 : {e}"))?;
    let trophies: TrophiesWrapper = serde_json::from_str(DS3_TROPHIES_JSON)
        .map_err(|e| format!("Erreur trophies.json DS3 : {e}"))?;
    let zones: ZonesWrapper =
        serde_json::from_str(DS3_ZONES_JSON).map_err(|e| format!("Erreur zones.json DS3 : {e}"))?;
    let builds: BuildsData = serde_json::from_str(DS3_BUILDS_JSON)
        .map_err(|e| format!("Erreur builds.json DS3 : {e}"))?;
    let planning: PlanningData = serde_json::from_str(DS3_PLANNING_JSON)
        .map_err(|e| format!("Erreur planning.json DS3 : {e}"))?;
    let lore: LoreData =
        serde_json::from_str(DS3_LORE_JSON).map_err(|e| format!("Erreur lore.json DS3 : {e}"))?;

    let data = GameData {
        meta,
        trophies: trophies.trophies,
        zones: zones.zones,
        builds,
        planning,
        lore,
    };
    validate_game_data(&data)?;
    Ok(data)
}

pub fn validate_game_data(data: &GameData) -> Result<(), String> {
    if data.trophies.len() != data.meta.total_trophies {
        return Err(format!(
            "Incohérence trophées {} : {} présents vs {} déclarés",
            data.meta.id,
            data.trophies.len(),
            data.meta.total_trophies
        ));
    }
    let plat = data.trophies.iter().filter(|t| t.grade == "platine").count();
    let gold = data.trophies.iter().filter(|t| t.grade == "or").count();
    let silver = data.trophies.iter().filter(|t| t.grade == "argent").count();
    let bronze = data.trophies.iter().filter(|t| t.grade == "bronze").count();
    if plat != data.meta.platinum_count
        || gold != data.meta.gold_count
        || silver != data.meta.silver_count
        || bronze != data.meta.bronze_count
    {
        return Err(format!(
            "Répartition trophées invalide : P={plat}/O={gold}/A={silver}/B={bronze}"
        ));
    }
    for t in &data.trophies {
        if t.sources.is_empty() {
            return Err(format!("Trophée sans source : {}", t.id));
        }
        for s in &t.sources {
            if s.url.trim().is_empty() || !s.url.starts_with("https://") {
                return Err(format!("URL source invalide pour trophée {}", t.id));
            }
        }
    }
    for z in &data.zones {
        if z.sources.is_empty() {
            return Err(format!("Zone sans source : {}", z.id));
        }
        for item in &z.items {
            if item.sources.is_empty() {
                return Err(format!("Élément sans source : {}", item.id));
            }
            for s in &item.sources {
                if s.url.trim().is_empty() || !s.url.starts_with("https://") {
                    return Err(format!("URL source invalide pour {}", item.id));
                }
            }
        }
    }
    for entry in &data.lore.entries {
        if entry.sources.is_empty() {
            return Err(format!("Entrée lore sans source : {}", entry.id));
        }
    }
    for bs in &data.planning.boss_souls {
        if bs.sources.is_empty() {
            return Err(format!("Ressource boss sans source : {}", bs.id));
        }
    }
    Ok(())
}
