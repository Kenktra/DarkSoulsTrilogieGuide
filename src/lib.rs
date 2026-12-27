pub mod app_controller;
pub mod build_advisor;
pub mod data_loader;
pub mod lore_engine;
pub mod models;
pub mod planner;
pub mod platform;
pub mod spoiler;
pub mod storage;

#[cfg(test)]
mod tests;

slint::include_modules!();

#[cfg(target_os = "android")]
#[unsafe(no_mangle)]
fn android_main(app: slint::android::AndroidApp) {
    let data_dir = app
        .internal_data_path()
        .unwrap_or_else(|| std::path::PathBuf::from("."));
    slint::android::init(app).expect("Impossible d'initialiser le backend Android Slint");
    let ui = AppWindow::new().expect("Impossible de créer la fenêtre principale");
    app_controller::attach_and_run(&ui, data_dir).expect("Erreur applicative Android");
}
