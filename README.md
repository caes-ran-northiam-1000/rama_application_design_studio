# Rama Application Design & Brief Studio

A source-first macOS desktop workspace for preparing rigorous application design and delivery briefs. It uses PySide6 (Qt for Python), a continuous scrollable form, an adaptive guided experience, searchable pop-up choice makers, versioned local project files, and review-before-save Markdown export.

## Run from source

```bash
cd ~/Downloads/rama_adb_studio
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python3 main.py
```

No compilation or packaging is performed by this project setup.

## Build the macOS app

On an Apple Silicon Mac, create the source environment once and build the app bundle:

```bash
cd ~/Downloads/rama_adb_studio
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-build.txt
./build_macos.sh
```

The bundle is written to `dist/Application Design & Brief Studio.app`. The build generates the macOS icon from `assets/brand/app_icon.svg`; source icon artwork and the `.icns` file are kept in `assets/brand/`. Projects and exports created by the packaged app are stored in `~/Library/Application Support/Rama ADB Studio/`, outside the app bundle.

The packaged build targets Apple Silicon (`arm64`). `requirements-build.txt` adds PyInstaller to the app's normal PySide6 runtime dependency.

## Project layout

```text
rama_adb_studio/
├── main.py                         # Source-tree application entry point
├── requirements.txt                # Lightweight PySide6 Essentials dependency
├── README.md
├── .env.example                    # Configuration placeholder; no secrets needed
├── application_design_brief_studio/
│   ├── main.py                     # QApplication startup
│   ├── config.py                   # Identity and workspace paths
│   ├── catalog.py                  # Editable option catalogs
│   ├── schema.py                   # Form sections and field definitions
│   ├── utils.py                    # Shared helpers
│   ├── models/project.py           # Versioned project document
│   ├── services/
│   │   ├── brief_export.py         # Markdown generation
│   │   └── project_store.py        # JSON persistence
│   └── ui/main_window.py           # PySide6 interface
├── projects/                       # Local project JSON files
└── exports/                        # Generated Markdown briefs
```

## Workflow

- Start in **Guided** mode for the core decisions; choose **All details** when the project needs the full planning surface. Hidden answers remain in the project.
- Choose **System**, **Light**, or **Dark** appearance. Both themes use layered neutral surfaces, clear focus states and restrained blue accents.
- Use the section navigator or search to move through the one-page form. The form stays full width; **Export** opens a rendered brief preview before you save or copy the Markdown.
- Use the top-bar **− / +** buttons or their keyboard shortcuts to zoom from 80% to 140%. Zoom is remembered between launches.
- Choose a suggested starting point, edit it, or add a custom answer. Suggestions remain marked as provisional in the generated brief. Hover over a field or choice for its purpose and guidance.
- Select **Mobile application** or **Desktop application** to make incompatible platform, delivery, distribution and client framework choices unavailable. Their checked or chosen values stay in the local project and become available again when the product type changes; unavailable choices are omitted from the brief until relevant.
- Conditional prompts appear for the selected platforms, AI capabilities, SaaS features and payment needs. The form does not assume these capabilities apply to every product.
- Save and reopen a project as versioned JSON. Export a reviewable Markdown brief at any time. Blank fields remain unresolved decisions rather than being filled with assumptions.
- Keyboard shortcuts: `⌘/Ctrl+N` new, `⌘/Ctrl+O` open, `⌘/Ctrl+S` save, `⌘/Ctrl+E` export.

The planner covers product definition, users and evidence, scope and acceptance, architecture, data, experience design, accessibility, privacy and security, integrations and AI, platform capabilities, operations, verification, release, governance, risks, and approvals. Regulatory applicability and targets still need confirmation by the responsible specialists for each project.

## Run the interaction checks

```bash
QT_QPA_PLATFORM=offscreen python -m unittest discover -s tests -v
```

The checks cover project migration and custom values, every schema field, both detail modes, conditional prompts, mobile/desktop option filtering, theme selection, and brief export. They do not package or compile the application.

## Local data

Project JSON and exported Markdown are stored locally in `projects/` and `exports/` by default. Add `.env` only if future local configuration is introduced; do not place secrets in project briefs. Both directories are ignored by Git by default.

