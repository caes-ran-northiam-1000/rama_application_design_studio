"""Declarative form schema for the application design brief."""

from .catalog import CHOICES, CHECKS

def field(key: str, label: str, kind: str = "text", options: list[str] | None = None,
          default: str = "", height: int = 3, help_text: str = "") -> dict:
    return dict(key=key, label=label, kind=kind, options=options or [], default=default,
                height=height, help=help_text)


SECTIONS: list[tuple[str, str, list[dict]]] = [
    ("01", "Product definition", [
        field("product_name", "Product / application name", "line", default="Untitled product"),
        field("brief_owner", "Brief owner and decision-maker", "line"),
        field("version_status", "Brief version / status", "line", default="v0.1 · Draft"),
        field("executive_summary", "Executive summary", "text", height=4, help_text="What is being built, for whom, and why now? Keep it concise."),
        field("product_category", "Product category", "combo", CHOICES["Product category"]),
        field("product_stage", "Product stage", "combo", CHOICES["Product stage"]),
        field("business_model", "Business / funding model", "combo", CHOICES["Business model"]),
        field("saas_capabilities", "SaaS and subscription capabilities", "checks", ["Organization and team accounts", "Plans and entitlements", "Subscription lifecycle", "Invoices and tax", "Usage metering", "Admin console", "None / not SaaS", "Other / Custom"]),
        field("problem", "Problem statement and current workaround", "text", height=4),
        field("vision", "Product vision and differentiated value", "text", height=4),
        field("constraints", "Known constraints, assumptions and non-goals", "text", height=4),
    ]),
    ("02", "Users & evidence", [
        field("audiences", "Primary and secondary audiences", "text", height=4),
        field("personas", "User roles, permissions and needs", "text", height=5),
        field("contexts", "Usage contexts, devices and environment", "text", height=4),
        field("journey", "Current journey and pain points", "text", height=5),
        field("research", "Research evidence and validation plan", "text", height=5),
        field("research_methods", "Research methods to use", "checks", CHECKS["User research methods"]),
        field("outcomes", "Desired outcomes", "checks", CHECKS["Product outcomes"]),
        field("success_metrics", "Success metrics with baseline, target and owner", "text", height=5),
        field("guardrail_metrics", "Guardrail metrics / harms to avoid", "text", height=3),
    ]),
    ("03", "Scope & requirements", [
        field("must", "Must-have capabilities (one per line)", "text", height=7),
        field("should", "Should-have capabilities", "text", height=5),
        field("could", "Could-have / future roadmap", "text", height=5),
        field("out_scope", "Explicitly out of scope", "text", height=4),
        field("functional", "Functional requirements and business rules", "text", height=7),
        field("nonfunctional", "Non-functional requirements", "text", height=5),
        field("journey_states", "Required journey and edge states", "checks", CHECKS["Core journey states"]),
        field("acceptance", "Acceptance criteria (observable, testable outcomes)", "text", height=7),
        field("open_questions", "Open questions requiring a decision", "text", height=5),
    ]),
    ("04", "Platform & architecture", [
        field("surfaces", "Product surfaces / delivery form", "checks", CHOICES["Delivery form"]),
        field("platforms", "Target platforms and operating systems", "checks", CHOICES["Platforms"]),
        field("platform_versions", "Minimum / supported OS, browser and device versions", "text", height=4),
        field("device_matrix", "Device, screen-size and hardware matrix", "text", height=4),
        field("android_config", "Android platform guidance", "text", height=3),
        field("ios_config", "iOS / iPadOS platform guidance", "text", height=3),
        field("desktop_config", "Desktop platform guidance", "text", height=3),
        field("client_technology", "Client framework / language", "combo", CHOICES["Client technology"]),
        field("backend_shape", "Backend architecture", "combo", CHOICES["Backend shape"]),
        field("architecture", "Application architecture style", "combo", CHOICES["Architecture style"]),
        field("components", "Key services, modules and system boundaries", "text", height=6),
        field("deployment", "Hosting and deployment targets", "checks", CHOICES["Deployment environment"]),
        field("environments", "Environments, configuration and secrets strategy", "text", height=4),
        field("decisions", "Architecture decisions, rationale and alternatives", "text", height=6),
        field("technical_unknowns", "Technical spikes / unknowns to resolve", "text", height=4),
    ]),
    ("05", "Information & data", [
        field("content_model", "Core entities, fields, ownership and relationships", "text", height=7),
        field("data_sources", "Data sources, producers and consumers", "text", height=5),
        field("storage", "Storage technologies", "checks", CHOICES["Storage"]),
        field("sync", "Connectivity and synchronization model", "checks", CHOICES["Sync behavior"] + CHOICES["Connectivity"]),
        field("data_lifecycle", "Creation, update, retention, archive and deletion lifecycle", "text", height=5),
        field("data_quality", "Validation, consistency, deduplication and migration", "text", height=5),
        field("data_sensitivity", "Data classification / sensitivity", "checks", CHOICES["Data sensitivity"]),
        field("data_residency", "Data residency / processing region", "combo", CHOICES["Data residency"]),
        field("backup", "Backup, restore, export and portability", "text", height=4),
        field("retention", "Retention periods and deletion guarantees", "text", height=4),
    ]),
    ("06", "Experience & visual design", [
        field("design_principles", "Experience principles and design goals", "text", height=5),
        field("design_language", "Design language / platform conventions", "combo", CHOICES["Design language"]),
        field("visual_direction", "Visual direction", "combo", CHOICES["Visual direction"]),
        field("brand", "Brand assets, color, typography, icon and imagery direction", "text", height=5),
        field("theme", "Theme and appearance behavior", "combo", CHOICES["Theme behavior"]),
        field("navigation", "Navigation model", "combo", CHOICES["Navigation model"]),
        field("content_structure", "Primary content structures", "checks", CHOICES["Content structure"]),
        field("screen_inventory", "Screen / view inventory: purpose, key content, actions, states", "text", height=9),
        field("interaction", "Interaction patterns, gestures, shortcuts and feedback", "text", height=5),
        field("responsive", "Responsive / adaptive layout and orientation rules", "text", height=5),
        field("motion", "Motion direction", "checks", CHOICES["Motion"]),
        field("content_tone", "Content voice, terminology and writing rules", "text", height=4),
        field("design_deliverables", "Design deliverables and prototype fidelity", "text", height=4),
    ]),
    ("07", "Accessibility & localization", [
        field("accessibility_target", "Accessibility target(s)", "checks", CHOICES["Accessibility target"]),
        field("accessibility", "Accessibility requirements", "checks", CHECKS["Accessibility practices"]),
        field("accessibility_notes", "Assistive technology / audit notes", "text", height=4),
        field("localization", "Localization scope", "checks", CHOICES["Localization scope"]),
        field("locales", "Initial locales, fallback and translation owner", "text", height=4),
        field("locale_behavior", "Date, time, number, currency, address and unit rules", "text", height=4),
    ]),
    ("08", "Identity, privacy & security", [
        field("account_model", "Account and tenant model", "combo", CHOICES["Account model"]),
        field("identity", "Identity / authentication methods", "checks", CHOICES["Identity methods"]),
        field("authorization", "Roles, permissions, tenancy and authorization rules", "text", height=5),
        field("sessions", "Session, recovery, lockout and account lifecycle", "text", height=4),
        field("security", "Security controls", "checks", CHECKS["Security controls"]),
        field("privacy", "Privacy controls", "checks", CHECKS["Privacy controls"]),
        field("sensitivity", "Sensitive data and threat boundaries", "text", height=5),
        field("compliance", "Applicable regulations, standards, contracts and owner", "text", height=5),
        field("incident", "Security incident, breach and vulnerability handling", "text", height=4),
    ]),
    ("09", "Integrations, AI & automation", [
        field("integrations", "External systems and integration patterns", "checks", CHOICES["Integrations"]),
        field("integration_contracts", "API contracts, versioning, quotas and failure behavior", "text", height=6),
        field("ai_capability", "AI / ML capabilities in scope", "checks", CHOICES["AI capability"]),
        field("ai_execution", "Model execution / provider strategy", "checks", CHOICES["AI execution"]),
        field("ai_data", "AI input/output data policy, consent and retention", "text", height=5),
        field("ai_safeguards", "AI quality, safety and human oversight", "checks", CHECKS["AI safeguards"]),
        field("automation", "Automations, triggers, approvals and auditability", "text", height=5),
        field("ai_evaluation", "Evaluation datasets, thresholds, red-team and monitoring", "text", height=5),
    ]),
    ("10", "Notifications, search & platform capabilities", [
        field("notifications", "Notification channels, consent, preferences and quiet hours", "checks", ["Push notifications", "Email", "In-app inbox", "SMS (critical transactional only)", "None", "Other / Custom"]),
        field("search", "Search, filtering, sorting and saved views", "text", height=4),
        field("files_media", "File, camera, microphone, media and document handling", "text", height=5),
        field("location", "Location, maps, geofencing and background access", "text", height=4),
        field("payments", "Payments, billing, entitlements, refunds and tax", "text", height=5),
        field("device_features", "Device / OS integrations, widgets, share, shortcuts, deep links", "text", height=5),
        field("admin", "Administration, configuration and support tooling", "text", height=5),
        field("import_export", "Import/export formats, validation and size limits", "text", height=4),
    ]),
    ("11", "Quality attributes & operations", [
        field("performance", "Performance priorities", "checks", CHOICES["Performance priority"]),
        field("performance_targets", "Measurable startup, latency, throughput and resource budgets", "text", height=5),
        field("availability", "Availability objective", "combo", CHOICES["Availability target"]),
        field("reliability", "Reliability and recovery practices", "checks", CHECKS["Reliability practices"]),
        field("observability", "Operations and observability", "checks", CHECKS["Observability"]),
        field("scaling", "Capacity assumptions, growth and scaling limits", "text", height=4),
        field("support", "Support and service ownership", "combo", CHOICES["Support model"]),
        field("operations", "Operational runbooks, on-call and incident workflows", "text", height=5),
    ]),
    ("12", "Verification & release", [
        field("quality_strategy", "Verification strategy", "checks", CHECKS["Quality strategy"]),
        field("test_matrix", "Test matrix: platforms, versions, devices, roles and locales", "text", height=5),
        field("release_channels", "Release and distribution channels", "checks", CHOICES["Deployment environment"]),
        field("release_cadence", "Release cadence", "combo", CHOICES["Release cadence"]),
        field("rollout", "Rollout, staged release, migration and rollback plan", "text", height=5),
        field("operations_delivery", "Delivery and release controls", "checks", CHECKS["Delivery operations"]),
        field("definition_done", "Definition of done / sign-off owners", "text", height=5),
        field("documentation", "Required documentation", "checks", CHECKS["Documentation"]),
    ]),
    ("13", "Plan, people & governance", [
        field("team", "Roles, owners, stakeholders and decision rights", "text", height=5),
        field("dependencies", "Dependencies, vendors, approvals and lead times", "text", height=5),
        field("milestones", "Phases, outcomes, deliverables and exit criteria", "text", height=7, default="Discovery — evidence, scope and feasibility\nPrototype — validate critical workflows\nBuild — implement prioritized capabilities\nVerification — quality, security and accessibility\nRelease — staged deployment and support readiness"),
        field("timeline", "Target dates, sequencing and critical path", "text", height=4),
        field("launch_date", "Target launch date", "date"),
        field("budget", "Budget, cost drivers and ongoing operating cost", "text", height=4),
        field("initial_users", "Expected users in first year", "number"),
        field("risks", "Risk register: probability, impact, owner, mitigation", "text", height=6),
        field("governance", "Change control, approvals and decision log", "text", height=4),
        field("vendors", "Procurement, vendor due diligence and exit plan", "text", height=4),
    ]),
]

from .recommendations import COMBO_RECOMMENDATIONS, GUIDED_OPTIONS, MULTI_RECOMMENDATIONS


for _number, _title, _fields in SECTIONS:
    for _spec in _fields:
        if _spec["key"] in GUIDED_OPTIONS:
            _spec["kind"] = "guided"
            _spec["options"] = GUIDED_OPTIONS[_spec["key"]]
            _spec["default"] = _spec["options"][0]
            _spec["recommendation_reason"] = (
                "This is a recommended starting point, not a confirmed requirement. "
                "Choose another option or add project-specific detail whenever you like.")
        if _spec["key"] in COMBO_RECOMMENDATIONS:
            _value, _reason = COMBO_RECOMMENDATIONS[_spec["key"]]
            _spec["default"] = _value
            _spec["recommendation_reason"] = _reason
        if _spec["key"] in MULTI_RECOMMENDATIONS:
            _spec["recommendation"] = MULTI_RECOMMENDATIONS[_spec["key"]]
            _spec["default"] = list(_spec["recommendation"])
        if _spec["key"] in {"android_config", "ios_config"}:
            _spec["kind"] = "guided"
            _spec["options"] = GUIDED_OPTIONS[_spec["key"]]

