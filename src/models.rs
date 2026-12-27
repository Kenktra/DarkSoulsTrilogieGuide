use serde::{Deserialize, Serialize};
use std::collections::BTreeSet;

pub const CURRENT_SCHEMA_VERSION: u32 = 1;

#[derive(Debug, Clone, Serialize, Deserialize, PartialEq, Eq)]
pub struct SourceRef {
    pub label: String,
    pub url: String,
    /// "verifie" (au moins 2 sources concordantes), "non_verifie", "divergence"
    pub status: String,
    #[serde(default)]
    pub note: String,
}

#[derive(Debug, Clone, Serialize, Deserialize, PartialEq, Eq)]
pub struct GameMeta {
    pub id: String,
    pub title: String,
    pub edition: String,
    pub platforms: Vec<String>,
    pub total_trophies: usize,
    pub platinum_count: usize,
    pub gold_count: usize,
    pub silver_count: usize,
    pub bronze_count: usize,
    pub online_required: bool,
    pub dlc_required_for_platinum: bool,
    pub min_playthroughs: String,
    pub french_names_note: String,
    pub sources: Vec<SourceRef>,
    pub non_verified_points: Vec<String>,
    pub contradictions: Vec<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct TrophyDef {
    pub id: String,
    pub name_fr: String,
    pub name_en: String,
    pub name_fr_verified: bool,
    pub grade: String,
    pub category: String,
    pub safe_label: String,
    pub description_safe: String,
    pub description_full: String,
    pub missable: bool,
    pub online_required: bool,
    pub cycle_min: u8,
    pub how_to_hint: String,
    pub how_to_precise: String,
    pub how_to_full: String,
    pub spoiler_tags: Vec<String>,
    pub sources: Vec<SourceRef>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ChecklistItem {
    pub id: String,
    /// "alert" | "todo" | "pickup" | "npc" | "tip" | "build"
    pub section: String,
    pub safe_title: String,
    pub real_title: String,
    pub hint: String,
    pub instruction: String,
    pub full_explanation: String,
    #[serde(default)]
    pub image_info: String,
    pub missable: bool,
    pub persists_ng_plus: bool,
    pub cycles: Vec<u8>,
    #[serde(default)]
    pub related_trophy_id: Option<String>,
    #[serde(default)]
    pub spoiler_tags: Vec<String>,
    pub verified: bool,
    pub sources: Vec<SourceRef>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ZoneDef {
    pub id: String,
    pub order: usize,
    pub safe_label: String,
    pub real_name: String,
    pub optional: bool,
    pub is_dlc: bool,
    pub required_for_platinum: bool,
    pub items: Vec<ChecklistItem>,
    pub sources: Vec<SourceRef>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ClassStats {
    pub name_fr: String,
    pub name_en: String,
    pub level: u16,
    pub vit: u16,
    pub att: u16,
    pub end: u16,
    pub str_stat: u16,
    pub dex: u16,
    pub res: u16,
    pub int_stat: u16,
    pub fai: u16,
    pub best_for_styles: Vec<String>,
    pub why_recommended: String,
    pub sources: Vec<SourceRef>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct GiftDef {
    pub id: String,
    pub name_fr: String,
    pub name_en: String,
    pub safe_summary: String,
    pub full_summary: String,
    pub recommended_for_platinum: bool,
    pub caution: String,
    pub sources: Vec<SourceRef>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct StatTarget {
    pub stat: String,
    pub target: u16,
    pub reason: String,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct BuildTier {
    /// "debut" | "milieu" | "fin" | "ng_plus"
    pub stage: String,
    pub stage_label: String,
    pub level_range: String,
    pub priorities: Vec<StatTarget>,
    pub upgrade_priority: String,
    pub gear_safe: String,
    pub gear_spoiler: String,
    pub sources: Vec<SourceRef>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct StyleBuildGuide {
    pub id: String,
    pub style_tags: Vec<String>,
    pub label: String,
    pub game_version: String,
    pub meta_mode: String, // "solo" | "online"
    pub summary_safe: String,
    pub recommended_class: String,
    pub recommended_gift: String,
    pub tiers: Vec<BuildTier>,
    pub alternatives: Vec<String>,
    pub source_divergences: Vec<String>,
    pub sources: Vec<SourceRef>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct BuildsData {
    pub game_version: String,
    pub classes: Vec<ClassStats>,
    pub gifts: Vec<GiftDef>,
    pub guides: Vec<StyleBuildGuide>,
    pub upgrade_rules: Vec<UpgradeRule>,
    pub general_sources: Vec<SourceRef>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct UpgradeRule {
    pub id: String,
    pub safe_title: String,
    pub real_title: String,
    pub trophy_id: String,
    pub path_summary: String,
    pub material_warning: String,
    pub verified: bool,
    pub sources: Vec<SourceRef>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct BossSoulUse {
    pub cycle: u8,
    pub reward_safe: String,
    pub reward_spoiler: String,
    pub base_weapon_required: String,
    pub trophy_id: String,
    pub note: String,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct BossSoulPlan {
    pub id: String,
    pub safe_label: String,
    pub real_name: String,
    pub copies_needed: usize,
    pub uses: Vec<BossSoulUse>,
    pub sources: Vec<SourceRef>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct SaveBackupMethod {
    pub id: String,
    pub console: String,
    pub method: String,
    pub requires_ps_plus: bool,
    pub steps: Vec<String>,
    pub limits: String,
    pub sources: Vec<SourceRef>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct RoadmapStep {
    pub id: String,
    pub title: String,
    pub cycle: u8,
    pub detail_safe: String,
    pub estimated_hours_solo: f32,
    pub estimated_hours_coop: f32,
    pub notes_ps_plus: String,
    pub notes_backup: String,
    pub sources: Vec<SourceRef>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct PlanningData {
    pub base_estimate_hours_min: f32,
    pub base_estimate_hours_max: f32,
    pub estimate_explanation: String,
    pub estimate_sources: Vec<SourceRef>,
    pub roadmap_steps: Vec<RoadmapStep>,
    pub boss_souls: Vec<BossSoulPlan>,
    pub ng_plus_kept: Vec<String>,
    pub ng_plus_lost: Vec<String>,
    pub pre_ng_plus_checklist: Vec<ChecklistItem>,
    pub save_backup_methods: Vec<SaveBackupMethod>,
    pub backup_reminders: Vec<ChecklistItem>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct GlossaryTerm {
    pub id: String,
    pub term: String,
    pub definition: String,
    pub unlock_by_lore_ids: Vec<String>,
    pub certainty: String, // "fait" | "deduction" | "theorie"
    pub sources: Vec<SourceRef>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct LoreEntry {
    pub id: String,
    pub order: usize,
    pub safe_label: String,
    pub real_title: String,
    /// Dépendances strictes pour éviter tout spoil si l'ordre change
    pub requires_seen_ids: Vec<String>,
    pub brief: String,
    pub detail: String,
    pub facts: Vec<String>,
    pub deductions: Vec<String>,
    pub theories: Vec<String>,
    pub verified: bool,
    pub sources: Vec<SourceRef>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct LoreData {
    pub entries: Vec<LoreEntry>,
    pub glossary: Vec<GlossaryTerm>,
    pub general_note: String,
}

#[derive(Debug, Clone)]
pub struct GameData {
    pub meta: GameMeta,
    pub trophies: Vec<TrophyDef>,
    pub zones: Vec<ZoneDef>,
    pub builds: BuildsData,
    pub planning: PlanningData,
    pub lore: LoreData,
}

#[derive(Debug, Clone, Serialize, Deserialize, PartialEq, Eq)]
#[serde(default)]
pub struct BuildInput {
    pub level: u16,
    pub vit: u16,
    pub att: u16,
    pub end: u16,
    pub str_stat: u16,
    pub dex: u16,
    pub res: u16,
    pub int_stat: u16,
    pub fai: u16,
    pub current_weapon: String,
    pub current_armor: String,
    pub current_rings: String,
    /// false = méta solo (histoire), true = méta en ligne
    pub online_meta: bool,
}

impl Default for BuildInput {
    fn default() -> Self {
        Self {
            level: 10,
            vit: 12,
            att: 10,
            end: 12,
            str_stat: 12,
            dex: 12,
            res: 10,
            int_stat: 10,
            fai: 10,
            current_weapon: String::new(),
            current_armor: String::new(),
            current_rings: String::new(),
            online_meta: false,
        }
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(default)]
pub struct UserState {
    pub schema_version: u32,
    pub console: String, // "PS5" | "PS4"
    pub has_ps_plus: bool,
    pub has_coop_help: bool,
    pub preferred_styles: Vec<String>,
    pub auto_unmask_completed: bool,
    pub selected_game: String,
    pub selected_cycle: u8,
    pub selected_zone_id: String,
    pub filter_missable_only: bool,
    pub filter_remaining_only: bool,
    pub last_screen: String,
    pub hours_played: f32,
    pub visited_zones: BTreeSet<String>,
    pub checked_items: BTreeSet<String>,
    pub obtained_trophies: BTreeSet<String>,
    pub seen_lore_ids: BTreeSet<String>,
    pub ng_checklist_checked: BTreeSet<String>,
    pub build_input: BuildInput,
}

impl Default for UserState {
    fn default() -> Self {
        Self {
            schema_version: CURRENT_SCHEMA_VERSION,
            console: "PS5".to_string(),
            has_ps_plus: false,
            has_coop_help: false,
            preferred_styles: vec!["melee".to_string(), "shield".to_string()],
            auto_unmask_completed: true,
            selected_game: "ds1".to_string(),
            selected_cycle: 1,
            selected_zone_id: "zone_01".to_string(),
            filter_missable_only: false,
            filter_remaining_only: false,
            last_screen: "guide".to_string(),
            hours_played: 0.0,
            visited_zones: BTreeSet::new(),
            checked_items: BTreeSet::new(),
            obtained_trophies: BTreeSet::new(),
            seen_lore_ids: BTreeSet::new(),
            ng_checklist_checked: BTreeSet::new(),
            build_input: BuildInput::default(),
        }
    }
}
