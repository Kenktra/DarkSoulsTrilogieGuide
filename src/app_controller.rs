use crate::build_advisor::compute_build_advice;
use crate::data_loader::load_game;
use crate::lore_engine::{build_recap_so_far, is_entry_unlocked_safe, unlocked_glossary};
use crate::models::{ChecklistItem, GameData, SourceRef, UserState};
use crate::planner::compute_progress_and_forecast;
use crate::platform::open_external_url;
use crate::spoiler::{SpoilerLevel, SpoilerSession, visible_item_howto, visible_item_title, visible_trophy_title};
use crate::storage::StateStore;
use crate::{AppWindow, GuideItemRow, LoreRow, SimpleRow, TrophyRow, ZoneOption};
use slint::{ComponentHandle, ModelRc, SharedString, VecModel};
use std::cell::RefCell;
use std::path::PathBuf;
use std::rc::Rc;

struct AppRuntime {
    data: GameData,
    store: StateStore,
    spoilers: SpoilerSession,
    screen_stack: Vec<String>,
    trophy_levels: std::collections::BTreeMap<String, SpoilerLevel>,
    trophy_missable_only: bool,
    pending_import: Option<UserState>,
    pending_source_url: String,
    lore_detail_mode: bool,
}

impl AppRuntime {
    fn new(data_dir: PathBuf) -> Result<Self, String> {
        let store = StateStore::new(&data_dir);
        let initial_game = match store.state.selected_game.as_str() {
            "ds2" => "ds2",
            "ds3" => "ds3",
            _ => "ds1",
        };
        let data = load_game(initial_game)?;
        let initial_screen = if store.state.last_screen.is_empty() {
            "guide".to_string()
        } else {
            store.state.last_screen.clone()
        };
        Ok(Self {
            data,
            store,
            spoilers: SpoilerSession::default(),
            screen_stack: vec![initial_screen],
            trophy_levels: std::collections::BTreeMap::new(),
            trophy_missable_only: false,
            pending_import: None,
            pending_source_url: String::new(),
            lore_detail_mode: false,
        })
    }

    fn current_screen(&self) -> String {
        self.screen_stack
            .last()
            .cloned()
            .unwrap_or_else(|| "guide".to_string())
    }

    fn sync_ui(&self, ui: &AppWindow) {
        let state = &self.store.state;
        ui.set_current_screen(self.current_screen().into());
        ui.set_selected_game(state.selected_game.clone().into());
        ui.set_can_go_back(self.screen_stack.len() > 1);
        ui.set_can_undo(self.store.can_undo());
        ui.set_game_label(format!("{} (PS4/PS5)", self.data.meta.title).into());
        ui.set_selected_cycle(state.selected_cycle as i32);
        ui.set_filter_missable(state.filter_missable_only);
        ui.set_filter_remaining(state.filter_remaining_only);
        ui.set_trophy_missable_only(self.trophy_missable_only);
        ui.set_lore_detail_mode(self.lore_detail_mode);

        // Progression & prévisions
        let stats = compute_progress_and_forecast(&self.data, state);
        ui.set_progress_ratio((stats.percent / 100.0).clamp(0.0, 1.0));
        ui.set_progress_summary(
            format!(
                "{}/{} trophées ({:.0} %) • Reste est. {:.0}–{:.0} h",
                stats.trophies_done,
                stats.trophies_total,
                stats.percent,
                stats.estimated_hours_min,
                stats.estimated_hours_max
            )
            .into(),
        );

        // Zones
        let zone_opts: Vec<ZoneOption> = self
            .data
            .zones
            .iter()
            .map(|z| ZoneOption {
                id: z.id.clone().into(),
                label: self.spoilers.zone_display_name(z, state).into(),
                visited: state.visited_zones.contains(&z.id),
            })
            .collect();
        ui.set_zones(ModelRc::new(VecModel::from(zone_opts)));

        let active_zone = self
            .data
            .zones
            .iter()
            .find(|z| z.id == state.selected_zone_id)
            .unwrap_or(&self.data.zones[0]);
        ui.set_selected_zone_id(active_zone.id.clone().into());
        ui.set_selected_zone_display(self.spoilers.zone_display_name(active_zone, state).into());
        ui.set_selected_zone_visited(state.visited_zones.contains(&active_zone.id));

        // 6 sections dans l'ordre exact demandé
        let build_rows = |section: &str| -> ModelRc<GuideItemRow> {
            let rows: Vec<GuideItemRow> = active_zone
                .items
                .iter()
                .filter(|item| item.section == section)
                .filter(|item| item.cycles.is_empty() || item.cycles.contains(&state.selected_cycle))
                .filter(|item| !state.filter_missable_only || item.missable)
                .filter(|item| !state.filter_remaining_only || !state.checked_items.contains(&item.id))
                .map(|item| self.make_item_row(item))
                .collect();
            ModelRc::new(VecModel::from(rows))
        };

        ui.set_items_alert(build_rows("alert"));
        ui.set_items_todo(build_rows("todo"));
        ui.set_items_pickup(build_rows("pickup"));
        ui.set_items_npc(build_rows("npc"));
        ui.set_items_tip(build_rows("tip"));
        ui.set_items_build(build_rows("build"));

        // Trophées
        let trophy_rows: Vec<TrophyRow> = self
            .data
            .trophies
            .iter()
            .filter(|t| !self.trophy_missable_only || t.missable)
            .map(|t| {
                let obtained = state.obtained_trophies.contains(&t.id);
                let revealed = self.spoilers.is_trophy_revealed(t, state);
                let level = self
                    .trophy_levels
                    .get(&t.id)
                    .copied()
                    .unwrap_or(if state.auto_unmask_completed && obtained {
                        SpoilerLevel::Precise
                    } else {
                        SpoilerLevel::Hidden
                    });
                let howto = match level {
                    SpoilerLevel::Hidden => String::new(),
                    SpoilerLevel::Hint => format!("[Indice] {}", t.how_to_hint),
                    SpoilerLevel::Precise => format!("[Précis] {}", t.how_to_precise),
                    SpoilerLevel::Full => format!("[Complet] {}", t.how_to_full),
                };
                let src_key = format!("trophy:{}", t.id);
                let src_rev = self.spoilers.is_source_revealed(&src_key);
                let (src_sum, src_url) = format_primary_source(&t.sources);
                TrophyRow {
                    id: t.id.clone().into(),
                    obtained,
                    revealed,
                    grade: t.grade.to_uppercase().into(),
                    missable: t.missable,
                    title: visible_trophy_title(t, revealed).into(),
                    description: if revealed {
                        t.description_full.clone().into()
                    } else {
                        t.description_safe.clone().into()
                    },
                    howto_level: level.label().into(),
                    howto_text: howto.into(),
                    source_revealed: src_rev,
                    source_summary: src_sum.into(),
                    source_url: src_url.into(),
                }
            })
            .collect();
        ui.set_trophies(ModelRc::new(VecModel::from(trophy_rows)));

        // Build & Méta
        ui.set_pref_melee(state.preferred_styles.iter().any(|s| s == "melee"));
        ui.set_pref_shield(state.preferred_styles.iter().any(|s| s == "shield"));
        ui.set_pref_magic(state.preferred_styles.iter().any(|s| s == "magic"));
        ui.set_pref_ranged(state.preferred_styles.iter().any(|s| s == "ranged"));
        ui.set_build_online_meta(state.build_input.online_meta);

        let advice = compute_build_advice(
            &self.data.builds,
            &state.preferred_styles,
            &state.build_input,
            state.selected_cycle,
        );
        let gear_rev = self.spoilers.is_build_revealed("gear_now");
        ui.set_build_gear_revealed(gear_rev);
        ui.set_build_version(advice.game_version.into());
        ui.set_build_meta_label(advice.meta_label.into());
        ui.set_build_guide_label(format!("{}\n{}", advice.guide_label, advice.summary_safe).into());
        ui.set_build_class_rec(
            format!("{} — {}", advice.recommended_class, advice.recommended_class_reason).into(),
        );
        ui.set_build_gift_rec(
            format!("{} — {}", advice.recommended_gift, advice.recommended_gift_caution).into(),
        );
        let pts_txt = advice
            .next_points
            .iter()
            .map(|p| format!("• {} ({} → {}) : {}", p.stat_label, p.current, p.target, p.reason))
            .collect::<Vec<_>>()
            .join("\n");
        ui.set_build_next_points(pts_txt.into());
        ui.set_build_upgrade_priority(advice.upgrade_priority_now.into());
        ui.set_build_gear_text(
            if gear_rev {
                format!("{}\n[Détail révélé] {}", advice.gear_safe_now, advice.gear_spoiler_now)
            } else {
                format!("{} (noms exacts masqués)", advice.gear_safe_now)
            }
            .into(),
        );
        ui.set_build_alternatives(
            advice
                .alternatives
                .iter()
                .map(|a| format!("• {a}"))
                .collect::<Vec<_>>()
                .join("\n")
                .into(),
        );
        ui.set_build_divergences(
            advice
                .divergences
                .iter()
                .map(|d| format!("• {d}"))
                .collect::<Vec<_>>()
                .join("\n")
                .into(),
        );

        let upg_rows: Vec<SimpleRow> = self
            .data
            .builds
            .upgrade_rules
            .iter()
            .map(|r| SimpleRow {
                id: r.id.clone().into(),
                title: r.safe_title.clone().into(),
                body: format!("{}\n{}", r.path_summary, r.material_warning).into(),
                badge: if r.verified { "Vérifié" } else { "Non vérifié" }.into(),
                checked: state.obtained_trophies.contains(&r.trophy_id),
                revealed: true,
                source_url: r.sources.first().map(|s| s.url.clone()).unwrap_or_default().into(),
                source_label: r.sources.first().map(|s| s.label.clone()).unwrap_or_default().into(),
            })
            .collect();
        ui.set_upgrade_rules(ModelRc::new(VecModel::from(upg_rows)));

        // Prévisions & NG+
        ui.set_forecast_note(
            format!("{}\n\n{}", stats.calculation_note, self.data.planning.estimate_explanation)
                .into(),
        );
        ui.set_forecast_next_trophies(stats.next_trophies_safe.join("\n").into());
        ui.set_forecast_prep(
            stats
                .prep_ahead
                .iter()
                .map(|p| format!("• {p}"))
                .collect::<Vec<_>>()
                .join("\n")
                .into(),
        );
        let roadmap = self
            .data
            .planning
            .roadmap_steps
            .iter()
            .map(|r| {
                let h = if state.has_ps_plus && state.has_coop_help {
                    r.estimated_hours_coop
                } else {
                    r.estimated_hours_solo
                };
                format!(
                    "• {} (~{:.0} h est.)\n  {}\n  {}\n  {}",
                    r.title,
                    h,
                    r.detail_safe,
                    if state.has_ps_plus {
                        &r.notes_ps_plus
                    } else {
                        "Sans PS Plus : 100 % faisable hors ligne."
                    },
                    r.notes_backup
                )
            })
            .collect::<Vec<_>>()
            .join("\n\n");
        ui.set_roadmap_text(roadmap.into());

        let bs_rows: Vec<SimpleRow> = self
            .data
            .planning
            .boss_souls
            .iter()
            .map(|bs| {
                let rev = self.spoilers.is_boss_soul_revealed(&bs.id);
                let uses_txt = bs
                    .uses
                    .iter()
                    .map(|u| {
                        let reward = if rev {
                            &u.reward_spoiler
                        } else {
                            &u.reward_safe
                        };
                        format!(
                            "  Cycle {} : {} — Base : {} {}",
                            u.cycle, reward, u.base_weapon_required, u.note
                        )
                    })
                    .collect::<Vec<_>>()
                    .join("\n");
                SimpleRow {
                    id: bs.id.clone().into(),
                    title: if rev {
                        format!("{} ({})", bs.safe_label, bs.real_name)
                    } else {
                        bs.safe_label.clone()
                    }
                    .into(),
                    body: uses_txt.into(),
                    badge: format!("×{}", bs.copies_needed).into(),
                    checked: false,
                    revealed: rev,
                    source_url: bs.sources.first().map(|s| s.url.clone()).unwrap_or_default().into(),
                    source_label: bs
                        .sources
                        .first()
                        .map(|s| s.label.clone())
                        .unwrap_or_default()
                        .into(),
                }
            })
            .collect();
        ui.set_boss_souls(ModelRc::new(VecModel::from(bs_rows)));

        let ng_chk: Vec<SimpleRow> = self
            .data
            .planning
            .pre_ng_plus_checklist
            .iter()
            .map(|c| SimpleRow {
                id: c.id.clone().into(),
                title: c.safe_title.clone().into(),
                body: c.instruction.clone().into(),
                badge: if c.missable { "Ratable" } else { "Conseillé" }.into(),
                checked: state.ng_checklist_checked.contains(&c.id),
                revealed: true,
                source_url: c.sources.first().map(|s| s.url.clone()).unwrap_or_default().into(),
                source_label: c.sources.first().map(|s| s.label.clone()).unwrap_or_default().into(),
            })
            .collect();
        ui.set_pre_ng_checklist(ModelRc::new(VecModel::from(ng_chk)));

        ui.set_ng_kept_text(
            self.data
                .planning
                .ng_plus_kept
                .iter()
                .map(|x| format!("✓ {x}"))
                .collect::<Vec<_>>()
                .join("\n")
                .into(),
        );
        ui.set_ng_lost_text(
            self.data
                .planning
                .ng_plus_lost
                .iter()
                .map(|x| format!("✗ {x}"))
                .collect::<Vec<_>>()
                .join("\n")
                .into(),
        );

        let bak_rows: Vec<SimpleRow> = self
            .data
            .planning
            .save_backup_methods
            .iter()
            .map(|b| {
                let steps = b
                    .steps
                    .iter()
                    .enumerate()
                    .map(|(i, s)| format!("{}. {s}", i + 1))
                    .collect::<Vec<_>>()
                    .join("\n");
                SimpleRow {
                    id: b.id.clone().into(),
                    title: format!("{} — {}", b.console, b.method).into(),
                    body: format!("{steps}\nLimites : {}", b.limits).into(),
                    badge: if b.requires_ps_plus { "PS Plus" } else { "Gratuit" }.into(),
                    checked: false,
                    revealed: true,
                    source_url: b.sources.first().map(|s| s.url.clone()).unwrap_or_default().into(),
                    source_label: b.sources.first().map(|s| s.label.clone()).unwrap_or_default().into(),
                }
            })
            .collect();
        ui.set_backup_methods(ModelRc::new(VecModel::from(bak_rows)));

        // Histoire & Lore progressif
        ui.set_lore_recap_text(build_recap_so_far(&self.data.lore, &state.seen_lore_ids).into());
        let lore_rows: Vec<LoreRow> = self
            .data
            .lore
            .entries
            .iter()
            .map(|e| {
                let seen = state.seen_lore_ids.contains(&e.id);
                let unlocked = is_entry_unlocked_safe(e, &state.seen_lore_ids);
                let src_key = format!("lore:{}", e.id);
                let src_rev = self.spoilers.is_source_revealed(&src_key);
                let (src_sum, src_url) = format_primary_source(&e.sources);
                LoreRow {
                    id: e.id.clone().into(),
                    safe_label: e.safe_label.clone().into(),
                    seen,
                    unlocked_safe: unlocked,
                    brief: e.brief.clone().into(),
                    detail: e.detail.clone().into(),
                    facts: e
                        .facts
                        .iter()
                        .map(|f| format!("• {f}"))
                        .collect::<Vec<_>>()
                        .join("\n")
                        .into(),
                    deductions: e
                        .deductions
                        .iter()
                        .map(|d| format!("• {d}"))
                        .collect::<Vec<_>>()
                        .join("\n")
                        .into(),
                    theories: e
                        .theories
                        .iter()
                        .map(|t| format!("• {t}"))
                        .collect::<Vec<_>>()
                        .join("\n")
                        .into(),
                    source_revealed: src_rev,
                    source_summary: src_sum.into(),
                    source_url: src_url.into(),
                }
            })
            .collect();
        ui.set_lore_entries(ModelRc::new(VecModel::from(lore_rows)));

        let glossary = unlocked_glossary(&self.data.lore, &state.seen_lore_ids);
        let glossary_txt = if glossary.is_empty() {
            "Aucun terme débloqué pour l'instant : coche « Je l'ai vu » sur le premier événement.".to_string()
        } else {
            glossary
                .iter()
                .map(|g| format!("• {} [{}] : {}", g.term, g.certainty, g.definition))
                .collect::<Vec<_>>()
                .join("\n")
        };
        ui.set_lore_glossary_text(glossary_txt.into());

        // Profil & rapport de fiabilité
        ui.set_user_console(state.console.clone().into());
        ui.set_has_ps_plus(state.has_ps_plus);
        ui.set_has_coop_help(state.has_coop_help);
        ui.set_auto_unmask_completed(state.auto_unmask_completed);
        ui.set_save_path_display(self.store.save_path().display().to_string().into());
        let mut rep = self.data.meta.french_names_note.clone();
        rep.push_str("\n\nPoints non vérifiés :\n");
        for p in &self.data.meta.non_verified_points {
            rep.push_str(&format!("• {p}\n"));
        }
        rep.push_str("\nContradictions détectées (sans spoil) :\n");
        for c in &self.data.meta.contradictions {
            rep.push_str(&format!("• {c}\n"));
        }
        ui.set_reliability_report(rep.into());
    }

    fn make_item_row(&self, item: &ChecklistItem) -> GuideItemRow {
        let state = &self.store.state;
        let level = self.spoilers.item_level(item, state);
        let src_key = format!("item:{}", item.id);
        let src_rev = self.spoilers.is_source_revealed(&src_key);
        let (src_sum, src_url) = format_primary_source(&item.sources);
        GuideItemRow {
            id: item.id.clone().into(),
            section: item.section.clone().into(),
            checked: state.checked_items.contains(&item.id),
            missable: item.missable,
            persists_ng: item.persists_ng_plus,
            verified: item.verified,
            level_label: level.label().into(),
            title: visible_item_title(item, level).into(),
            howto_text: visible_item_howto(item, level).into(),
            source_revealed: src_rev,
            source_summary: src_sum.into(),
            source_url: src_url.into(),
        }
    }
}

fn format_primary_source(sources: &[SourceRef]) -> (String, String) {
    if sources.is_empty() {
        return ("Aucune source renseignée".to_string(), String::new());
    }
    let summary = sources
        .iter()
        .map(|s| {
            let st = match s.status.as_str() {
                "verifie" => "vérifié",
                "divergence" => "divergence",
                _ => "non vérifié",
            };
            format!("• {} [{}] — {}", s.label, st, s.url)
        })
        .collect::<Vec<_>>()
        .join("\n");
    (summary, sources[0].url.clone())
}

fn parse_u16_or(s: &str, fallback: u16) -> u16 {
    s.trim().parse::<u16>().unwrap_or(fallback).clamp(1, 99)
}

pub fn attach_and_run(ui: &AppWindow, data_dir: PathBuf) -> Result<(), String> {
    let rt = Rc::new(RefCell::new(AppRuntime::new(data_dir)?));
    {
        let r = rt.borrow();
        let bi = &r.store.state.build_input;
        ui.set_input_level(bi.level.to_string().into());
        ui.set_input_vit(bi.vit.to_string().into());
        ui.set_input_att(bi.att.to_string().into());
        ui.set_input_end(bi.end.to_string().into());
        ui.set_input_str(bi.str_stat.to_string().into());
        ui.set_input_dex(bi.dex.to_string().into());
        ui.set_input_res(bi.res.to_string().into());
        ui.set_input_int(bi.int_stat.to_string().into());
        ui.set_input_fai(bi.fai.to_string().into());
        ui.set_input_weapon(bi.current_weapon.clone().into());
        ui.set_input_hours_played(format!("{:.1}", r.store.state.hours_played).into());
        r.sync_ui(ui);
    }

    let wire = |f: fn(&mut AppRuntime, &AppWindow)| {
        let rt_c = rt.clone();
        let ui_w = ui.as_weak();
        move || {
            if let Some(u) = ui_w.upgrade() {
                let mut r = rt_c.borrow_mut();
                f(&mut r, &u);
                r.sync_ui(&u);
            }
        }
    };

    // Sélection du jeu (DS1 / DS2 — DS3 bloqué proprement en attente de validation)
    {
        let rt_c = rt.clone();
        let ui_w = ui.as_weak();
        ui.on_select_game(move |gid: SharedString| {
            if let Some(u) = ui_w.upgrade() {
                let mut r = rt_c.borrow_mut();
                match load_game(&gid) {
                    Ok(new_data) => {
                        r.store.state.selected_game = gid.to_string();
                        r.store.state.selected_zone_id = new_data.zones[0].id.clone();
                        r.data = new_data;
                        r.spoilers.hide_all();
                        r.trophy_levels.clear();
                        let _ = r.store.save();
                        u.set_status_banner(format!("Jeu sélectionné : {}.", r.data.meta.title).into());
                    }
                    Err(msg) => {
                        u.set_status_banner(msg.into());
                    }
                }
                r.sync_ui(&u);
            }
        });
    }

    // Navigation & pile Retour (Android + PC Échap)
    {
        let rt_c = rt.clone();
        let ui_w = ui.as_weak();
        ui.on_navigate(move |target: SharedString| {
            if let Some(u) = ui_w.upgrade() {
                let mut r = rt_c.borrow_mut();
                let t = target.to_string();
                if r.current_screen() != t {
                    r.screen_stack.push(t.clone());
                    r.store.state.last_screen = t;
                    let _ = r.store.save();
                }
                u.set_status_banner("".into());
                r.sync_ui(&u);
            }
        });
    }

    ui.on_go_back(wire(|r, u| {
        if r.screen_stack.len() > 1 {
            r.screen_stack.pop();
            r.store.state.last_screen = r.current_screen();
            let _ = r.store.save();
            u.set_status_banner("Retour à l'écran précédent.".into());
        } else {
            u.set_status_banner("Déjà sur l'écran principal — ta progression est sauvegardée.".into());
        }
    }));

    ui.on_undo_action(wire(|r, u| match r.store.undo() {
        Ok(true) => u.set_status_banner("Dernière action annulée.".into()),
        Ok(false) => u.set_status_banner("Rien à annuler.".into()),
        Err(e) => u.set_status_banner(e.into()),
    }));

    ui.on_hide_all_spoilers(wire(|r, u| {
        r.spoilers.hide_all();
        r.trophy_levels.clear();
        u.set_status_banner("Tout a été remasqué.".into());
    }));

    // Cycle & Zone
    {
        let rt_c = rt.clone();
        let ui_w = ui.as_weak();
        ui.on_select_cycle(move |c: i32| {
            if let Some(u) = ui_w.upgrade() {
                let mut r = rt_c.borrow_mut();
                r.store.push_undo_snapshot();
                r.store.state.selected_cycle = c.clamp(1, 3) as u8;
                let _ = r.store.save();
                r.sync_ui(&u);
            }
        });
    }
    {
        let rt_c = rt.clone();
        let ui_w = ui.as_weak();
        ui.on_select_zone(move |zid: SharedString| {
            if let Some(u) = ui_w.upgrade() {
                let mut r = rt_c.borrow_mut();
                r.store.state.selected_zone_id = zid.to_string();
                let _ = r.store.save();
                r.sync_ui(&u);
            }
        });
    }
    {
        let rt_c = rt.clone();
        let ui_w = ui.as_weak();
        ui.on_toggle_zone_visited(move |zid: SharedString| {
            if let Some(u) = ui_w.upgrade() {
                let mut r = rt_c.borrow_mut();
                r.store.push_undo_snapshot();
                let id = zid.to_string();
                if !r.store.state.visited_zones.remove(&id) {
                    r.store.state.visited_zones.insert(id);
                }
                let _ = r.store.save();
                r.sync_ui(&u);
            }
        });
    }
    {
        let rt_c = rt.clone();
        let ui_w = ui.as_weak();
        ui.on_toggle_zone_name_reveal(move |zid: SharedString| {
            if let Some(u) = ui_w.upgrade() {
                let mut r = rt_c.borrow_mut();
                r.spoilers.toggle_zone_name(&zid);
                r.sync_ui(&u);
            }
        });
    }
    ui.on_toggle_filter_missable(wire(|r, _| {
        r.store.state.filter_missable_only = !r.store.state.filter_missable_only;
        let _ = r.store.save();
    }));
    ui.on_toggle_filter_remaining(wire(|r, _| {
        r.store.state.filter_remaining_only = !r.store.state.filter_remaining_only;
        let _ = r.store.save();
    }));

    // Cases à cocher, Comment faire & Sources
    {
        let rt_c = rt.clone();
        let ui_w = ui.as_weak();
        ui.on_toggle_item_check(move |id: SharedString| {
            if let Some(u) = ui_w.upgrade() {
                let mut r = rt_c.borrow_mut();
                r.store.push_undo_snapshot();
                let key = id.to_string();
                if !r.store.state.checked_items.remove(&key) {
                    r.store.state.checked_items.insert(key);
                }
                let _ = r.store.save();
                r.sync_ui(&u);
            }
        });
    }
    {
        let rt_c = rt.clone();
        let ui_w = ui.as_weak();
        ui.on_cycle_item_howto(move |id: SharedString| {
            if let Some(u) = ui_w.upgrade() {
                let mut r = rt_c.borrow_mut();
                r.spoilers.cycle_item_level(&id);
                r.sync_ui(&u);
            }
        });
    }
    {
        let rt_c = rt.clone();
        let ui_w = ui.as_weak();
        ui.on_toggle_source(move |key: SharedString| {
            if let Some(u) = ui_w.upgrade() {
                let mut r = rt_c.borrow_mut();
                r.spoilers.toggle_source(&key);
                r.sync_ui(&u);
            }
        });
    }
    {
        let rt_c = rt.clone();
        let ui_w = ui.as_weak();
        ui.on_request_open_source(move |title: SharedString, url: SharedString| {
            if let Some(u) = ui_w.upgrade() {
                let mut r = rt_c.borrow_mut();
                r.pending_source_url = url.to_string();
                u.set_source_modal_title(title);
                u.set_source_modal_url(url);
                u.set_source_modal_visible(true);
            }
        });
    }
    ui.on_confirm_open_source(wire(|r, u| {
        u.set_source_modal_visible(false);
        let url = r.pending_source_url.clone();
        match open_external_url(&url) {
            Ok(()) => u.set_status_banner("Source ouverte dans ton navigateur.".into()),
            Err(msg) => u.set_status_banner(msg.into()),
        }
    }));
    ui.on_cancel_open_source(wire(|_, u| {
        u.set_source_modal_visible(false);
    }));

    // Trophées
    {
        let rt_c = rt.clone();
        let ui_w = ui.as_weak();
        ui.on_toggle_trophy_obtained(move |id: SharedString| {
            if let Some(u) = ui_w.upgrade() {
                let mut r = rt_c.borrow_mut();
                r.store.push_undo_snapshot();
                let key = id.to_string();
                let added = if r.store.state.obtained_trophies.remove(&key) {
                    false
                } else {
                    r.store.state.obtained_trophies.insert(key);
                    true
                };
                let _ = r.store.save();
                if added && r.store.state.auto_unmask_completed {
                    u.set_status_banner(
                        "Trophée coché — éléments liés automatiquement adaptés et prévisions recalculées.".into(),
                    );
                }
                r.sync_ui(&u);
            }
        });
    }
    {
        let rt_c = rt.clone();
        let ui_w = ui.as_weak();
        ui.on_toggle_trophy_reveal(move |id: SharedString| {
            if let Some(u) = ui_w.upgrade() {
                let mut r = rt_c.borrow_mut();
                r.spoilers.toggle_trophy(&id);
                r.sync_ui(&u);
            }
        });
    }
    {
        let rt_c = rt.clone();
        let ui_w = ui.as_weak();
        ui.on_cycle_trophy_howto(move |id: SharedString| {
            if let Some(u) = ui_w.upgrade() {
                let mut r = rt_c.borrow_mut();
                let key = id.to_string();
                let cur = r.trophy_levels.get(&key).copied().unwrap_or(SpoilerLevel::Hidden);
                let next = cur.next();
                if next == SpoilerLevel::Hidden {
                    r.trophy_levels.remove(&key);
                } else {
                    r.trophy_levels.insert(key, next);
                }
                r.sync_ui(&u);
            }
        });
    }
    ui.on_toggle_trophy_missable_filter(wire(|r, _| {
        r.trophy_missable_only = !r.trophy_missable_only;
    }));

    // Build
    {
        let rt_c = rt.clone();
        let ui_w = ui.as_weak();
        ui.on_toggle_style_pref(move |style: SharedString| {
            if let Some(u) = ui_w.upgrade() {
                let mut r = rt_c.borrow_mut();
                r.store.push_undo_snapshot();
                let s = style.to_string();
                if let Some(pos) = r.store.state.preferred_styles.iter().position(|x| x == &s) {
                    r.store.state.preferred_styles.remove(pos);
                } else {
                    r.store.state.preferred_styles.push(s);
                }
                let _ = r.store.save();
                r.sync_ui(&u);
            }
        });
    }
    {
        let rt_c = rt.clone();
        let ui_w = ui.as_weak();
        ui.on_toggle_online_meta(move |online: bool| {
            if let Some(u) = ui_w.upgrade() {
                let mut r = rt_c.borrow_mut();
                r.store.state.build_input.online_meta = online;
                let _ = r.store.save();
                r.sync_ui(&u);
            }
        });
    }
    ui.on_toggle_build_gear_reveal(wire(|r, _| {
        r.spoilers.toggle_build("gear_now");
    }));
    {
        let rt_c = rt.clone();
        let ui_w = ui.as_weak();
        ui.on_apply_build_inputs(move |lvl, vit, att, end, st, dex, res, int_s, fai, weap| {
            if let Some(u) = ui_w.upgrade() {
                let mut r = rt_c.borrow_mut();
                r.store.push_undo_snapshot();
                let bi = &mut r.store.state.build_input;
                bi.level = parse_u16_or(&lvl, bi.level);
                bi.vit = parse_u16_or(&vit, bi.vit);
                bi.att = parse_u16_or(&att, bi.att);
                bi.end = parse_u16_or(&end, bi.end);
                bi.str_stat = parse_u16_or(&st, bi.str_stat);
                bi.dex = parse_u16_or(&dex, bi.dex);
                bi.res = parse_u16_or(&res, bi.res);
                bi.int_stat = parse_u16_or(&int_s, bi.int_stat);
                bi.fai = parse_u16_or(&fai, bi.fai);
                bi.current_weapon = weap.to_string();
                let _ = r.store.save();
                u.set_status_banner("Conseils de build recalculés et sauvegardés.".into());
                r.sync_ui(&u);
            }
        });
    }

    // Prévisions / Boss souls / NG+
    {
        let rt_c = rt.clone();
        let ui_w = ui.as_weak();
        ui.on_toggle_boss_soul_reveal(move |id: SharedString| {
            if let Some(u) = ui_w.upgrade() {
                let mut r = rt_c.borrow_mut();
                r.spoilers.toggle_boss_soul(&id);
                r.sync_ui(&u);
            }
        });
    }
    {
        let rt_c = rt.clone();
        let ui_w = ui.as_weak();
        ui.on_toggle_ng_checklist(move |id: SharedString| {
            if let Some(u) = ui_w.upgrade() {
                let mut r = rt_c.borrow_mut();
                r.store.push_undo_snapshot();
                let key = id.to_string();
                if !r.store.state.ng_checklist_checked.remove(&key) {
                    r.store.state.ng_checklist_checked.insert(key);
                }
                let _ = r.store.save();
                r.sync_ui(&u);
            }
        });
    }

    // Lore
    {
        let rt_c = rt.clone();
        let ui_w = ui.as_weak();
        ui.on_toggle_lore_seen(move |id: SharedString| {
            if let Some(u) = ui_w.upgrade() {
                let mut r = rt_c.borrow_mut();
                r.store.push_undo_snapshot();
                let key = id.to_string();
                if !r.store.state.seen_lore_ids.remove(&key) {
                    r.store.state.seen_lore_ids.insert(key);
                }
                let _ = r.store.save();
                r.sync_ui(&u);
            }
        });
    }
    ui.on_toggle_lore_detail_mode(wire(|r, _| {
        r.lore_detail_mode = !r.lore_detail_mode;
    }));

    // Profil & Export / Import sécurisé
    {
        let rt_c = rt.clone();
        let ui_w = ui.as_weak();
        ui.on_set_console(move |c: SharedString| {
            if let Some(u) = ui_w.upgrade() {
                let mut r = rt_c.borrow_mut();
                r.store.push_undo_snapshot();
                r.store.state.console = c.to_string();
                let _ = r.store.save();
                r.sync_ui(&u);
            }
        });
    }
    ui.on_toggle_ps_plus(wire(|r, _| {
        r.store.push_undo_snapshot();
        r.store.state.has_ps_plus = !r.store.state.has_ps_plus;
        let _ = r.store.save();
    }));
    ui.on_toggle_coop_help(wire(|r, _| {
        r.store.push_undo_snapshot();
        r.store.state.has_coop_help = !r.store.state.has_coop_help;
        let _ = r.store.save();
    }));
    ui.on_toggle_auto_unmask(wire(|r, _| {
        r.store.push_undo_snapshot();
        r.store.state.auto_unmask_completed = !r.store.state.auto_unmask_completed;
        let _ = r.store.save();
    }));
    {
        let rt_c = rt.clone();
        let ui_w = ui.as_weak();
        ui.on_apply_hours_played(move |h: SharedString| {
            if let Some(u) = ui_w.upgrade() {
                let mut r = rt_c.borrow_mut();
                if let Ok(val) = h.trim().replace(',', ".").parse::<f32>() {
                    r.store.push_undo_snapshot();
                    r.store.state.hours_played = val.max(0.0);
                    let _ = r.store.save();
                    u.set_status_banner("Heures enregistrées et prévisions recalculées.".into());
                } else {
                    u.set_status_banner("Nombre d'heures invalide.".into());
                }
                r.sync_ui(&u);
            }
        });
    }
    ui.on_do_export_clipboard(wire(|r, u| match r.store.export_to_json() {
        Ok(json) => {
            u.set_export_import_text(json.into());
            u.set_status_banner(
                "Export prêt dans le champ ci-dessous (copie-le pour le transférer vers ton autre appareil).".into(),
            );
        }
        Err(e) => u.set_status_banner(e.into()),
    }));
    {
        let rt_c = rt.clone();
        let ui_w = ui.as_weak();
        ui.on_do_preview_import(move |raw: SharedString| {
            if let Some(u) = ui_w.upgrade() {
                let mut r = rt_c.borrow_mut();
                match StateStore::preview_import_json(&raw) {
                    Ok(preview) => {
                        u.set_import_preview_summary(preview.summary.into());
                        r.pending_import = Some(preview.state);
                        u.set_import_confirm_visible(true);
                    }
                    Err(e) => {
                        u.set_status_banner(format!("Import refusé : {e}").into());
                    }
                }
            }
        });
    }
    ui.on_do_confirm_import(wire(|r, u| {
        u.set_import_confirm_visible(false);
        if let Some(imported) = r.pending_import.take() {
            match r.store.confirm_import(imported) {
                Ok(()) => u.set_status_banner(
                    "Sauvegarde importée (une copie de secours de l'ancienne a été conservée).".into(),
                ),
                Err(e) => u.set_status_banner(e.into()),
            }
        }
    }));
    ui.on_do_cancel_import(wire(|r, u| {
        r.pending_import = None;
        u.set_import_confirm_visible(false);
        u.set_status_banner("Import annulé — ta progression n'a pas été modifiée.".into());
    }));

    ui.run().map_err(|e| format!("Erreur d'exécution UI : {e}"))
}
