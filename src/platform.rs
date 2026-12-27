use std::path::PathBuf;

/// Retourne le dossier persistant de sauvegarde adapté à l'OS.
/// Sur Windows 11 (version portable), `%APPDATA%\DarkSoulsTrilogieGuide` garantit
/// qu'une mise à jour en remplaçant le `.exe` n'efface JAMAIS la progression.
#[cfg(not(target_os = "android"))]
pub fn app_data_dir() -> PathBuf {
    if let Some(proj) = directories::ProjectDirs::from("com", "Kenktra", "DarkSoulsTrilogieGuide") {
        proj.data_local_dir().to_path_buf()
    } else {
        std::env::current_dir().unwrap_or_else(|_| PathBuf::from("."))
    }
}

/// Ouvre un lien externe dans le navigateur système (uniquement après avertissement anti-spoil).
#[cfg(not(target_os = "android"))]
pub fn open_external_url(url: &str) -> Result<(), String> {
    if !url.starts_with("https://") {
        return Err("Lien externe refusé (seul HTTPS est autorisé).".to_string());
    }
    open::that(url).map_err(|e| format!("Impossible d'ouvrir le navigateur : {e}"))
}

#[cfg(target_os = "android")]
pub fn open_external_url(url: &str) -> Result<(), String> {
    // Sur Android NativeActivity pur Rust sans pont Java custom, on affiche l'URL
    // clairement dans l'écran d'avertissement pour ouverture/copie manuelle sans crash.
    if !url.starts_with("https://") {
        return Err("Lien externe refusé (seul HTTPS est autorisé).".to_string());
    }
    Err(format!(
        "Sur cette version APK légère, ouvre ce lien manuellement dans ton navigateur : {url}"
    ))
}
