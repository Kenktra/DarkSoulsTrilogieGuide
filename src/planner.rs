use crate::models::{GameData, UserState};

#[derive(Debug, Clone)]
pub struct ProgressStats {
    pub trophies_done: usize,
    pub trophies_total: usize, // hors platine ou total 41
    pub percent: f32,
    pub estimated_hours_min: f32,
    pub estimated_hours_max: f32,
    pub calculation_note: String,
    pub mode_summary: String,
    pub next_trophies_safe: Vec<String>,
    pub prep_ahead: Vec<String>,
}

/// Calcule des prévisions transparentes (estimations uniquement) ajustées à la progression réelle,
/// au mode PS Plus, à l'aide en ligne et au temps déjà joué.
pub fn compute_progress_and_forecast(data: &GameData, state: &UserState) -> ProgressStats {
    let non_plat_total = data
        .trophies
        .iter()
        .filter(|t| t.grade != "platine")
        .count();
    let trophies_done = data
        .trophies
        .iter()
        .filter(|t| t.grade != "platine" && state.obtained_trophies.contains(&t.id))
        .count();

    let percent = if non_plat_total == 0 {
        0.0
    } else {
        (trophies_done as f32 / non_plat_total as f32) * 100.0
    };
    let remaining_ratio = (1.0 - (trophies_done as f32 / non_plat_total.max(1) as f32)).max(0.0);

    let online_factor = if state.has_ps_plus && state.has_coop_help {
        0.85
    } else if state.has_ps_plus {
        0.93
    } else {
        1.0
    };

    let raw_min = data.planning.base_estimate_hours_min * remaining_ratio * online_factor;
    let raw_max = data.planning.base_estimate_hours_max * remaining_ratio * online_factor;

    // On indique le reste estimé sans jamais tomber sous 0 si déjà fini
    let estimated_hours_min = if trophies_done >= non_plat_total {
        0.0
    } else {
        (raw_min * 10.0).round() / 10.0
    };
    let estimated_hours_max = if trophies_done >= non_plat_total {
        0.0
    } else {
        (raw_max * 10.0).round() / 10.0
    };

    let mode_summary = match (state.has_ps_plus, state.has_coop_help) {
        (true, true) => "PS Plus actif + aide en ligne : réduction estimée à -15 % (boss & objets de serment).",
        (true, false) => "PS Plus actif (solo) : réduction estimée à -7 % (coop aléatoire possible, cloud dispo).",
        (false, _) => "Hors ligne (sans PS Plus) : 100 % du platine faisable en solo, sauvegardes via clé USB.",
    }
    .to_string();

    let calculation_note = format!(
        "ESTIMATION (non garantie) : plage de base {:.0}–{:.0} h × ({}/{} trophées restants, soit {:.0} %) × facteur mode ({:.2}). Temps déjà saisi : {:.1} h. {}",
        data.planning.base_estimate_hours_min,
        data.planning.base_estimate_hours_max,
        non_plat_total.saturating_sub(trophies_done),
        non_plat_total,
        remaining_ratio * 100.0,
        online_factor,
        state.hours_played,
        mode_summary
    );

    // Prochains trophées accessibles dans le cycle actuel (libellé sans spoil !)
    let next_trophies_safe = data
        .trophies
        .iter()
        .filter(|t| {
            t.grade != "platine"
                && !state.obtained_trophies.contains(&t.id)
                && t.cycle_min <= state.selected_cycle
        })
        .take(6)
        .map(|t| {
            let miss = if t.missable { " [ratable]" } else { "" };
            format!("• {}{}", t.safe_label, miss)
        })
        .collect();

    let mut prep_ahead = match data.meta.id.as_str() {
        "ds2" => vec![
            "Édition Scholar of the First Sin : les sorts des 3 DLC SONT OBLIGATOIRES pour les trophées de magie !".to_string(),
            "Garde TOUTES les âmes de boss (notamment les 4 âmes NG+ des boss primordiaux et les 12 fragments d'âme du DLC 2).".to_string(),
            "Ne libère pas le sorcier royal dans le manoir tardif et vérifie les 3 invocations survivantes avant de parler aux PNJ de fin de quête.".to_string(),
            "Les Ascètes de feu ne débloquent PAS l'inventaire NG++ du marchand fantôme du château : il faut atteindre le vrai NG++.".to_string(),
        ],
        "ds3" => vec![
            "Les 2 extensions DLC de DS3 ne sont PAS requises pour le platine.".to_string(),
            "3 cycles (NG, NG+, NG++) sont requis pour les 107 anneaux (+1, +2, +3) et les 3 fins.".to_string(),
            "Ne vends aucun anneau et répartis les 2 quêtes PNJ conflictuelles entre NG et NG+.".to_string(),
            "Prévois de l'équipement de Découverte d'objets (ou un ami en ligne pour les médailles et vertèbres) pour accélérer les serments.".to_string(),
        ],
        _ => vec![
            "Garde TOUTES les âmes de boss (notamment l'âme à utiliser 3 fois sur NG / NG+ / NG++).".to_string(),
            "Conserve une épée droite brisée (ou garde d'épée) et prépare les armes de base en +10 avant de finir le NG.".to_string(),
            "Prépare 15 en Intelligence pour la progression d'un vendeur de sorcellerie (ou 25 en Foi pour un serment, -5 par boss aidé en ligne).".to_string(),
        ],
    };
    if data.meta.id == "ds1" && state.selected_cycle == 1 {
        prep_ahead.push(
            "Économise les plaques rares (standard, blanche, bleue) : la copie de sauvegarde PS4/PS5 évite de tout refarmer.".to_string(),
        );
    }

    ProgressStats {
        trophies_done,
        trophies_total: non_plat_total,
        percent,
        estimated_hours_min,
        estimated_hours_max,
        calculation_note,
        mode_summary,
        next_trophies_safe,
        prep_ahead,
    }
}
