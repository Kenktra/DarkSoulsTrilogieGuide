use crate::build_advisor::compute_build_advice;
use crate::data_loader::{load_ds1, load_game};
use crate::lore_engine::{build_recap_so_far, is_entry_unlocked_safe, unlocked_glossary};
use crate::models::{BuildInput, UserState};
use crate::planner::compute_progress_and_forecast;
use crate::spoiler::{SpoilerLevel, SpoilerSession, visible_item_title, visible_trophy_title};
use crate::storage::{StateStore, migrate_value};
use std::collections::BTreeSet;

#[test]
fn ds1_data_integrity_and_exact_trophy_counts() {
    let data = load_ds1().expect("DS1 doit se charger et passer toutes les validations");
    assert_eq!(data.trophies.len(), 41);
    assert_eq!(data.trophies.iter().filter(|t| t.grade == "platine").count(), 1);
    assert_eq!(data.trophies.iter().filter(|t| t.grade == "or").count(), 2);
    assert_eq!(data.trophies.iter().filter(|t| t.grade == "argent").count(), 20);
    assert_eq!(data.trophies.iter().filter(|t| t.grade == "bronze").count(), 18);
    assert_eq!(data.zones.len(), 18);
    assert!(data.planning.boss_souls.len() >= 8);
    // Vérifie que DS2 se charge avec exactitude (38 trophées SotFS, 1 P / 2 O / 23 A / 12 B, 20 zones dont 3 DLC)
    let ds2 = load_game("ds2").expect("DS2 doit se charger et passer toutes les validations");
    assert_eq!(ds2.trophies.len(), 38);
    assert_eq!(ds2.trophies.iter().filter(|t| t.grade == "platine").count(), 1);
    assert_eq!(ds2.trophies.iter().filter(|t| t.grade == "or").count(), 2);
    assert_eq!(ds2.trophies.iter().filter(|t| t.grade == "argent").count(), 23);
    assert_eq!(ds2.trophies.iter().filter(|t| t.grade == "bronze").count(), 12);
    assert_eq!(ds2.zones.len(), 20);
    assert_eq!(ds2.zones.iter().filter(|z| z.is_dlc).count(), 3);
    // Vérifie que DS3 se charge avec exactitude (43 trophées, 1 P / 3 O / 13 A / 26 B, 12 zones)
    let ds3 = load_game("ds3").expect("DS3 doit se charger et passer toutes les validations");
    assert_eq!(ds3.trophies.len(), 43);
    assert_eq!(ds3.trophies.iter().filter(|t| t.grade == "platine").count(), 1);
    assert_eq!(ds3.trophies.iter().filter(|t| t.grade == "or").count(), 3);
    assert_eq!(ds3.trophies.iter().filter(|t| t.grade == "argent").count(), 13);
    assert_eq!(ds3.trophies.iter().filter(|t| t.grade == "bronze").count(), 26);
    assert_eq!(ds3.zones.len(), 12);
    // Vérifie qu'un identifiant inconnu renvoie bien une erreur propre
    assert!(load_game("ds99").is_err());
}

#[test]
fn spoiler_engine_hides_by_default_and_auto_unmasks_completed() {
    let data = load_ds1().unwrap();
    let item = &data.zones[0].items[1]; // lié à t_estus
    let trophy = data.trophies.iter().find(|t| t.id == "t_estus").unwrap();
    let mut state = UserState::default();
    let mut session = SpoilerSession::default();

    // Masqué par défaut
    assert_eq!(session.item_level(item, &state), SpoilerLevel::Hidden);
    assert!(!session.is_trophy_revealed(trophy, &state));
    assert!(visible_trophy_title(trophy, false).contains("masqué"));
    assert_eq!(visible_item_title(item, SpoilerLevel::Hidden), item.safe_title);

    // Cycle 0 -> 1 -> 2 -> 3 -> 0
    assert_eq!(session.cycle_item_level(&item.id), SpoilerLevel::Hint);
    assert_eq!(session.cycle_item_level(&item.id), SpoilerLevel::Precise);
    assert_eq!(session.cycle_item_level(&item.id), SpoilerLevel::Full);
    assert_eq!(session.cycle_item_level(&item.id), SpoilerLevel::Hidden);

    // Auto-adaptation quand l'utilisateur obtient le trophée lié
    state.obtained_trophies.insert("t_estus".to_string());
    assert_eq!(session.item_level(item, &state), SpoilerLevel::Precise);
    assert!(session.is_trophy_revealed(trophy, &state));

    // Tout masquer remet à zéro les révélations manuelles
    session.toggle_zone_name("zone_05");
    session.toggle_source("item:z1_alert_1");
    session.hide_all();
    assert!(!session.is_source_revealed("item:z1_alert_1"));
    assert_eq!(
        session.zone_display_name(&data.zones[4], &state),
        "Zone 5"
    );
}

#[test]
fn lore_engine_is_strictly_nonlinear_and_zero_future_spoil() {
    let data = load_ds1().unwrap();
    let mut seen = BTreeSet::new();

    // Rien vu -> aucun texte ni lexique révélé
    assert!(build_recap_so_far(&data.lore, &seen).contains("Aucun moment coché"));
    assert!(unlocked_glossary(&data.lore, &seen).is_empty());

    // Cocher la fin sans avoir coché l'étape précédente -> reste verrouillé anti-spoil
    seen.insert("lore_ending".to_string());
    let ending = data.lore.entries.iter().find(|e| e.id == "lore_ending").unwrap();
    assert!(!is_entry_unlocked_safe(ending, &seen));

    // Cocher l'intro débloque son lexique uniquement
    seen.insert("lore_intro".to_string());
    let intro = data.lore.entries.iter().find(|e| e.id == "lore_intro").unwrap();
    assert!(is_entry_unlocked_safe(intro, &seen));
    assert!(!unlocked_glossary(&data.lore, &seen).is_empty());
}

#[test]
fn storage_atomic_save_migration_import_preview_and_undo() {
    let dir = std::env::temp_dir().join(format!(
        "ds_guide_test_{}",
        std::process::id()
    ));
    let _ = std::fs::remove_dir_all(&dir);
    let mut store = StateStore::in_memory_for_test(&dir);

    store.push_undo_snapshot();
    store.state.obtained_trophies.insert("t_enkindle".to_string());
    store.save().unwrap();
    assert!(store.save_path().exists());

    // Annulation (Undo)
    assert!(store.undo().unwrap());
    assert!(!store.state.obtained_trophies.contains("t_enkindle"));

    // Migration non destructive d'un ancien JSON v0 sans schema_version
    let legacy = serde_json::json!({
        "obtained_trophies": ["t_lordran"],
        "selected_cycle": 2
    });
    let migrated = migrate_value(legacy).unwrap();
    assert_eq!(migrated.schema_version, 1);
    assert!(migrated.obtained_trophies.contains("t_lordran"));
    assert!(migrated.auto_unmask_completed);

    // Export / aperçu import / confirmation
    let raw = store.export_to_json().unwrap();
    let preview = StateStore::preview_import_json(&raw).unwrap();
    assert_eq!(preview.trophies_count, 0);
    store.confirm_import(preview.state).unwrap();

    // Refuse un schéma futur
    let future = serde_json::json!({ "schema_version": 999 });
    assert!(migrate_value(future).is_err());

    let _ = std::fs::remove_dir_all(&dir);
}

#[test]
fn build_advisor_adapts_to_styles_and_separates_solo_vs_online() {
    let data = load_ds1().unwrap();
    let input_solo = BuildInput {
        level: 12,
        vit: 10,
        end: 10,
        online_meta: false,
        ..BuildInput::default()
    };
    let solo_magic = compute_build_advice(&data.builds, &["magic".to_string()], &input_solo, 1);
    assert!(solo_magic.meta_label.contains("SOLO"));
    assert!(solo_magic.recommended_class.contains("Sorcier"));

    let mut input_online = input_solo.clone();
    input_online.online_meta = true;
    let online = compute_build_advice(&data.builds, &["melee".to_string()], &input_online, 1);
    assert!(online.meta_label.contains("EN LIGNE"));
    assert_ne!(solo_magic.guide_id, online.guide_id);
}

#[test]
fn planner_reduces_estimate_with_progress_and_online_mode() {
    let data = load_ds1().unwrap();
    let mut s_offline = UserState::default();
    let p0 = compute_progress_and_forecast(&data, &s_offline);
    assert_eq!(p0.trophies_total, 40);
    assert_eq!(p0.trophies_done, 0);

    s_offline.has_ps_plus = true;
    s_offline.has_coop_help = true;
    let p_coop = compute_progress_and_forecast(&data, &s_offline);
    assert!(p_coop.estimated_hours_max < p0.estimated_hours_max);

    for t in &data.trophies {
        if t.grade != "platine" {
            s_offline.obtained_trophies.insert(t.id.clone());
        }
    }
    let p_done = compute_progress_and_forecast(&data, &s_offline);
    assert_eq!(p_done.estimated_hours_max, 0.0);
    assert_eq!(p_done.percent, 100.0);
}
