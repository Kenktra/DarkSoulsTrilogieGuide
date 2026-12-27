use crate::models::{CURRENT_SCHEMA_VERSION, UserState};
use std::fs;
use std::path::{Path, PathBuf};

const SAVE_FILE_NAME: &str = "progression.json";
const BACKUP_FILE_NAME: &str = "progression.backup.json";
const MAX_UNDO_HISTORY: usize = 30;

pub struct ImportPreview {
    pub state: UserState,
    pub trophies_count: usize,
    pub checked_items_count: usize,
    pub visited_zones_count: usize,
    pub seen_lore_count: usize,
    pub summary: String,
}

pub struct StateStore {
    pub state: UserState,
    save_path: PathBuf,
    backup_path: PathBuf,
    undo_stack: Vec<UserState>,
}

impl StateStore {
    pub fn new(data_dir: &Path) -> Self {
        let save_path = data_dir.join(SAVE_FILE_NAME);
        let backup_path = data_dir.join(BACKUP_FILE_NAME);
        let state = load_and_migrate(&save_path).unwrap_or_default();
        Self {
            state,
            save_path,
            backup_path,
            undo_stack: Vec::new(),
        }
    }

    #[cfg(test)]
    pub fn in_memory_for_test(dir: &Path) -> Self {
        Self::new(dir)
    }

    pub fn push_undo_snapshot(&mut self) {
        if self.undo_stack.len() >= MAX_UNDO_HISTORY {
            self.undo_stack.remove(0);
        }
        self.undo_stack.push(self.state.clone());
    }

    pub fn can_undo(&self) -> bool {
        !self.undo_stack.is_empty()
    }

    pub fn undo(&mut self) -> Result<bool, String> {
        if let Some(prev) = self.undo_stack.pop() {
            self.state = prev;
            self.save()?;
            Ok(true)
        } else {
            Ok(false)
        }
    }

    pub fn save(&self) -> Result<(), String> {
        atomic_write_json(&self.save_path, &self.state)
    }

    pub fn export_to_json(&self) -> Result<String, String> {
        serde_json::to_string_pretty(&self.state)
            .map_err(|e| format!("Échec export JSON : {e}"))
    }

    pub fn export_to_file(&self, target: &Path) -> Result<(), String> {
        let json = self.export_to_json()?;
        if let Some(parent) = target.parent() {
            fs::create_dir_all(parent)
                .map_err(|e| format!("Impossible de créer le dossier d'export : {e}"))?;
        }
        let tmp = target.with_extension("json.tmp");
        fs::write(&tmp, json).map_err(|e| format!("Erreur d'écriture export : {e}"))?;
        fs::rename(&tmp, target).map_err(|e| format!("Erreur finalisation export : {e}"))?;
        Ok(())
    }

    /// Analyse et valide une sauvegarde importée SANS écraser la progression actuelle.
    pub fn preview_import_json(raw: &str) -> Result<ImportPreview, String> {
        let value: serde_json::Value = serde_json::from_str(raw)
            .map_err(|e| format!("Fichier de sauvegarde JSON invalide : {e}"))?;
        let migrated = migrate_value(value)?;
        let trophies_count = migrated.obtained_trophies.len();
        let checked_items_count = migrated.checked_items.len();
        let visited_zones_count = migrated.visited_zones.len();
        let seen_lore_count = migrated.seen_lore_ids.len();
        let summary = format!(
            "Sauvegarde valide (schéma v{}) : {} trophée(s), {} case(s) cochée(s), {} zone(s) visitée(s), {} événement(s) d'histoire vus. Console : {}, Cycle : NG{}",
            migrated.schema_version,
            trophies_count,
            checked_items_count,
            visited_zones_count,
            seen_lore_count,
            migrated.console,
            match migrated.selected_cycle {
                1 => "",
                2 => "+",
                _ => "++",
            }
        );
        Ok(ImportPreview {
            state: migrated,
            trophies_count,
            checked_items_count,
            visited_zones_count,
            seen_lore_count,
            summary,
        })
    }

    /// Applique un import APRÈS confirmation explicite de l'utilisateur,
    /// en sauvegardant automatiquement une copie de secours de l'état précédent.
    pub fn confirm_import(&mut self, imported: UserState) -> Result<(), String> {
        let _ = atomic_write_json(&self.backup_path, &self.state);
        self.push_undo_snapshot();
        self.state = imported;
        self.state.schema_version = CURRENT_SCHEMA_VERSION;
        self.save()
    }

    pub fn save_path(&self) -> &Path {
        &self.save_path
    }
}

fn load_and_migrate(path: &Path) -> Result<UserState, String> {
    if !path.exists() {
        return Ok(UserState::default());
    }
    let raw = fs::read_to_string(path).map_err(|e| format!("Lecture sauvegarde : {e}"))?;
    let value: serde_json::Value =
        serde_json::from_str(&raw).map_err(|e| format!("JSON corrompu : {e}"))?;
    migrate_value(value)
}

/// Migre de manière non destructive tout ancien schéma vers `CURRENT_SCHEMA_VERSION`.
pub fn migrate_value(mut value: serde_json::Value) -> Result<UserState, String> {
    let version = value
        .get("schema_version")
        .and_then(|v| v.as_u64())
        .unwrap_or(0) as u32;

    if version > CURRENT_SCHEMA_VERSION {
        return Err(format!(
            "Cette sauvegarde provient d'une version plus récente (schéma v{version} > v{CURRENT_SCHEMA_VERSION}). Mets à jour l'application sans effacer le fichier."
        ));
    }

    if let Some(obj) = value.as_object_mut() {
        // Assure la présence des champs ajoutés lors de mises à jour futures
        obj.entry("schema_version".to_string())
            .or_insert_with(|| serde_json::json!(CURRENT_SCHEMA_VERSION));
        obj.entry("auto_unmask_completed".to_string())
            .or_insert_with(|| serde_json::json!(true));
        obj.entry("console".to_string())
            .or_insert_with(|| serde_json::json!("PS5"));
        obj.entry("preferred_styles".to_string())
            .or_insert_with(|| serde_json::json!(["melee", "shield"]));
        obj.insert(
            "schema_version".to_string(),
            serde_json::json!(CURRENT_SCHEMA_VERSION),
        );
    }

    let mut state: UserState =
        serde_json::from_value(value).map_err(|e| format!("Conversion schéma invalide : {e}"))?;
    state.schema_version = CURRENT_SCHEMA_VERSION;
    if state.selected_cycle == 0 || state.selected_cycle > 3 {
        state.selected_cycle = 1;
    }
    Ok(state)
}

fn atomic_write_json(path: &Path, state: &UserState) -> Result<(), String> {
    if let Some(parent) = path.parent() {
        fs::create_dir_all(parent)
            .map_err(|e| format!("Impossible de créer le dossier de sauvegarde : {e}"))?;
    }
    let json = serde_json::to_string_pretty(state)
        .map_err(|e| format!("Sérialisation JSON : {e}"))?;
    let tmp = path.with_extension("json.tmp");
    fs::write(&tmp, json).map_err(|e| format!("Écriture temporaire : {e}"))?;
    // Sur Windows, fs::rename échoue parfois si la cible existe : suppression sécurisée après réussite tmp
    if path.exists() {
        let _ = fs::remove_file(path);
    }
    fs::rename(&tmp, path).map_err(|e| format!("Remplacement atomique : {e}"))?;
    Ok(())
}
