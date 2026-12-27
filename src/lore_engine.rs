use crate::models::{GlossaryTerm, LoreData, LoreEntry};
use std::collections::BTreeSet;

/// Retourne uniquement les entrées d'histoire que l'utilisateur a réellement cochées « Je l'ai vu »
/// (jamais rien sur la suite, même si l'ordre est différent !).
pub fn seen_lore_entries<'a>(lore: &'a LoreData, seen_ids: &BTreeSet<String>) -> Vec<&'a LoreEntry> {
    lore.entries
        .iter()
        .filter(|e| seen_ids.contains(&e.id))
        .collect()
}

/// Indique si une entrée peut être affichée sans spoil : toutes ses dépendances doivent être cochées.
pub fn is_entry_unlocked_safe(entry: &LoreEntry, seen_ids: &BTreeSet<String>) -> bool {
    seen_ids.contains(&entry.id)
        && entry
            .requires_seen_ids
            .iter()
            .all(|dep| seen_ids.contains(dep))
}

/// Génère le récapitulatif « L'histoire jusqu'ici » strictement à partir des moments cochés.
pub fn build_recap_so_far(lore: &LoreData, seen_ids: &BTreeSet<String>) -> String {
    let seen = seen_lore_entries(lore, seen_ids);
    if seen.is_empty() {
        return "Aucun moment coché « Je l'ai vu » pour l'instant. Coche ta première cinématique ci-dessous pour débloquer ton résumé garanti sans spoil.".to_string();
    }
    let mut parts = Vec::new();
    for entry in seen {
        parts.push(format!("• {} : {}", entry.safe_label, entry.brief));
    }
    parts.join("\n\n")
}

/// Retourne le lexique débloqué progressivement selon les moments cochés.
pub fn unlocked_glossary<'a>(lore: &'a LoreData, seen_ids: &BTreeSet<String>) -> Vec<&'a GlossaryTerm> {
    lore.glossary
        .iter()
        .filter(|term| {
            term.unlock_by_lore_ids
                .iter()
                .any(|id| seen_ids.contains(id))
        })
        .collect()
}
