use super::Dialog;

/// Help ▸ About: the app, its contributors and the AI models that helped. The credits are compiled
/// in (`crate::credits`, docs/contributors.md).
///
/// DoeringCraft: a modified version of GridCraft, so the About tab shows no ArtCraft marks, no
/// community links and no project pages; it names the origin in plain text, and the Contributors
/// and Models tabs keep the credits. The labels go through the interface language.
pub(super) fn about(ui: &mut egui::Ui, d: &mut Dialog) {
    let lang = crate::i18n::current(ui.ctx());
    ui.horizontal(|ui| {
        for tab in ["About", "Contributors", "Models"] {
            if ui.selectable_label(d.tab == tab, lang.tr(tab)).clicked() {
                d.tab = tab.to_string();
            }
        }
    });
    ui.separator();
    match d.tab.as_str() {
        "Contributors" => crate::credits::contributors_ui(ui),
        "Models" => crate::credits::models_ui(ui),
        _ => {
            ui.heading(crate::channel::name());
            ui.label(format!("{} {}", lang.tr("Version"), crate::channel::version()));
            if let Some(commit) = crate::channel::commit() {
                ui.label(egui::RichText::new(lang.tr_fill("Built from {commit}", &[("commit", commit)])).small());
            }
            ui.add_space(4.0);
            ui.label(lang.tr("A spreadsheet for the Doering Dashboard."));
            ui.label(lang.tr("Based on GridCraft (open source, MIT OR Apache-2.0)."));
        }
    }
}
