#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

use dark_souls_trilogie_guide::{AppWindow, app_controller, platform};

fn main() {
    // Mode diagnostic rapide de démarrage pour mesure réelle (zéro interface bloquante)
    if std::env::args().any(|a| a == "--smoke-check") {
        let t0 = std::time::Instant::now();
        let ds1 = dark_souls_trilogie_guide::data_loader::load_game("ds1")
            .expect("Échec validation des données DS1");
        let ds2 = dark_souls_trilogie_guide::data_loader::load_game("ds2")
            .expect("Échec validation des données DS2");
        let ds3 = dark_souls_trilogie_guide::data_loader::load_game("ds3")
            .expect("Échec validation des données DS3");
        let elapsed_ms = t0.elapsed().as_secs_f64() * 1000.0;
        println!(
            "SMOKE_OK ds1_trophies={} ds1_zones={} ds2_trophies={} ds2_zones={} ds3_trophies={} ds3_zones={} load_ms={:.3}",
            ds1.trophies.len(),
            ds1.zones.len(),
            ds2.trophies.len(),
            ds2.zones.len(),
            ds3.trophies.len(),
            ds3.zones.len(),
            elapsed_ms
        );
        return;
    }

    let ui = AppWindow::new().expect("Impossible de créer la fenêtre principale");
    let data_dir = platform::app_data_dir();
    if let Err(err) = app_controller::attach_and_run(&ui, data_dir) {
        eprintln!("Erreur fatale : {err}");
        std::process::exit(1);
    }
}
