use crate::models::{ChecklistItem, TrophyDef, UserState, ZoneDef};
use std::collections::{BTreeMap, BTreeSet};

/// Niveaux de révélation anti-spoil (0 = masqué, 1 = indice vague, 2 = instruction précise, 3 = explication complète).
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord)]
pub enum SpoilerLevel {
    Hidden = 0,
    Hint = 1,
    Precise = 2,
    Full = 3,
}

impl SpoilerLevel {
    pub fn next(self) -> Self {
        match self {
            Self::Hidden => Self::Hint,
            Self::Hint => Self::Precise,
            Self::Precise => Self::Full,
            Self::Full => Self::Hidden,
        }
    }

    pub fn label(self) -> &'static str {
        match self {
            Self::Hidden => "Masqué",
            Self::Hint => "Indice",
            Self::Precise => "Précis",
            Self::Full => "Complet",
        }
    }
}

/// Gère l'état temporaire de révélation (remettable à zéro en un clic via « Tout masquer »).
#[derive(Debug, Default)]
pub struct SpoilerSession {
    item_levels: BTreeMap<String, SpoilerLevel>,
    revealed_trophies: BTreeSet<String>,
    revealed_sources: BTreeSet<String>,
    revealed_builds: BTreeSet<String>,
    revealed_zones: BTreeSet<String>,
    revealed_boss_souls: BTreeSet<String>,
}

impl SpoilerSession {
    pub fn hide_all(&mut self) {
        self.item_levels.clear();
        self.revealed_trophies.clear();
        self.revealed_sources.clear();
        self.revealed_builds.clear();
        self.revealed_zones.clear();
        self.revealed_boss_souls.clear();
    }

    pub fn cycle_item_level(&mut self, item_id: &str) -> SpoilerLevel {
        let cur = self.item_levels.get(item_id).copied().unwrap_or(SpoilerLevel::Hidden);
        let next = cur.next();
        if next == SpoilerLevel::Hidden {
            self.item_levels.remove(item_id);
        } else {
            self.item_levels.insert(item_id.to_string(), next);
        }
        next
    }

    pub fn set_item_level(&mut self, item_id: &str, level: SpoilerLevel) {
        if level == SpoilerLevel::Hidden {
            self.item_levels.remove(item_id);
        } else {
            self.item_levels.insert(item_id.to_string(), level);
        }
    }

    pub fn item_level(&self, item: &ChecklistItem, state: &UserState) -> SpoilerLevel {
        if let Some(level) = self.item_levels.get(&item.id) {
            return *level;
        }
        // Adaptation automatique : si l'utilisateur a obtenu le trophée lié ou coché l'élément
        // ET que l'option auto_unmask_completed est active, on l'affiche clairement.
        if state.auto_unmask_completed {
            if state.checked_items.contains(&item.id) {
                return SpoilerLevel::Precise;
            }
            if let Some(tid) = &item.related_trophy_id
                && state.obtained_trophies.contains(tid)
            {
                return SpoilerLevel::Precise;
            }
        }
        SpoilerLevel::Hidden
    }

    pub fn toggle_trophy(&mut self, trophy_id: &str) -> bool {
        if self.revealed_trophies.remove(trophy_id) {
            false
        } else {
            self.revealed_trophies.insert(trophy_id.to_string());
            true
        }
    }

    pub fn is_trophy_revealed(&self, trophy: &TrophyDef, state: &UserState) -> bool {
        if self.revealed_trophies.contains(&trophy.id) {
            return true;
        }
        state.auto_unmask_completed && state.obtained_trophies.contains(&trophy.id)
    }

    pub fn toggle_source(&mut self, key: &str) -> bool {
        if self.revealed_sources.remove(key) {
            false
        } else {
            self.revealed_sources.insert(key.to_string());
            true
        }
    }

    pub fn is_source_revealed(&self, key: &str) -> bool {
        self.revealed_sources.contains(key)
    }

    pub fn toggle_build(&mut self, key: &str) -> bool {
        if self.revealed_builds.remove(key) {
            false
        } else {
            self.revealed_builds.insert(key.to_string());
            true
        }
    }

    pub fn is_build_revealed(&self, key: &str) -> bool {
        self.revealed_builds.contains(key)
    }

    pub fn toggle_zone_name(&mut self, zone_id: &str) -> bool {
        if self.revealed_zones.remove(zone_id) {
            false
        } else {
            self.revealed_zones.insert(zone_id.to_string());
            true
        }
    }

    pub fn zone_display_name(&self, zone: &ZoneDef, state: &UserState) -> String {
        let unlocked = self.revealed_zones.contains(&zone.id)
            || (state.auto_unmask_completed && state.visited_zones.contains(&zone.id));
        if unlocked {
            format!("{} — {}", zone.safe_label, zone.real_name)
        } else {
            zone.safe_label.clone()
        }
    }

    pub fn toggle_boss_soul(&mut self, id: &str) -> bool {
        if self.revealed_boss_souls.remove(id) {
            false
        } else {
            self.revealed_boss_souls.insert(id.to_string());
            true
        }
    }

    pub fn is_boss_soul_revealed(&self, id: &str) -> bool {
        self.revealed_boss_souls.contains(id)
    }
}

/// Formate le titre visible d'une ligne selon le niveau anti-spoil courant.
pub fn visible_item_title(item: &ChecklistItem, level: SpoilerLevel) -> String {
    match level {
        SpoilerLevel::Hidden | SpoilerLevel::Hint => item.safe_title.clone(),
        SpoilerLevel::Precise | SpoilerLevel::Full => {
            if item.safe_title == item.real_title {
                item.safe_title.clone()
            } else {
                format!("{} ({})", item.safe_title, item.real_title)
            }
        }
    }
}

/// Formate le texte « Comment faire » selon le niveau anti-spoil.
pub fn visible_item_howto(item: &ChecklistItem, level: SpoilerLevel) -> String {
    match level {
        SpoilerLevel::Hidden => {
            "Masqué pour éviter tout spoil. Touche « Comment faire » pour voir un indice vague (niveau 1).".to_string()
        }
        SpoilerLevel::Hint => format!("[Indice vague] {}", item.hint),
        SpoilerLevel::Precise => format!("[Instruction précise] {}", item.instruction),
        SpoilerLevel::Full => {
            let mut s = format!("[Explication complète] {}\n\n{}", item.instruction, item.full_explanation);
            if !item.image_info.is_empty() {
                s.push_str(&format!("\n\nImage / média : {}", item.image_info));
            }
            s
        }
    }
}

/// Retourne une description anti-spoil d'un trophée.
pub fn visible_trophy_title(trophy: &TrophyDef, revealed: bool) -> String {
    if revealed {
        let verified_tag = if trophy.name_fr_verified {
            ""
        } else {
            " [nom FR non vérifié PSN]"
        };
        format!("{} ({}){}", trophy.name_fr, trophy.name_en, verified_tag)
    } else {
        format!("{} [masqué — toucher pour révéler]", trophy.safe_label)
    }
}
