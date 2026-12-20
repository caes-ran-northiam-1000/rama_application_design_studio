# Rama Application Design & Brief Studio

A source-first macOS desktop workspace for preparing rigorous application design and delivery briefs. It uses PySide6 (Qt for Python), a continuous scrollable form, an adaptive guided experience, searchable pop-up choice makers, versioned local project files, and review-before-save Markdown export.

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [Building](#building)
- [Workflow](#workflow)
- [Project Structure](#project-structure)
- [Data Storage](#data-storage)
- [Configuration](#configuration)
- [Architecture](#architecture)
- [Testing](#testing)
- [Keyboard Shortcuts](#keyboard-shortcuts)
- [Design Brief Coverage](#design-brief-coverage)

## Overview

Rama Application Design & Brief Studio is a professional tool for creating comprehensive application design briefs. It provides a structured, guided approach to documenting product decisions across all phases of development—from initial concept to delivery and governance.

### Key Characteristics

- **Source-first**: Native PySide6 desktop application
- **Guided experience**: Adaptive guided mode vs. full detail mode
- **Versioned projects**: JSON-based project files with versioning
- **Markdown export**: Review-before-save brief generation
- **Conditional prompts**: Dynamic questions based on product type
- **Platform filtering**: Mobile/desktop-specific option filtering
- **Theme support**: System, Light, and Dark themes
- **Zoom support**: Adjustable UI scaling (80% to 140%)

## Features

### Form & Navigation

- **Continuous scrollable form**: Single-page form with section navigation
- **Section navigator**: Quick jump to any section
- **Search**: Full-form search capability
- **Guided/All details modes**: Toggle between core decisions and full planning surface
- **Conditional prompts**: Questions appear based on selected platforms and capabilities

### Input & Selection

- **Searchable pop-up choice makers**: Type-ahead selection for long option lists
- **Suggested starting points**: Pre-populated answers that can be edited
- **Custom answers**: Add custom values when suggestions don't fit
- **Hover guidance**: Tooltips explain field purposes
- **Provisional marking**: Suggested answers marked as provisional in briefs

### Project Management

- **Versioned JSON projects**: Local project files with version tracking
- **Save/Reopen**: Save progress and resume later
- **Blank field handling**: Unresolved decisions remain blank (not filled with assumptions)

### Export

- **Markdown export**: Generate formatted briefs
- **Review before save**: Preview before saving to file
- **Copy to clipboard**: Direct clipboard export option

### Appearance

- **Three themes**: System, Light, Dark
- **Layered neutral surfaces**: Clean, professional appearance
- **Clear focus states**: Accessible focus indicators
- **Restrained blue accents**: Professional color scheme
- **Zoom control**: 80% to 140% scaling, remembered between launches

## Prerequisites

- **Python**: 3.10 or higher
- **PySide6**: 6.6 or higher
- **macOS**: Apple Silicon (arm64) for packaged builds

## Installation

### From Source

```bash
cd rama_application_design_studio
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python3 main.py
```

### Dependencies

The lightweight `requirements.txt` includes PySide6 essentials.

## Quick Start

### Create a New Project

1. Launch the application
2. Click "New" or press `⌘N`/`Ctrl+N`
3. Choose between "Guided" or "All details" mode
4. Select your theme preference
5. Begin filling out the form

### Save a Project

1. Click "Save" or press `⌘S`/`Ctrl+S`
2. Choose a location and filename
3. The project is saved as versioned JSON

### Export a Brief

1. Click "Export" or press `⌘E`/`Ctrl+E`
2. Review the rendered Markdown preview
3. Save or copy to clipboard

## Building

### Build the macOS App

On an Apple Silicon Mac:

```bash
cd rama_application_design_studio
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-build.txt
./build_macos.sh
```

The bundle is written to `dist/Application Design & Brief Studio.app`.

### Build Requirements

- **requirements-build.txt**: Adds PyInstaller to the normal PySide6 dependencies
- **Icon generation**: The build generates the macOS icon from `assets/brand/app_icon.svg`
- **Data location**: Packaged app stores projects and exports in `~/Library/Application Support/Rama ADB Studio/`

### Target Platform

The packaged build targets Apple Silicon (`arm64`).

## Workflow

### Mode Selection

- **Guided mode**: Start with core decisions; ideal for initial planning
- **All details mode**: Full planning surface; comprehensive documentation

### Form Navigation

- Use the **section navigator** or **search** to move through the form
- The form stays full width for efficient navigation
- **Export** opens a rendered brief preview before saving

### Filling Fields

- Choose a **suggested starting point**, edit it, or add a **custom answer**
- Suggestions remain marked as **provisional** in the generated brief
- **Hover** over fields for purpose and guidance
- **Blank fields** remain unresolved decisions (not filled with assumptions)

### Platform Selection

- Select **Mobile application** or **Desktop application** to filter options
- Incompatible platform, delivery, distribution, and framework choices become unavailable
- Checked/chosen values stay in the local project and become available again when product type changes
- Unavailable choices are omitted from the brief until relevant

### Conditional Prompts

- Conditional prompts appear for:
  - Selected platforms
  - AI capabilities
  - SaaS features
  - Payment needs
- The form does not assume these capabilities apply to every product

### Theme Selection

- Choose **System**, **Light**, or **Dark** appearance
- Both themes use layered neutral surfaces, clear focus states, and restrained blue accents

### Zoom Control

- Use the top-bar **− / +** buttons or keyboard shortcuts
- Zoom from 80% to 140%
- Zoom is remembered between launches

## Project Structure

```
rama_application_design_studio/
├── main.py                         # Source-tree application entry point
├── requirements.txt                # Lightweight PySide6 Essentials dependency
├── requirements-build.txt          # Build dependencies (adds PyInstaller)
├── README.md
├── .env.example                    # Configuration placeholder; no secrets needed
├── Application Design & Brief Studio.spec  # PyInstaller spec
├── build_macos.sh                  # macOS build script
├── application_design_brief_studio/
│   ├── main.py                     # QApplication startup
│   ├── config.py                   # Identity and workspace paths
│   ├── catalog.py                  # Editable option catalogs
│   ├── schema.py                   # Form sections and field definitions
│   ├── utils.py                    # Shared helpers
│   ├── models/
│   │   └── project.py              # Versioned project document
│   ├── services/
│   │   ├── brief_export.py         # Markdown generation
│   │   └── project_store.py        # JSON persistence
│   └── ui/
│       └── main_window.py          # PySide6 interface
├── projects/                       # Local project JSON files
├── exports/                        # Generated Markdown briefs
├── assets/                         # Icons and brand assets
│   └── brand/
│       ├── app_icon.svg            # Source icon artwork
│       └── app_icon.icns           # Generated macOS icon
├── build/                          # Build output directory
├── dist/                           # Packaged app output
└── tests/                          # Interaction checks
```

## Data Storage

### Local Data

- **Projects**: `projects/` directory (local JSON files)
- **Exports**: `exports/` directory (generated Markdown)
- **Packaged app data**: `~/Library/Application Support/Rama ADB Studio/`

### Data Format

Projects are stored as versioned JSON with schema validation.

### Git Ignore

Both `projects/` and `exports/` directories are ignored by Git by default.

### Configuration

Add `.env` only if future local configuration is introduced. Do not place secrets in project briefs.

## Configuration

### Environment Variables

Add `.env` file for future local configuration (currently no secrets required).

Example `.env`:
```env
# No secrets required for current features
# Future configuration options may be added here
```

## Architecture

### Components

| Module | Purpose |
|--------|---------|
| `main.py` | Application entry point |
| `config.py` | Identity and workspace paths |
| `catalog.py` | Editable option catalogs |
| `schema.py` | Form sections and field definitions |
| `utils.py` | Shared helper functions |
| `models/project.py` | Versioned project document model |
| `services/brief_export.py` | Markdown generation service |
| `services/project_store.py` | JSON persistence service |
| `ui/main_window.py` | PySide6 main window |

### Data Flow

1. User inputs data via form
2. Form state managed by `models/project.py`
3. Projects persisted via `services/project_store.py`
4. Briefs generated via `services/brief_export.py`
5. UI rendered by `ui/main_window.py`

### Schema

The form schema defines:
- Sections and their order
- Fields within each section
- Field types (text, choice, multi-choice, etc.)
- Conditional visibility rules
- Validation rules

## Testing

### Run Interaction Checks

```bash
QT_QPA_PLATFORM=offscreen python -m unittest discover -s tests -v
```

### Test Coverage

The checks cover:
- Project migration and custom values
- Every schema field
- Both detail modes (Guided and All details)
- Conditional prompts
- Mobile/desktop option filtering
- Theme selection
- Brief export

### Limitations

Tests do not package or compile the application.

## Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `⌘N` / `Ctrl+N` | New project |
| `⌘O` / `Ctrl+O` | Open project |
| `⌘S` / `Ctrl+S` | Save project |
| `⌘E` / `Ctrl+E` | Export brief |
| `⌘=` / `Ctrl+=` | Zoom in |
| `⌘-` / `Ctrl+-` | Zoom out |
| `⌘0` / `Ctrl+0` | Reset zoom |

## Design Brief Coverage

The planner covers the following areas:

### Product Definition
- Product name and description
- Product type (mobile/desktop)
- Target platforms
- Primary users

### Users and Evidence
- User personas
- User research
- Evidence sources
- Validation approach

### Scope and Acceptance
- Feature scope
- MVP definition
- Acceptance criteria
- Success metrics

### Architecture
- System architecture
- Technology stack
- Component design
- Integration points

### Data
- Data model
- Data storage
- Data flow
- Privacy considerations

### Experience Design
- UX principles
- UI design system
- Accessibility requirements
- User flows

### Accessibility
- WCAG compliance level
- Screen reader support
- Keyboard navigation
- Color contrast

### Privacy and Security
- Data protection
- Security measures
- Compliance requirements
- Privacy policy

### Integrations and AI
- Third-party integrations
- AI capabilities
- Model selection
- AI governance

### Platform Capabilities
- Platform-specific features
- Native vs. cross-platform
- Performance requirements
- Offline support

### Operations
- Deployment strategy
- Monitoring and logging
- Error handling
- Support process

### Verification
- Testing strategy
- Quality assurance
- Performance testing
- Security testing

### Release
- Release strategy
- Rollout plan
- Version management
- Release notes

### Governance
- Decision-making process
- Stakeholder management
- Change management
- Documentation standards

### Risks
- Technical risks
- Business risks
- Mitigation strategies
- Contingency plans

### Approvals
- Approval process
- Stakeholder sign-off
- Governance checklist
- Launch criteria

### Note on Regulatory Compliance

Regulatory applicability and targets need confirmation by responsible specialists for each project. The studio provides fields to document these decisions but does not provide legal or regulatory guidance.

## License

[Add license information here]

## Contributing

[Add contributing guidelines here]
