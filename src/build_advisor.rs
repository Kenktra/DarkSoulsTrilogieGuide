use crate::models::{BuildInput, BuildsData, ClassStats, StyleBuildGuide};

#[derive(Debug, Clone)]
pub struct NextStatSuggestion {
    pub stat_label: String,
    pub current: u16,
    pub target: u16,
    pub reason: String,
}

#[derive(Debug, Clone)]
pub struct BuildAdvice {
    pub game_version: String,
    pub meta_label: String,
    pub guide_id: String,
    pub guide_label: String,
    pub summary_safe: String,
    pub recommended_class: String,
    pub recommended_class_reason: String,
    pub recommended_gift: String,
    pub recommended_gift_caution: String,
    pub next_points: Vec<NextStatSuggestion>,
    pub upgrade_priority_now: String,
    pub gear_safe_now: String,
    pub gear_spoiler_now: String,
    pub alternatives: Vec<String>,
    pub divergences: Vec<String>,
}

/// Sélectionne le guide et calcule les prochains points de stats à partir
/// des préférences cochées (corps à corps, bouclier, magie, distance), du niveau,
/// des stats saisies et du mode (solo vs en ligne).
pub fn compute_build_advice(
    builds: &BuildsData,
    preferred_styles: &[String],
    input: &BuildInput,
    cycle: u8,
) -> BuildAdvice {
    let target_mode = if input.online_meta { "online" } else { "solo" };

    // Sélection du meilleur guide selon le mode et les styles cochés
    let guide: &StyleBuildGuide = builds
        .guides
        .iter()
        .filter(|g| g.meta_mode == target_mode)
        .max_by_key(|g| {
            g.style_tags
                .iter()
                .filter(|t| preferred_styles.contains(t))
                .count()
        })
        .or_else(|| builds.guides.first())
        .expect("Au moins un guide de build requis dans builds.json");

    // Sélection de la meilleure classe de départ selon les préférences cochées
    // (bonus pour le style principal de la classe afin d'éviter qu'une classe polyvalente
    // ne masque systématiquement le spécialiste quand un seul style est coché).
    let best_class: &ClassStats = builds
        .classes
        .iter()
        .max_by_key(|c| {
            let mut score = 0usize;
            for s in preferred_styles {
                if let Some(pos) = c.best_for_styles.iter().position(|x| x == s) {
                    score += if pos == 0 { 120 } else { 90 };
                }
            }
            // Bonus léger si le niveau de départ est bas (liberté d'évolution)
            score + (20usize.saturating_sub(c.level as usize))
        })
        .expect("Au moins une classe requise");

    // Cadeau recommandé platine
    let gift = builds
        .gifts
        .iter()
        .find(|g| g.recommended_for_platinum)
        .unwrap_or(&builds.gifts[0]);

    // Palier actuel en fonction du cycle et du niveau saisi
    let wanted_stage = if cycle >= 2 {
        "ng_plus"
    } else if input.level <= 25 {
        "debut"
    } else if input.level <= 60 {
        "milieu"
    } else {
        "fin"
    };

    let tier = guide
        .tiers
        .iter()
        .find(|t| t.stage == wanted_stage)
        .or_else(|| guide.tiers.last())
        .expect("Au moins un palier de build requis");

    let mut next_points = Vec::new();
    for p in &tier.priorities {
        let cur = stat_value_for_label(input, &p.stat);
        if cur < p.target {
            next_points.push(NextStatSuggestion {
                stat_label: p.stat.clone(),
                current: cur,
                target: p.target,
                reason: p.reason.clone(),
            });
        }
    }

    if next_points.is_empty() {
        next_points.push(NextStatSuggestion {
            stat_label: "Libre (hors Résistance)".to_string(),
            current: input.level,
            target: input.level,
            reason: "Tu as déjà atteint les seuils de ce palier ! Évite de mettre des points en Résistance (faible rendement) et passe à la préparation des armes +10/+15.".to_string(),
        });
    }

    let style_summary = if preferred_styles.is_empty() {
        "aucun style coché (conseil polyvalent par défaut)".to_string()
    } else {
        preferred_styles
            .iter()
            .map(|s| match s.as_str() {
                "melee" => "Corps à corps",
                "shield" => "Bouclier",
                "magic" => "Magie",
                "ranged" => "Distance",
                other => other,
            })
            .collect::<Vec<_>>()
            .join(" + ")
    };

    let mut gear_safe_now = tier.gear_safe.clone();
    if !input.current_weapon.trim().is_empty() {
        gear_safe_now.push_str(&format!(
            " | Ton arme saisie : « {} » (améliore-la en priorité avant de changer d'arme).",
            input.current_weapon.trim()
        ));
    }

    BuildAdvice {
        game_version: builds.game_version.clone(),
        meta_label: if input.online_meta {
            "Méta EN LIGNE (coopération / PvP)".to_string()
        } else {
            "Méta SOLO (histoire & platine)".to_string()
        },
        guide_id: guide.id.clone(),
        guide_label: format!("{} [préférences : {}]", guide.label, style_summary),
        summary_safe: guide.summary_safe.clone(),
        recommended_class: format!("{} ({})", best_class.name_fr, best_class.name_en),
        recommended_class_reason: best_class.why_recommended.clone(),
        recommended_gift: format!("{} ({})", gift.name_fr, gift.name_en),
        recommended_gift_caution: gift.caution.clone(),
        next_points,
        upgrade_priority_now: format!("[{}] {}", tier.stage_label, tier.upgrade_priority),
        gear_safe_now,
        gear_spoiler_now: tier.gear_spoiler.clone(),
        alternatives: guide.alternatives.clone(),
        divergences: guide.source_divergences.clone(),
    }
}

fn stat_value_for_label(input: &BuildInput, label: &str) -> u16 {
    let l = label.to_uppercase();
    if l.contains("VIT") {
        input.vit
    } else if l.contains("END") {
        input.end
    } else if l.contains("ATT") || l.contains("VOL") {
        input.att
    } else if l.contains("FOR") && l.contains("DEX") {
        input.str_stat.max(input.dex)
    } else if l.contains("INT") && l.contains("FOI") {
        input.int_stat.max(input.fai)
    } else if l.contains("FOR") || l.contains("STR") {
        input.str_stat
    } else if l.contains("DEX") {
        input.dex
    } else if l.contains("INT") {
        input.int_stat
    } else if l.contains("FOI") || l.contains("FAI") {
        input.fai
    } else if l.contains("ADP") || l.contains("RES") {
        input.res
    } else {
        input.level
    }
}
