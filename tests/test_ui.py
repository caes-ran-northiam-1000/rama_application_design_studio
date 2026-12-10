"""Offscreen interaction checks for the continuous Qt brief studio."""
import tempfile
import unittest
from pathlib import Path

from PySide6.QtCore import QSettings, QTimer
from PySide6.QtWidgets import QApplication

from application_design_brief_studio.schema import SECTIONS
from application_design_brief_studio.services.project_store import load_project, save_project
from application_design_brief_studio.models import ProjectDocument
from application_design_brief_studio.ui.main_window import (ADVANCED_KEYS, DARK_STYLE, LIGHT_STYLE,
                                                            BriefPreviewDialog, CheckableComboBox,
                                                            MultiSelectPopup, SearchPickerComboBox,
                                                            SingleSelectPopup, Studio)


class StudioInteractionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])
        cls.app.setQuitOnLastWindowClosed(False)

    def setUp(self):
        self.user_settings = QSettings("Rama", "ADBStudio")
        self.saved_settings = {key: self.user_settings.value(key)
                               for key in ("zoom_percent", "appearance", "experience_mode",
                                           "window/geometry", "window/workspace_splitter")
                               if self.user_settings.contains(key)}
        self.window = Studio()
        self.original_zoom = self.window.zoom_percent

    def tearDown(self):
        self.window.dirty = False
        self.window.close()
        self.app.processEvents()
        for key in ("zoom_percent", "appearance", "experience_mode",
                    "window/geometry", "window/workspace_splitter"):
            if key in self.saved_settings:
                self.user_settings.setValue(key, self.saved_settings[key])
            else:
                self.user_settings.remove(key)
        self.user_settings.sync()

    def test_every_schema_field_has_a_control_and_sections_are_continuous(self):
        specs = [spec for _, _, fields in SECTIONS for spec in fields]
        self.assertEqual(set(self.window.controls), {spec["key"] for spec in specs})
        self.assertEqual(len(self.window.section_cards), len(SECTIONS))
        self.assertEqual(len(self.window.nav_items), len(SECTIONS))
        self.assertEqual(len(self.window.controls), 124)

    def test_guided_and_all_details_visibility_preserves_values(self):
        hidden_key = "test_matrix"
        self.assertIn(hidden_key, ADVANCED_KEYS)
        value = {"choice": "Recommended · Include representative devices and states",
                 "custom": "", "detail": "Keep this detail", "recommended": True}
        self.window.controls[hidden_key].set_value(value)
        self.window._apply_experience_mode("Guided")
        self.assertTrue(self.window.controls[hidden_key].isHidden())
        self.window._apply_experience_mode("All details")
        self.assertFalse(self.window.controls[hidden_key].isHidden())
        self.assertEqual(self.window.controls[hidden_key].value()["detail"], "Keep this detail")

    def test_mobile_desktop_and_general_options_toggle_without_losing_values(self):
        platforms = self.window.controls["platforms"].control
        surfaces = self.window.controls["surfaces"].control
        deployments = self.window.controls["deployment"].control
        client = self.window.controls["client_technology"].control
        platforms.set_selected(["iOS", "macOS"])
        surfaces.set_selected(["Native mobile app", "Native desktop app"])
        deployments.set_selected(["Apple App Store", "Mac App Store"])
        client.setCurrentText("Electron")

        self.window.product_type.setCurrentText("Mobile application")
        self.app.processEvents()
        self.assertFalse(self._enabled(platforms, "macOS"))
        self.assertTrue(self._enabled(platforms, "API / headless service"))
        self.assertFalse(self._enabled(surfaces, "Native desktop app"))
        self.assertFalse(self._enabled(deployments, "Mac App Store"))
        self.assertFalse(client.model().item(client.findText("Electron")).isEnabled())
        self.assertEqual(platforms.selected_values(), ["iOS", "macOS"])
        brief_values = self.window.values_for_brief()
        self.assertEqual(brief_values["platforms"]["selected"], ["iOS"])
        self.assertEqual(brief_values["surfaces"]["selected"], ["Native mobile app"])
        self.assertEqual(brief_values["deployment"]["selected"], ["Apple App Store"])
        self.assertNotIn("client_technology", brief_values)
        self.assertIn("macOS", self.window.values()["platforms"]["selected"])

        self.window.product_type.setCurrentText("Desktop application")
        self.app.processEvents()
        self.assertFalse(self._enabled(platforms, "iOS"))
        self.assertFalse(self._enabled(surfaces, "Native mobile app"))
        self.assertFalse(self._enabled(deployments, "Apple App Store"))
        self.assertTrue(client.model().item(client.findText("Electron")).isEnabled())

        self.window.product_type.setCurrentText("Application")
        self.app.processEvents()
        self.assertTrue(self._enabled(platforms, "macOS"))
        self.assertTrue(self._enabled(platforms, "iOS"))
        self.assertTrue(self._enabled(surfaces, "Native desktop app"))
        self.assertTrue(self._enabled(surfaces, "Native mobile app"))

    @staticmethod
    def _enabled(control, option):
        index = control.option_names().index(option)
        return control.source_model.item(index).isEnabled()

    def test_ai_saas_and_platform_prompts_follow_their_triggers(self):
        self.window.controls["ai_capability"].control.set_selected(["LLM text generation"])
        self.window.controls["product_category"].control.setCurrentText("SaaS")
        self.window._update_conditional_fields()
        self.app.processEvents()
        for key in ("ai_execution", "ai_data", "ai_safeguards", "saas_capabilities"):
            self.assertNotIn(key, self.window._conditional_hidden)
        self.window.controls["platforms"].control.set_selected(["Android"])
        self.window._update_conditional_fields()
        self.app.processEvents()
        self.assertNotIn("android_config", self.window._conditional_hidden)
        self.assertIn("ios_config", self.window._conditional_hidden)

    def test_custom_answers_round_trip_through_project_file(self):
        field = self.window.controls["problem"]
        field.control.setCurrentText("Other / Custom")
        field.custom_input.setText("A specific, custom need")
        field.detail.setPlainText("Validated through interviews")
        value = field.value()
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "custom.json"
            save_project(path, ProjectDocument("Application", {"problem": value}))
            restored = load_project(path)
        self.assertEqual(restored.values["problem"]["custom"], "A specific, custom need")
        self.assertEqual(restored.values["problem"]["detail"], "Validated through interviews")
        self.assertEqual(restored.schema_version, 2)

    def test_theme_modes_apply_matching_palette_styles(self):
        zoom = self.window.zoom_percent
        self.window._apply_theme("Dark", animate=False)
        self.assertEqual(self.window.styleSheet(), self.window._scaled_stylesheet(DARK_STYLE, zoom))
        self.window._apply_theme("Light", animate=False)
        self.assertEqual(self.window.styleSheet(), self.window._scaled_stylesheet(LIGHT_STYLE, zoom))
        self.window._apply_theme("System", animate=False)
        self.assertIn(self.window.styleSheet(), (self.window._scaled_stylesheet(DARK_STYLE, zoom),
                                                  self.window._scaled_stylesheet(LIGHT_STYLE, zoom)))

    def test_zoom_scales_the_interface_and_is_bounded(self):
        self.window.resize(900, 700)
        self.window.show()
        self.app.processEvents()
        self.window.workspace_splitter.setSizes([238, 660])
        self.window.set_zoom(115)
        self.assertEqual(self.window.zoom_display.text(), "115%")
        self.assertEqual(self.window.settings.value("zoom_percent", type=int), 115)
        self.window.set_zoom(200)
        self.assertEqual(self.window.zoom_percent, 140)
        self.app.processEvents()
        self.assertLessEqual(self.window.form_page.width(), self.window.form_scroll.viewport().width())
        self.assertEqual(self.window.form_scroll.horizontalScrollBar().maximum(), 0)
        self.window.set_zoom(5)
        self.assertEqual(self.window.zoom_percent, 80)

    def test_form_choices_use_searchable_popup_selectors_and_main_has_no_preview(self):
        self.assertIsInstance(self.window.controls["product_category"].control, SearchPickerComboBox)
        self.assertFalse(self.window.controls["product_category"].control.isEditable())
        self.assertIsInstance(self.window.controls["platforms"].control, CheckableComboBox)
        self.assertFalse(hasattr(self.window, "preview_panel"))
        self.assertFalse(hasattr(self.window, "preview_button"))
        dialog = BriefPreviewDialog("# Example brief\n\n## Review\n\nReady.", lambda: False)
        self.assertIn("Example brief", dialog.document_view.toPlainText())
        dialog.close()

    def test_single_choice_popup_selects_search_result(self):
        combo = self.window.controls["product_category"].control
        selected = "Education"

        def choose():
            popup = combo._selection_popup
            self.assertIsInstance(popup, SingleSelectPopup)
            popup._filter("educ")
            index = combo.findText(selected)
            item = next(popup.list.item(i) for i in range(popup.list.count())
                        if popup.list.item(i).data(256) == index)
            popup._choose(item)

        QTimer.singleShot(80, choose)
        combo.showPopup()
        self.assertEqual(combo.currentText(), selected)

    def test_multi_choice_popup_commits_row_selections(self):
        combo = self.window.controls["platforms"].control
        selected = "iOS"

        def choose():
            popup = combo._selection_popup
            self.assertIsInstance(popup, MultiSelectPopup)
            item = next(popup.list.item(i) for i in range(popup.list.count())
                        if popup.list.item(i).data(256) == selected)
            popup._toggle_row(item)
            popup._commit()

        QTimer.singleShot(80, choose)
        combo.showPopup()
        self.assertIn(selected, combo.selected_values())


if __name__ == "__main__":
    unittest.main()
