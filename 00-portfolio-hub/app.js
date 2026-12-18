/**
 * Armen Vardanyan — Frameless 3-Page Technical Writing Portfolio Application
 * Page 1: About Me (index.html) | Page 2: Projects (samples.html) | Page 3: Work Experience (experience.html)
 * Zero external dependencies. Vanilla ES2022+ JavaScript.
 */

(() => {
  "use strict";

  const VALID_TRACKS = new Set(["all", "software", "enterprise", "freelance"]);

  const TRACK_META = {
    all: {
      pageTitle: "Projects — Armen Vardanyan",
      shortLabel: "All"
    },
    software: {
      pageTitle: "Software & APIs — Armen Vardanyan",
      shortLabel: "APIs"
    },
    enterprise: {
      pageTitle: "Enterprise & DITA — Armen Vardanyan",
      shortLabel: "DITA"
    },
    freelance: {
      pageTitle: "Visual & UX — Armen Vardanyan",
      shortLabel: "Visual"
    }
  };

  const PROVENANCE_GROUPS = [
    {
      key: "core",
      title: "Core Work",
      badge: "Production",
      pillClass: "is-core",
      description: "Documentation workflows I execute professionally, built on public specifications."
    },
    {
      key: "build",
      title: "Hands-On Build",
      badge: "End-to-End",
      pillClass: "is-build",
      description: "Software and developer documentation built and verified end-to-end using my software engineering background."
    },
    {
      key: "learning",
      title: "Active Learning",
      badge: "Skill Expansion",
      pillClass: "is-learning",
      description: "Newer documentation and product-UX areas I am actively developing through practical exercises."
    }
  ];

  const PROVENANCE_MAP = Object.fromEntries(PROVENANCE_GROUPS.map((g) => [g.key, g]));

  const CATEGORY_LABELS = {
    1: "Docs-as-Code",
    2: "API Documentation",
    3: "Structured Authoring",
    4: "Manual Overhaul",
    5: "Visual Diagrams",
    6: "Release Notes",
    7: "Governance & SOP",
    8: "Docs Automation",
    9: "Editorial & RAG Audit",
    10: "UX Microcopy"
  };

  const PROJECT_MOTIFS = {
    1: '<svg viewBox="0 0 320 68" width="320" height="68" preserveAspectRatio="xMidYMid meet" focusable="false"><rect x="18" y="12" width="56" height="44" rx="6" fill="none" stroke="currentColor" stroke-opacity="0.3"/><line x1="27" y1="23" x2="64" y2="23" stroke="currentColor" stroke-opacity="0.55" stroke-width="2" stroke-linecap="round"/><line x1="27" y1="32" x2="55" y2="32" stroke="currentColor" stroke-opacity="0.3" stroke-width="2" stroke-linecap="round"/><line x1="27" y1="41" x2="60" y2="41" stroke="currentColor" stroke-opacity="0.3" stroke-width="2" stroke-linecap="round"/><rect x="84" y="12" width="218" height="44" rx="6" fill="none" stroke="currentColor" stroke-opacity="0.24"/><circle cx="124" cy="34" r="9" fill="currentColor" fill-opacity="0.16" stroke="currentColor" stroke-opacity="0.62"/><circle cx="193" cy="34" r="9" fill="currentColor" fill-opacity="0.16" stroke="currentColor" stroke-opacity="0.62"/><circle cx="262" cy="34" r="9" fill="currentColor" fill-opacity="0.16" stroke="currentColor" stroke-opacity="0.62"/><line x1="133" y1="34" x2="184" y2="34" stroke="currentColor" stroke-opacity="0.48" stroke-dasharray="4 3" stroke-width="1.4"/><line x1="202" y1="34" x2="253" y2="34" stroke="currentColor" stroke-opacity="0.48" stroke-dasharray="4 3" stroke-width="1.4"/></svg>',
    2: '<svg viewBox="0 0 320 68" width="320" height="68" preserveAspectRatio="xMidYMid meet" focusable="false"><rect x="16" y="12" width="46" height="22" rx="11" fill="currentColor" fill-opacity="0.16" stroke="currentColor" stroke-opacity="0.52"/><text x="39" y="27" text-anchor="middle" font-size="11.5" font-weight="700" font-family="var(--font-sans, sans-serif)" fill="currentColor">GET</text><text x="148" y="27" text-anchor="middle" font-size="11.5" font-family="var(--font-mono, monospace)" fill="currentColor" fill-opacity="0.82">/v1/forecast</text><rect x="238" y="12" width="66" height="22" rx="11" fill="none" stroke="currentColor" stroke-opacity="0.38"/><text x="271" y="27" text-anchor="middle" font-size="11" font-weight="600" font-family="var(--font-sans, sans-serif)" fill="currentColor" fill-opacity="0.84">200 OK</text><line x1="16" y1="49" x2="126" y2="49" stroke="currentColor" stroke-opacity="0.38" stroke-width="3" stroke-linecap="round"/><line x1="140" y1="49" x2="218" y2="49" stroke="currentColor" stroke-opacity="0.24" stroke-width="3" stroke-linecap="round"/><line x1="232" y1="49" x2="304" y2="49" stroke="currentColor" stroke-opacity="0.18" stroke-width="3" stroke-linecap="round"/></svg>',
    3: '<svg viewBox="0 0 320 68" width="320" height="68" preserveAspectRatio="xMidYMid meet" focusable="false"><rect x="16" y="22" width="68" height="24" rx="6" fill="currentColor" fill-opacity="0.15" stroke="currentColor" stroke-opacity="0.52"/><text x="50" y="38" text-anchor="middle" font-size="11.5" font-family="var(--font-mono, monospace)" fill="currentColor">ditamap</text><path d="M84 34h20M104 16v36M104 16h22M104 34h22M104 52h22" fill="none" stroke="currentColor" stroke-opacity="0.42" stroke-width="1.5"/><rect x="126" y="8.5" width="78" height="15" rx="4" fill="none" stroke="currentColor" stroke-opacity="0.38"/><text x="165" y="19.5" text-anchor="middle" font-size="10.5" font-family="var(--font-sans, sans-serif)" fill="currentColor" fill-opacity="0.8">Concept</text><rect x="126" y="26.5" width="78" height="15" rx="4" fill="none" stroke="currentColor" stroke-opacity="0.38"/><text x="165" y="37.5" text-anchor="middle" font-size="10.5" font-family="var(--font-sans, sans-serif)" fill="currentColor" fill-opacity="0.8">Task</text><rect x="126" y="44.5" width="78" height="15" rx="4" fill="none" stroke="currentColor" stroke-opacity="0.38"/><text x="165" y="55.5" text-anchor="middle" font-size="10.5" font-family="var(--font-sans, sans-serif)" fill="currentColor" fill-opacity="0.8">Reference</text><path d="M204 16h10v36h-10M214 34h10M224 22.5v23M224 22.5h12M224 45.5h12" fill="none" stroke="currentColor" stroke-opacity="0.42" stroke-width="1.5"/><rect x="236" y="14" width="68" height="17" rx="4" fill="currentColor" fill-opacity="0.14" stroke="currentColor" stroke-opacity="0.35"/><text x="270" y="26" text-anchor="middle" font-size="10.5" font-weight="600" font-family="var(--font-sans, sans-serif)" fill="currentColor">HTML5</text><rect x="236" y="37" width="68" height="17" rx="4" fill="currentColor" fill-opacity="0.14" stroke="currentColor" stroke-opacity="0.35"/><text x="270" y="49" text-anchor="middle" font-size="10.5" font-weight="600" font-family="var(--font-sans, sans-serif)" fill="currentColor">PDF</text></svg>',
    4: '<svg viewBox="0 0 320 68" width="320" height="68" preserveAspectRatio="xMidYMid meet" focusable="false"><rect x="20" y="10" width="108" height="48" rx="6" fill="none" stroke="currentColor" stroke-opacity="0.3" stroke-dasharray="4 3"/><text x="118" y="23" text-anchor="end" font-size="10" font-family="var(--font-mono, monospace)" fill="currentColor" fill-opacity="0.6">22 pp.</text><line x1="30" y1="22" x2="66" y2="22" stroke="currentColor" stroke-opacity="0.32" stroke-width="2" stroke-linecap="round"/><line x1="30" y1="31" x2="116" y2="31" stroke="currentColor" stroke-opacity="0.22" stroke-width="2" stroke-linecap="round"/><line x1="30" y1="39" x2="98" y2="39" stroke="currentColor" stroke-opacity="0.22" stroke-width="2" stroke-linecap="round"/><line x1="30" y1="47" x2="112" y2="47" stroke="currentColor" stroke-opacity="0.18" stroke-width="2" stroke-linecap="round"/><path d="M142 34h32m-7-6 7 6-7 6" fill="none" stroke="currentColor" stroke-opacity="0.65" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/><rect x="188" y="10" width="106" height="48" rx="6" fill="currentColor" fill-opacity="0.08" stroke="currentColor" stroke-opacity="0.55"/><rect x="196" y="17" width="36" height="7" rx="3.5" fill="currentColor" fill-opacity="0.24"/><text x="285" y="23.5" text-anchor="end" font-size="10" font-weight="700" font-family="var(--font-mono, monospace)" fill="currentColor">16 pp.</text><rect x="196" y="30" width="88" height="10" rx="3" fill="currentColor" fill-opacity="0.14" stroke="currentColor" stroke-opacity="0.35"/><line x1="196" y1="48" x2="262" y2="48" stroke="currentColor" stroke-opacity="0.45" stroke-width="2.2" stroke-linecap="round"/><rect x="296" y="17" width="5" height="10" rx="1.5" fill="currentColor" fill-opacity="0.55"/><rect x="296" y="31" width="5" height="10" rx="1.5" fill="currentColor" fill-opacity="0.35"/></svg>',
    5: '<svg viewBox="0 0 320 68" width="320" height="68" preserveAspectRatio="xMidYMid meet" focusable="false"><rect x="24" y="12" width="68" height="24" rx="6" fill="currentColor" fill-opacity="0.15" stroke="currentColor" stroke-opacity="0.52"/><line x1="38" y1="24" x2="78" y2="24" stroke="currentColor" stroke-opacity="0.45" stroke-width="2" stroke-linecap="round"/><rect x="126" y="12" width="68" height="24" rx="6" fill="none" stroke="currentColor" stroke-opacity="0.42"/><line x1="140" y1="24" x2="180" y2="24" stroke="currentColor" stroke-opacity="0.35" stroke-width="2" stroke-linecap="round"/><rect x="228" y="12" width="68" height="24" rx="6" fill="currentColor" fill-opacity="0.15" stroke="currentColor" stroke-opacity="0.52"/><line x1="242" y1="24" x2="282" y2="24" stroke="currentColor" stroke-opacity="0.45" stroke-width="2" stroke-linecap="round"/><path d="M92 24h34M194 24h34M58 36v18h96M166 54h96V36" fill="none" stroke="currentColor" stroke-opacity="0.44" stroke-width="1.6"/><circle cx="160" cy="54" r="5" fill="currentColor" fill-opacity="0.2" stroke="currentColor" stroke-opacity="0.72" stroke-width="1.5"/></svg>',
    6: '<svg viewBox="0 0 320 68" width="320" height="68" preserveAspectRatio="xMidYMid meet" focusable="false"><line x1="90" y1="24" x2="127" y2="24" stroke="currentColor" stroke-opacity="0.38" stroke-width="1.6" stroke-dasharray="4 3"/><line x1="193" y1="24" x2="230" y2="24" stroke="currentColor" stroke-opacity="0.48" stroke-width="1.6"/><rect x="24" y="13" width="66" height="22" rx="11" fill="none" stroke="currentColor" stroke-opacity="0.36"/><text x="57" y="28" text-anchor="middle" font-size="11" font-family="var(--font-mono, monospace)" fill="currentColor" fill-opacity="0.72">v2.1.6</text><rect x="127" y="13" width="66" height="22" rx="11" fill="none" stroke="currentColor" stroke-opacity="0.45"/><text x="160" y="28" text-anchor="middle" font-size="11" font-family="var(--font-mono, monospace)" fill="currentColor" fill-opacity="0.82">v2.1.7</text><rect x="230" y="13" width="66" height="22" rx="11" fill="currentColor" fill-opacity="0.18" stroke="currentColor" stroke-opacity="0.58"/><text x="263" y="28" text-anchor="middle" font-size="11" font-weight="700" font-family="var(--font-mono, monospace)" fill="currentColor">v2.2.0</text><line x1="34" y1="49" x2="80" y2="49" stroke="currentColor" stroke-opacity="0.26" stroke-width="3" stroke-linecap="round"/><line x1="137" y1="49" x2="183" y2="49" stroke="currentColor" stroke-opacity="0.36" stroke-width="3" stroke-linecap="round"/><line x1="238" y1="49" x2="288" y2="49" stroke="currentColor" stroke-opacity="0.55" stroke-width="3" stroke-linecap="round"/></svg>',
    7: '<svg viewBox="0 0 320 68" width="320" height="68" preserveAspectRatio="xMidYMid meet" focusable="false"><path d="M48 26h26M98 26h26M148 26h26M198 26h26M248 26h24" fill="none" stroke="currentColor" stroke-opacity="0.42" stroke-width="1.6"/><circle cx="36" cy="26" r="12" fill="none" stroke="currentColor" stroke-opacity="0.38"/><text x="36" y="30" text-anchor="middle" font-size="10.5" font-weight="600" font-family="var(--font-mono, monospace)" fill="currentColor" fill-opacity="0.78">G0</text><circle cx="86" cy="26" r="12" fill="none" stroke="currentColor" stroke-opacity="0.4"/><text x="86" y="30" text-anchor="middle" font-size="10.5" font-weight="600" font-family="var(--font-mono, monospace)" fill="currentColor" fill-opacity="0.8">G1</text><circle cx="136" cy="26" r="12" fill="none" stroke="currentColor" stroke-opacity="0.42"/><text x="136" y="30" text-anchor="middle" font-size="10.5" font-weight="600" font-family="var(--font-mono, monospace)" fill="currentColor" fill-opacity="0.82">G2</text><circle cx="186" cy="26" r="12" fill="none" stroke="currentColor" stroke-opacity="0.45"/><text x="186" y="30" text-anchor="middle" font-size="10.5" font-weight="600" font-family="var(--font-mono, monospace)" fill="currentColor" fill-opacity="0.84">G3</text><circle cx="236" cy="26" r="12" fill="none" stroke="currentColor" stroke-opacity="0.48"/><text x="236" y="30" text-anchor="middle" font-size="10.5" font-weight="600" font-family="var(--font-mono, monospace)" fill="currentColor" fill-opacity="0.86">G4</text><circle cx="284" cy="26" r="12" fill="currentColor" fill-opacity="0.2" stroke="currentColor" stroke-opacity="0.65"/><text x="284" y="30" text-anchor="middle" font-size="10.5" font-weight="700" font-family="var(--font-mono, monospace)" fill="currentColor">G5</text><path d="M236 38v15H86v-10" fill="none" stroke="currentColor" stroke-opacity="0.34" stroke-width="1.4" stroke-dasharray="4 3"/><path d="M82 47l4-5 4 5" fill="none" stroke="currentColor" stroke-opacity="0.48" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    8: '<svg viewBox="0 0 320 68" width="320" height="68" preserveAspectRatio="xMidYMid meet" focusable="false"><rect x="18" y="8" width="284" height="52" rx="7" fill="none" stroke="currentColor" stroke-opacity="0.34"/><circle cx="31" cy="17" r="2.1" fill="currentColor" fill-opacity="0.45"/><circle cx="40" cy="17" r="2.1" fill="currentColor" fill-opacity="0.32"/><circle cx="49" cy="17" r="2.1" fill="currentColor" fill-opacity="0.22"/><text x="31" y="36" font-size="11.5" font-family="var(--font-mono, monospace)" fill="currentColor" fill-opacity="0.88">$ doccheck scan</text><rect x="236" y="22" width="54" height="19" rx="9.5" fill="currentColor" fill-opacity="0.16" stroke="currentColor" stroke-opacity="0.52"/><text x="263" y="35" text-anchor="middle" font-size="10.5" font-weight="700" font-family="var(--font-sans, sans-serif)" fill="currentColor">PASS</text><text x="31" y="51" font-size="10" font-family="var(--font-mono, monospace)" fill="currentColor" fill-opacity="0.52">0 errors · 19 pytest · exit 0</text></svg>',
    9: '<svg viewBox="0 0 320 68" width="320" height="68" preserveAspectRatio="xMidYMid meet" focusable="false"><rect x="18" y="10" width="114" height="48" rx="6" fill="none" stroke="currentColor" stroke-opacity="0.32" stroke-dasharray="4 3"/><text x="30" y="23.5" font-size="10" font-weight="600" font-family="var(--font-sans, sans-serif)" fill="currentColor" fill-opacity="0.62">AI Draft</text><path d="M30 33l5 5m0-5-5 5M30 45l5 5m0-5-5 5" fill="none" stroke="currentColor" stroke-opacity="0.55" stroke-width="1.5" stroke-linecap="round"/><line x1="43" y1="35.5" x2="118" y2="35.5" stroke="currentColor" stroke-opacity="0.26" stroke-width="2.2" stroke-linecap="round"/><line x1="43" y1="47.5" x2="104" y2="47.5" stroke="currentColor" stroke-opacity="0.26" stroke-width="2.2" stroke-linecap="round"/><path d="M144 34h30m-7-6 7 6-7 6" fill="none" stroke="currentColor" stroke-opacity="0.62" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/><rect x="186" y="10" width="116" height="13.5" rx="4" fill="currentColor" fill-opacity="0.14" stroke="currentColor" stroke-opacity="0.45"/><path d="M194 17l2.5 2.5 5-5" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/><line x1="208" y1="16.8" x2="288" y2="16.8" stroke="currentColor" stroke-opacity="0.48" stroke-width="2.2" stroke-linecap="round"/><rect x="186" y="27.25" width="116" height="13.5" rx="4" fill="currentColor" fill-opacity="0.14" stroke="currentColor" stroke-opacity="0.45"/><path d="M194 34.25l2.5 2.5 5-5" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/><line x1="208" y1="34" x2="274" y2="34" stroke="currentColor" stroke-opacity="0.48" stroke-width="2.2" stroke-linecap="round"/><rect x="186" y="44.5" width="116" height="13.5" rx="4" fill="currentColor" fill-opacity="0.14" stroke="currentColor" stroke-opacity="0.45"/><path d="M194 51.5l2.5 2.5 5-5" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/><line x1="208" y1="51.2" x2="282" y2="51.2" stroke="currentColor" stroke-opacity="0.48" stroke-width="2.2" stroke-linecap="round"/></svg>',
    10: '<svg viewBox="0 0 320 68" width="320" height="68" preserveAspectRatio="xMidYMid meet" focusable="false"><rect x="20" y="9" width="280" height="52" rx="7" fill="none" stroke="currentColor" stroke-opacity="0.34"/><line x1="20" y1="21" x2="300" y2="21" stroke="currentColor" stroke-opacity="0.22"/><circle cx="32" cy="15" r="2" fill="currentColor" fill-opacity="0.4"/><circle cx="41" cy="15" r="2" fill="currentColor" fill-opacity="0.28"/><rect x="33" y="30" width="152" height="23" rx="5" fill="currentColor" fill-opacity="0.1" stroke="currentColor" stroke-opacity="0.4"/><circle cx="47" cy="41.5" r="5.5" fill="currentColor" fill-opacity="0.2"/><text x="47" y="45" text-anchor="middle" font-size="9.5" font-weight="700" font-family="var(--font-sans, sans-serif)" fill="currentColor">!</text><line x1="59" y1="38" x2="168" y2="38" stroke="currentColor" stroke-opacity="0.52" stroke-width="2.1" stroke-linecap="round"/><line x1="59" y1="45.5" x2="140" y2="45.5" stroke="currentColor" stroke-opacity="0.28" stroke-width="1.9" stroke-linecap="round"/><rect x="206" y="32" width="70" height="19" rx="9.5" fill="currentColor" fill-opacity="0.18" stroke="currentColor" stroke-opacity="0.52"/><line x1="221" y1="41.5" x2="261" y2="41.5" stroke="currentColor" stroke-opacity="0.72" stroke-width="2.1" stroke-linecap="round"/><line x1="165" y1="21" x2="165" y2="30" stroke="currentColor" stroke-opacity="0.48" stroke-width="1.2"/><circle cx="165" cy="15" r="6" fill="var(--bg-stage)"/><circle cx="165" cy="15" r="6" fill="currentColor" fill-opacity="0.18" stroke="currentColor" stroke-opacity="0.65"/><text x="165" y="18.2" text-anchor="middle" font-size="9" font-weight="700" font-family="var(--font-sans, sans-serif)" fill="currentColor">1</text><line x1="241" y1="21" x2="241" y2="32" stroke="currentColor" stroke-opacity="0.48" stroke-width="1.2"/><circle cx="241" cy="15" r="6" fill="var(--bg-stage)"/><circle cx="241" cy="15" r="6" fill="currentColor" fill-opacity="0.18" stroke="currentColor" stroke-opacity="0.65"/><text x="241" y="18.2" text-anchor="middle" font-size="9" font-weight="700" font-family="var(--font-sans, sans-serif)" fill="currentColor">2</text></svg>'
  };

  const state = {
    siteConfig: {
      authorName: "Armen Vardanyan",
      subtitle:
        "I turn complex technical systems into clear documentation built for the engineers and teams who rely on it.",
      linkedinUrl: "https://www.linkedin.com/in/iamarmen",
      email: "armenv.work@gmail.com",
      resumeUrl: "",
      githubUsername: "avidperson",
      githubFallbackUrl: "https://github.com",
      repositoryName: "tech-writing-portfolio",
      defaultBranch: "main"
    },
    projects: [],
    visibleProjectIds: [],
    activeModalProjectId: null,
    activeTrack: "all",
    lockedScrollY: 0
  };

  const dom = {
    pageType: document.body ? document.body.dataset.page || "about" : "about",
    metaColorScheme: document.querySelector('meta[name="color-scheme"]'),
    themeToggle: document.getElementById("theme-toggle"),
    authorName: document.getElementById("author-name"),
    authorSubtitle: document.getElementById("author-subtitle"),
    emailLink: document.getElementById("email-profile-link"),
    linkedinLink: document.getElementById("linkedin-profile-link"),
    githubLink: document.getElementById("github-profile-link"),
    githubLabel: document.getElementById("github-profile-label"),
    samplesPageHeading: document.getElementById("samples-page-heading"),
    stickyHeader: document.querySelector(".page-sticky-header"),
    sectionProgressRail: document.getElementById("section-progress-rail"),
    pageProgressRail: document.getElementById("page-progress-rail"),
    expCardList: document.querySelector(".exp-card-list"),
    filterBackdrop: document.getElementById("filter-backdrop"),
    filterPopoverWrap: document.getElementById("filter-popover-wrap"),
    filterPopoverBtn: document.getElementById("filter-popover-btn"),
    filterPopoverLabel: document.getElementById("filter-popover-label"),
    filterPopoverMenu: document.getElementById("filter-popover-menu"),
    filterMenuItems: Array.from(document.querySelectorAll(".filter-menu-item")),
    tabs: Array.from(document.querySelectorAll('.filter-tab[role="tab"]')),
    tabAll: document.getElementById("tab-all"),
    panel: document.getElementById("projects-panel"),
    errorBanner: document.getElementById("error-banner"),
    catalogGroups: document.getElementById("catalog-groups"),
    modal: document.getElementById("case-study-modal"),
    modalScroll: document.querySelector("#case-study-modal .modal-scroll"),
    modalWave: document.getElementById("modal-project-wave"),
    modalProvenance: document.getElementById("modal-project-provenance"),
    modalStatus: document.getElementById("modal-project-status"),
    modalTitle: document.getElementById("modal-project-title"),
    modalMetric: document.getElementById("modal-project-metric"),
    modalThumbFrame: document.getElementById("modal-thumb-frame"),
    modalDocFilename: document.getElementById("modal-doc-filename"),
    modalThumb: document.getElementById("modal-project-thumb"),
    modalTools: document.getElementById("modal-project-tools"),
    modalActions: document.getElementById("modal-action-links"),
    csGoal: document.getElementById("cs-goal-audience"),
    csScope: document.getElementById("cs-scope-ownership"),
    csTools: document.getElementById("cs-tools-workflow"),
    csEditorial: document.getElementById("cs-editorial-decisions"),
    csDeliverablesSection: document.getElementById("cs-deliverables-section"),
    csArtifactLinks: document.getElementById("cs-artifact-links"),
    splitCanvas: document.querySelector(".split-canvas"),
    splitFolio: document.querySelector(".split-folio"),
    pageBackToTop: document.getElementById("page-back-to-top"),
    modalBackToTop: document.getElementById("modal-back-to-top")
  };

  function getStoredTheme() {
    try {
      const v = localStorage.getItem("color-scheme");
      return v === "light" || v === "dark" ? v : null;
    } catch (_) {
      return null;
    }
  }

  let themeSwitchRaf = 0;
  function applyTheme(storedValue, { instant = false } = {}) {
    if (!dom.metaColorScheme) return;
    if (!instant) {
      dom.metaColorScheme.content = storedValue || "light dark";
      return;
    }

    const root = document.documentElement;
    if (themeSwitchRaf) cancelAnimationFrame(themeSwitchRaf);
    root.classList.add("is-theme-switching");
    dom.metaColorScheme.content = storedValue || "light dark";
    // Flush styles immediately so every surface/text/border snaps in 0ms while the toggle icon animates smoothly
    void root.offsetHeight;
    themeSwitchRaf = requestAnimationFrame(() => {
      themeSwitchRaf = requestAnimationFrame(() => {
        themeSwitchRaf = 0;
        root.classList.remove("is-theme-switching");
      });
    });
  }

  function toggleTheme() {
    const metaVal = dom.metaColorScheme ? dom.metaColorScheme.content.trim().toLowerCase() : "";
    const stored = getStoredTheme();
    const systemDark = window.matchMedia("(prefers-color-scheme: dark)").matches;
    const isCurrentlyDark =
      metaVal === "dark" ||
      (metaVal !== "light" && (stored === "dark" || (stored === null && systemDark)));
    const target = isCurrentlyDark ? "light" : "dark";

    try {
      localStorage.setItem("color-scheme", target);
    } catch (_) {}
    applyTheme(target, { instant: true });
  }

  function isPreviewAllEnabled() {
    const params = new URLSearchParams(window.location.search);
    return (params.get("preview") || "").trim().toLowerCase() === "all";
  }

  function getVisibleProjects() {
    if (isPreviewAllEnabled()) {
      return state.projects;
    }
    return state.projects.filter(
      (p) => String(p.status || "").trim().toLowerCase() === "published"
    );
  }

  function resolveGithubUsername(config) {
    const configured = (config.githubUsername || "").trim();
    if (configured) return configured;
    const host = window.location.hostname.toLowerCase();
    if (host.endsWith(".github.io")) {
      const owner = host.slice(0, -".github.io".length);
      if (owner && !owner.includes(".")) return owner;
    }
    return "";
  }

  function resolveSourceUrl(project) {
    const username = resolveGithubUsername(state.siteConfig);
    const repo = (state.siteConfig.repositoryName || "tech-writing-portfolio").trim();
    const branch = (state.siteConfig.defaultBranch || "main").trim();

    if (project.sourceUrl && /^https?:\/\//i.test(project.sourceUrl)) {
      return project.sourceUrl;
    }
    if (username && repo) {
      return `https://github.com/${encodeURIComponent(username)}/${encodeURIComponent(repo)}/tree/${encodeURIComponent(branch)}/${encodeURIComponent(project.folder)}`;
    }
    return project.sourceUrl || `../${project.folder}/`;
  }

  function isDeliverableReady(project) {
    return (
      String(project.status || "Planned").trim().toLowerCase() === "published" &&
      Boolean(project.liveUrl)
    );
  }

  function applySiteConfig(config) {
    state.siteConfig = { ...state.siteConfig, ...config };

    const fullName = (state.siteConfig.authorName || "").trim();
    if (fullName && dom.authorName) {
      dom.authorName.textContent = fullName;
    }
    if (state.siteConfig.subtitle && dom.authorSubtitle) {
      dom.authorSubtitle.textContent = state.siteConfig.subtitle;
    }

    const email = (state.siteConfig.email || "").trim();
    if (dom.emailLink) {
      if (email) {
        dom.emailLink.href = `mailto:${email}`;
        dom.emailLink.hidden = false;
      } else {
        dom.emailLink.hidden = true;
      }
    }

    const linkedin = (state.siteConfig.linkedinUrl || "").trim();
    if (linkedin && dom.linkedinLink) {
      dom.linkedinLink.href = linkedin;
    }

    const username = resolveGithubUsername(state.siteConfig);
    if (dom.githubLink && dom.githubLabel) {
      if (username) {
        dom.githubLink.href = `https://github.com/${encodeURIComponent(username)}`;
        dom.githubLabel.textContent = "GitHub ↗";
      } else {
        dom.githubLink.href = state.siteConfig.githubFallbackUrl || "https://github.com";
        dom.githubLabel.textContent = "GitHub ↗";
      }
    }
  }

  function getTrackFromHash() {
    const raw = window.location.hash.replace(/^#/, "").trim().toLowerCase();
    return VALID_TRACKS.has(raw) ? raw : "all";
  }

  function createVisuallyHidden(text) {
    const span = document.createElement("span");
    span.className = "visually-hidden";
    span.textContent = text;
    return span;
  }

  function createButtonLabel(text) {
    const span = document.createElement("span");
    span.textContent = text;
    return span;
  }

  function createStatusPill(statusText) {
    const pill = document.createElement("span");
    const ready = String(statusText || "Planned").trim().toLowerCase() === "published";
    pill.className = ready ? "status-pill is-live" : "status-pill";

    const dot = document.createElement("span");
    dot.className = "status-indicator";
    dot.setAttribute("aria-hidden", "true");

    const label = document.createElement("span");
    label.textContent = statusText || "Planned";

    pill.append(dot, label);
    return pill;
  }

  function createProjectCard(
    project,
    options = { isLcp: false, lazyThumb: true, showFeaturedBadge: false }
  ) {
    const li = document.createElement("li");
    const ready = isDeliverableReady(project);

    const article = document.createElement("article");
    article.className = project.featured ? "project-card is-featured" : "project-card";
    article.dataset.projectId = String(project.id);
    article.dataset.provenance = project.provenance || "core";

    // Option 3: 76px Vector Motif Banner (non-clickable artwork strip across all screen sizes)
    const banner = document.createElement("div");
    banner.className = "card-motif-banner";

    const motifTop = document.createElement("div");
    motifTop.className = "card-motif-top";

    const motifLeft = document.createElement("div");
    motifLeft.className = "card-eyebrow-meta";

    if (options.showFeaturedBadge && project.featured) {
      const badge = document.createElement("span");
      badge.className = "featured-badge";
      badge.textContent = "Featured";
      motifLeft.appendChild(badge);
    }

    if (!ready) {
      motifLeft.appendChild(createStatusPill(project.status));
    }

    const cat = document.createElement("span");
    cat.className = "card-category";
    cat.textContent = CATEGORY_LABELS[project.id] || "Project";

    motifTop.append(motifLeft, cat);

    const motifArt = document.createElement("div");
    motifArt.className = "card-motif-art";
    motifArt.setAttribute("aria-hidden", "true");
    motifArt.innerHTML = PROJECT_MOTIFS[project.id] || PROJECT_MOTIFS[1];

    banner.append(motifTop, motifArt);

    const body = document.createElement("div");
    body.className = "card-body";

    const title = document.createElement("h2");
    title.className = "card-title";
    title.textContent = project.title;
    body.appendChild(title);

    const summary = document.createElement("p");
    summary.className = "card-summary";
    summary.textContent = project.cardSummary || project.summary;
    body.appendChild(summary);

    const formats = Array.isArray(project.formats) && project.formats.length > 0
      ? project.formats
      : (project.tools || []).slice(0, 3);
    if (formats.length > 0) {
      const fmtList = document.createElement("ul");
      fmtList.className = "card-formats";
      fmtList.setAttribute("role", "list");
      fmtList.setAttribute("aria-label", `Formats for ${project.title}`);
      for (const fmt of formats) {
        const chip = document.createElement("li");
        chip.className = "exp-tool-chip";
        chip.textContent = fmt;
        fmtList.appendChild(chip);
      }
      body.appendChild(fmtList);
    }

    const actions = document.createElement("footer");
    actions.className = "card-actions";

    const sampleLink = document.createElement("a");
    sampleLink.className = "btn-primary";
    if (ready) {
      sampleLink.href = project.liveUrl;
      sampleLink.target = "_blank";
      sampleLink.rel = "noopener noreferrer";
      sampleLink.append(
        createButtonLabel("View Project"),
        createVisuallyHidden(`: ${project.title}`)
      );
    } else {
      sampleLink.setAttribute("role", "link");
      sampleLink.setAttribute("aria-disabled", "true");
      sampleLink.setAttribute("tabindex", "0");
      sampleLink.appendChild(createButtonLabel("In Progress"));
    }

    const caseStudyBtn = document.createElement("button");
    caseStudyBtn.type = "button";
    caseStudyBtn.className = "btn-secondary";
    caseStudyBtn.dataset.openCaseStudy = String(project.id);
    caseStudyBtn.append(
      createButtonLabel("Case Study"),
      createVisuallyHidden(`: ${project.title}`)
    );

    actions.append(caseStudyBtn, sampleLink);

    article.append(banner, body, actions);
    li.appendChild(article);
    return li;
  }

  function syncFilterPopoverPosition() {
    if (!dom.stickyHeader || !dom.filterPopoverBtn) return;
    const headerRect = dom.stickyHeader.getBoundingClientRect();
    const btnRect = dom.filterPopoverBtn.getBoundingClientRect();
    const rootStyle = document.documentElement.style;
    rootStyle.setProperty("--header-bottom", `${Math.max(0, Math.round(headerRect.bottom))}px`);
    rootStyle.setProperty("--filter-right", `${Math.max(16, Math.round(window.innerWidth - btnRect.right))}px`);
  }

  function preventFilterBackgroundScroll(event) {
    if (!dom.filterPopoverMenu || dom.filterPopoverMenu.hidden) return;
    event.preventDefault();
  }

  function preventFilterScrollKeys(event) {
    if (!dom.filterPopoverMenu || dom.filterPopoverMenu.hidden) return;
    if (["ArrowUp", "ArrowDown", "PageUp", "PageDown", "Home", "End", " "].includes(event.key)) {
      event.preventDefault();
    }
  }

  function setFilterPopoverOpen(open) {
    if (!dom.filterPopoverBtn || !dom.filterPopoverMenu) return;
    if (open) {
      syncFilterPopoverPosition();
    }
    dom.filterPopoverBtn.setAttribute("aria-expanded", open ? "true" : "false");
    dom.filterPopoverMenu.hidden = !open;
    if (dom.filterBackdrop) {
      dom.filterBackdrop.hidden = !open;
    }
    document.documentElement.classList.toggle("is-filter-open", open);
    if (document.body) {
      document.body.classList.toggle("is-filter-open", open);
    }
    if (open) {
      window.addEventListener("wheel", preventFilterBackgroundScroll, { passive: false });
      window.addEventListener("touchmove", preventFilterBackgroundScroll, { passive: false });
      window.addEventListener("keydown", preventFilterScrollKeys, { passive: false });
    } else {
      window.removeEventListener("wheel", preventFilterBackgroundScroll);
      window.removeEventListener("touchmove", preventFilterBackgroundScroll);
      window.removeEventListener("keydown", preventFilterScrollKeys);
    }
  }

  function updateFilterCounts(visibleProjects) {
    if (!dom.filterPopoverMenu) return;
    const counts = {
      all: visibleProjects.length,
      software: visibleProjects.filter((p) => Array.isArray(p.tracks) && p.tracks.includes("software")).length,
      enterprise: visibleProjects.filter((p) => Array.isArray(p.tracks) && p.tracks.includes("enterprise")).length,
      freelance: visibleProjects.filter((p) => Array.isArray(p.tracks) && p.tracks.includes("freelance")).length
    };
    for (const [track, count] of Object.entries(counts)) {
      const badge = dom.filterPopoverMenu.querySelector(`[data-count-for="${track}"]`);
      if (badge) badge.textContent = String(count);
    }
  }

  function setBackToTopVisible(btn, visible) {
    if (!btn) return;
    btn.classList.toggle("is-visible", visible);
    btn.setAttribute("aria-hidden", visible ? "false" : "true");
    btn.tabIndex = visible ? 0 : -1;
  }

  function updatePageScrollFades() {
    if (!document.body) return;
    if (document.body.classList.contains("is-modal-open")) return;

    const docEl = document.documentElement;
    const viewportH = getLiveViewportHeight();
    const scrollTop = window.scrollY || docEl.scrollTop || 0;

    // On About Me, add bottom clearance for Back-to-Top only when content naturally overflows the viewport
    let folioRect = null;
    if (dom.pageType === "about" && dom.splitFolio) {
      const canvasStyle = dom.splitCanvas ? getComputedStyle(dom.splitCanvas) : null;
      const topPad = canvasStyle ? parseFloat(canvasStyle.paddingTop) || 0 : 0;
      const naturalHeight = dom.splitFolio.offsetHeight + topPad * 2;
      const aboutScrollable = naturalHeight - window.innerHeight > 24;
      folioRect = dom.splitFolio.getBoundingClientRect();
      document.body.classList.toggle("is-about-scrollable", aboutScrollable);
    }

    // Batch layout reads before style/class writes inside the rail updaters
    let layoutInfo = null;
    if (dom.pageType === "samples") {
      layoutInfo = updateSectionProgressRail();
    } else if (dom.pageType === "experience") {
      layoutInfo = updateExperienceProgressRail();
    }

    const maxScroll = layoutInfo
      ? layoutInfo.docMaxScroll
      : Math.max(0, docEl.scrollHeight - docEl.clientHeight);

    let hasTopFade = scrollTop > 8;
    let hasBottomFade = maxScroll - scrollTop > 8;

    if (layoutInfo && layoutInfo.contentRect) {
      hasTopFade = scrollTop > 4 && layoutInfo.contentRect.top < layoutInfo.headerBottom + 4;
      hasBottomFade = maxScroll - scrollTop > 4 && layoutInfo.contentRect.bottom > viewportH + 4;
    } else if (dom.pageType === "about" && folioRect) {
      hasTopFade = scrollTop > 4 && folioRect.top < 4;
      hasBottomFade = maxScroll - scrollTop > 4 && folioRect.bottom > viewportH + 4;
    }

    document.body.classList.toggle("has-fade-top", hasTopFade);
    document.body.classList.toggle("has-fade-bottom", hasBottomFade);

    const isScrollable = maxScroll > 60;
    const threshold = Math.max(36, Math.min(100, maxScroll * 0.22));
    setBackToTopVisible(dom.pageBackToTop, isScrollable && scrollTop >= threshold);
  }

  let lastViewportHeight = 0;
  let viewportResizeTimer = 0;
  let railDragState = null;

  function getLiveViewportHeight() {
    const vv = window.visualViewport;
    // Ignore visualViewport height shrink during pinch-zoom (scale > 1), since position:fixed stays anchored to the layout viewport
    if (vv && vv.height > 0 && (!vv.scale || vv.scale <= 1.02)) {
      return vv.height;
    }
    return window.innerHeight;
  }

  function isMobileDevice() {
    if (navigator.userAgentData && typeof navigator.userAgentData.mobile === "boolean") {
      return navigator.userAgentData.mobile;
    }
    const coarseTouch = window.matchMedia("(hover: none) and (pointer: coarse)").matches;
    if (!coarseTouch) return false;
    const smallPhysicalScreen = Math.min(window.screen.width || 9999, window.screen.height || 9999) <= 600;
    const mobileUA = /Android|iPhone|iPod|Mobile/i.test(navigator.userAgent || "");
    return smallPhysicalScreen || mobileUA;
  }

  function isDesktopPointer() {
    return !isMobileDevice() && window.matchMedia("(hover: hover) and (pointer: fine)").matches;
  }

  function syncDeviceClass() {
    document.documentElement.classList.toggle("is-mobile-device", isMobileDevice());
  }

  function bindPillDrag(railEl, winEl) {
    if (!railEl || !winEl || winEl.dataset.dragBound === "true") return;
    winEl.dataset.dragBound = "true";

    winEl.addEventListener("pointerdown", (event) => {
      if (event.pointerType === "touch" || event.button !== 0) return;
      if (!isDesktopPointer() || !winEl.classList.contains("is-draggable")) return;

      event.preventDefault();

      const docEl = document.documentElement;
      const viewportH = getLiveViewportHeight();
      const scrollH = Math.max(viewportH, docEl.scrollHeight);
      const maxScroll = Math.max(0, scrollH - viewportH);
      if (maxScroll <= 0) return;

      const railRect = railEl.getBoundingClientRect();
      const trackTravelPx = Math.max(24, railRect.height * (maxScroll / scrollH));

      railDragState = {
        pointerId: event.pointerId,
        winEl,
        startY: event.clientY,
        startScrollY: window.scrollY || docEl.scrollTop || 0,
        maxScroll,
        trackTravelPx
      };

      if (typeof winEl.setPointerCapture === "function") {
        try {
          winEl.setPointerCapture(event.pointerId);
        } catch (_) {}
      }
      if (document.body) {
        document.body.classList.add("is-rail-dragging");
      }
    });

    winEl.addEventListener("pointermove", (event) => {
      if (!railDragState || railDragState.pointerId !== event.pointerId) return;
      const deltaY = event.clientY - railDragState.startY;
      const nextScrollY = Math.min(
        railDragState.maxScroll,
        Math.max(0, railDragState.startScrollY + (deltaY / railDragState.trackTravelPx) * railDragState.maxScroll)
      );
      window.scrollTo({ top: nextScrollY, behavior: "instant" });
      updatePageScrollFades();
    });

    const endDrag = (event) => {
      if (!railDragState || railDragState.pointerId !== event.pointerId) return;
      if (typeof winEl.releasePointerCapture === "function") {
        try {
          winEl.releasePointerCapture(event.pointerId);
        } catch (_) {}
      }
      railDragState = null;
      if (document.body) {
        document.body.classList.remove("is-rail-dragging");
      }
    };

    winEl.addEventListener("pointerup", endDrag);
    winEl.addEventListener("pointercancel", endDrag);
  }

  function applyVerticalRailGeometry(railEl, { headerBottom, viewportH, winW, contentRect }) {
    if (!railEl) return;

    const availH = Math.max(120, viewportH - headerBottom);

    let heightPx;
    if (viewportH <= 435 && winW >= 560) {
      heightPx = Math.round(Math.min(180, Math.max(100, availH * 0.54)));
    } else if (winW <= 559) {
      heightPx = Math.round(Math.min(310, Math.max(150, availH * 0.44)));
    } else {
      heightPx = Math.round(Math.min(380, Math.max(180, availH * 0.52)));
    }

    const topPx = Math.round(headerBottom + (availH - heightPx) / 2);

    if (lastViewportHeight > 0 && Math.abs(viewportH - lastViewportHeight) > 2) {
      railEl.classList.add("is-viewport-resizing");
      if (viewportResizeTimer) clearTimeout(viewportResizeTimer);
      viewportResizeTimer = setTimeout(() => {
        viewportResizeTimer = 0;
        railEl.classList.remove("is-viewport-resizing");
      }, 260);
    }
    lastViewportHeight = viewportH;

    if (contentRect) {
      const gutterCenter = Math.max(8, contentRect.left / 2);
      const maxContentGap = 36;
      const railCenterX = !isMobileDevice()
        ? Math.max(gutterCenter, contentRect.left - maxContentGap)
        : gutterCenter;
      railEl.style.setProperty("--rail-center-x", `${railCenterX.toFixed(2)}px`);
    }

    railEl.style.setProperty("--rail-top", `${topPx}px`);
    railEl.style.setProperty("--rail-height", `${heightPx}px`);
  }

  function updateExperienceProgressRail() {
    if (!dom.pageProgressRail) return null;
    const trail = dom.pageProgressRail.querySelector(".v-progress-trail");
    const win = dom.pageProgressRail.querySelector(".v-progress-window");
    const target = dom.expCardList || document.getElementById("main-content");
    if (!trail || !win || !target) return null;

    bindPillDrag(dom.pageProgressRail, win);

    // Phase 1: Batch all layout reads before any DOM writes
    const docEl = document.documentElement;
    const viewportH = getLiveViewportHeight();
    const winW = window.innerWidth;
    const scrollH = docEl.scrollHeight;
    const docMaxScroll = Math.max(0, scrollH - docEl.clientHeight);
    const maxScroll = Math.max(0, scrollH - viewportH);
    const headerBottom = dom.stickyHeader ? dom.stickyHeader.getBoundingClientRect().bottom : 0;
    const rect = target.getBoundingClientRect();
    const shouldShow = maxScroll > 24;

    // Phase 2: Batch all DOM writes
    dom.pageProgressRail.hidden = !shouldShow;
    if (document.body) {
      document.body.classList.toggle("has-progress-rail", shouldShow);
    }
    if (!shouldShow) return { headerBottom, contentRect: rect, docMaxScroll };

    applyVerticalRailGeometry(dom.pageProgressRail, { headerBottom, viewportH, winW, contentRect: rect });
    const viewTop = headerBottom;
    const viewBottom = viewportH;

    const rectH = Math.max(1, rect.height);
    const visStart = Math.max(rect.top, viewTop);
    const visEnd = Math.min(rect.bottom, viewBottom);
    const visiblePx = Math.max(0, visEnd - visStart);

    const seenRatio = Math.min(1, Math.max(0, (viewBottom - rect.top) / rectH));
    trail.style.transform = `scaleY(${seenRatio.toFixed(4)})`;

    if (visiblePx > 0) {
      const topPct = Math.min(100, Math.max(0, ((visStart - rect.top) / rectH) * 100));
      const bottomPct = Math.min(100, Math.max(topPct, ((visEnd - rect.top) / rectH) * 100));
      const heightPct = bottomPct - topPct;
      win.style.top = `${topPct.toFixed(2)}%`;
      win.style.height = `${heightPct.toFixed(2)}%`;
      win.style.opacity = "1";
      win.classList.add("is-draggable");
      dom.pageProgressRail.setAttribute("aria-valuenow", String(Math.round(bottomPct)));
    } else {
      win.style.top = rect.bottom <= viewTop ? "100%" : "0%";
      win.style.height = "0%";
      win.style.opacity = "0";
      win.classList.remove("is-draggable");
      dom.pageProgressRail.setAttribute("aria-valuenow", rect.bottom <= viewTop ? "100" : "0");
    }

    return { headerBottom, contentRect: rect, docMaxScroll };
  }

  function buildSectionProgressRail({ deferMeasure = false } = {}) {
    if (dom.pageType !== "samples" || !dom.sectionProgressRail || !dom.catalogGroups) return;

    const sections = Array.from(dom.catalogGroups.querySelectorAll(".project-group"));
    if (sections.length === 0) {
      dom.sectionProgressRail.replaceChildren();
      dom.sectionProgressRail.hidden = true;
      if (document.body) document.body.classList.remove("has-progress-rail");
      return;
    }

    const frag = document.createDocumentFragment();
    sections.forEach((section, idx) => {
      const key = section.dataset.provenance || "core";
      const title = section.dataset.groupTitle || "Projects";
      const count = Math.max(1, Number(section.dataset.groupCount || 1));

      const seg = document.createElement("div");
      seg.className = "v-progress-seg";
      seg.dataset.provenance = key;
      seg.dataset.secIdx = String(idx);
      seg.style.flex = `${count} 1 0%`;

      const track = document.createElement("span");
      track.className = "v-progress-track";
      track.setAttribute("aria-hidden", "true");

      const trail = document.createElement("span");
      trail.className = "v-progress-trail";

      const win = document.createElement("span");
      win.className = "v-progress-window";
      bindPillDrag(dom.sectionProgressRail, win);

      track.append(trail, win);

      const tip = document.createElement("span");
      tip.className = "v-progress-tip";
      tip.setAttribute("aria-hidden", "true");
      tip.textContent = title;

      seg.append(track, tip);
      frag.appendChild(seg);
    });

    dom.sectionProgressRail.replaceChildren(frag);
    if (!deferMeasure) {
      syncViewportState();
    }
  }

  function updateSectionProgressRail() {
    if (!dom.sectionProgressRail || !dom.catalogGroups) return null;
    if (document.body && document.body.classList.contains("is-modal-open")) return null;

    const sections = Array.from(dom.catalogGroups.querySelectorAll(".project-group"));
    const segments = Array.from(dom.sectionProgressRail.querySelectorAll(".v-progress-seg"));
    if (sections.length === 0 || segments.length !== sections.length) {
      dom.sectionProgressRail.hidden = true;
      if (document.body) document.body.classList.remove("has-progress-rail");
      return null;
    }

    // Phase 1: Batch all layout reads before any DOM writes (eliminates forced reflows)
    const docEl = document.documentElement;
    const viewportH = getLiveViewportHeight();
    const winW = window.innerWidth;
    const scrollH = docEl.scrollHeight;
    const docMaxScroll = Math.max(0, scrollH - docEl.clientHeight);
    const maxScroll = Math.max(0, scrollH - viewportH);
    const headerBottom = dom.stickyHeader ? dom.stickyHeader.getBoundingClientRect().bottom : 0;
    const contentRect = dom.catalogGroups.getBoundingClientRect();
    const sectionRects = sections.map((section) => section.getBoundingClientRect());
    const shouldShow = maxScroll > 24;

    // Phase 2: Batch all DOM writes
    dom.sectionProgressRail.hidden = !shouldShow;
    if (document.body) {
      document.body.classList.toggle("has-progress-rail", shouldShow);
    }
    if (!shouldShow) return { headerBottom, contentRect, docMaxScroll };

    applyVerticalRailGeometry(dom.sectionProgressRail, { headerBottom, viewportH, winW, contentRect });
    const viewTop = headerBottom;
    const viewBottom = viewportH;

    sectionRects.forEach((rect, idx) => {
      const seg = segments[idx];
      const trail = seg.querySelector(".v-progress-trail");
      const win = seg.querySelector(".v-progress-window");
      if (!trail || !win) return;

      const rectH = Math.max(1, rect.height);
      const visStart = Math.max(rect.top, viewTop);
      const visEnd = Math.min(rect.bottom, viewBottom);
      const visiblePx = Math.max(0, visEnd - visStart);

      const seenRatio = Math.min(1, Math.max(0, (viewBottom - rect.top) / rectH));
      trail.style.transform = `scaleY(${seenRatio.toFixed(4)})`;

      if (visiblePx > 0) {
        const topPct = Math.min(100, Math.max(0, ((visStart - rect.top) / rectH) * 100));
        const bottomPct = Math.min(100, Math.max(topPct, ((visEnd - rect.top) / rectH) * 100));
        const heightPct = bottomPct - topPct;
        win.style.top = `${topPct.toFixed(2)}%`;
        win.style.height = `${heightPct.toFixed(2)}%`;
        win.style.opacity = "1";
        win.classList.add("is-draggable");
      } else {
        win.style.top = rect.bottom <= viewTop ? "100%" : "0%";
        win.style.height = "0%";
        win.style.opacity = "0";
        win.classList.remove("is-draggable");
      }
    });

    return { headerBottom, contentRect, docMaxScroll };
  }

  let viewportSyncRaf = 0;
  function syncViewportState() {
    if (viewportSyncRaf) return;
    viewportSyncRaf = requestAnimationFrame(() => {
      viewportSyncRaf = 0;
      updatePageScrollFades();
      if (dom.modal && dom.modal.open) {
        updateModalScrollFades();
      }
    });
  }

  function updateModalScrollFades() {
    if (!dom.modalScroll) return;
    const el = dom.modalScroll;
    const wrap = el.parentElement;
    const cs = getComputedStyle(el);
    const padTop = parseFloat(cs.paddingTop) || 0;
    const padBottom = parseFloat(cs.paddingBottom) || 0;

    if (wrap) {
      const naturalOverflow = Math.max(0, el.scrollHeight - padBottom - el.clientHeight);
      wrap.classList.toggle("is-modal-scrollable", naturalOverflow > 50);
    }

    const updatedPadBottom = parseFloat(getComputedStyle(el).paddingBottom) || 0;
    const maxScroll = Math.max(0, el.scrollHeight - el.clientHeight);
    const topThreshold = Math.max(4, padTop - 8);
    const bottomThreshold = Math.max(4, updatedPadBottom - 16);
    const hasTopFade = el.scrollTop > topThreshold;
    const hasBottomFade = maxScroll - el.scrollTop > bottomThreshold;

    if (wrap) {
      wrap.classList.toggle("is-fade-top", hasTopFade);
      wrap.classList.toggle("is-fade-bottom", hasBottomFade);
    }

    const isScrollable = maxScroll > 50;
    const threshold = Math.max(32, Math.min(72, maxScroll * 0.20));
    setBackToTopVisible(dom.modalBackToTop, isScrollable && el.scrollTop >= threshold);
  }

  function renderSamplesView(track, { updateHash = false } = {}) {
    if (!dom.catalogGroups) return;

    const resolvedTrack = VALID_TRACKS.has(track) ? track : "all";
    state.activeTrack = resolvedTrack;

    if (updateHash) {
      const targetHash = `#${resolvedTrack}`;
      if (window.location.hash !== targetHash) {
        window.location.hash = targetHash;
      }
    }

    let activeTabEl = dom.tabAll;
    for (const tab of dom.tabs) {
      const isSelected = tab.dataset.track === resolvedTrack;
      tab.setAttribute("aria-selected", isSelected ? "true" : "false");
      tab.setAttribute("tabindex", isSelected ? "0" : "-1");
      if (isSelected) activeTabEl = tab;
    }

    if (dom.filterPopoverLabel) {
      dom.filterPopoverLabel.textContent = TRACK_META[resolvedTrack].shortLabel || "All";
    }
    if (dom.filterPopoverBtn) {
      dom.filterPopoverBtn.classList.toggle("is-filtered", resolvedTrack !== "all");
    }
    for (const item of dom.filterMenuItems) {
      item.setAttribute("aria-checked", item.dataset.track === resolvedTrack ? "true" : "false");
    }

    if (dom.panel && activeTabEl) {
      dom.panel.setAttribute("aria-labelledby", activeTabEl.id);
    }

    const meta = TRACK_META[resolvedTrack];
    document.title = meta.pageTitle;

    const visibleProjects = getVisibleProjects();
    updateFilterCounts(visibleProjects);
    dom.catalogGroups.removeAttribute("aria-busy");

    const filtered =
      resolvedTrack === "all"
        ? visibleProjects
        : visibleProjects.filter(
            (p) => Array.isArray(p.tracks) && p.tracks.includes(resolvedTrack)
          );

    const catalogFrag = document.createDocumentFragment();
    let cardIndex = 0;
    state.visibleProjectIds = [];
    for (const group of PROVENANCE_GROUPS) {
      const groupProjects = filtered.filter((p) => (p.provenance || "core") === group.key);
      if (groupProjects.length === 0) continue;

      const orderedGroup = [
        ...groupProjects.filter((p) => Boolean(p.featured)),
        ...groupProjects.filter((p) => !p.featured)
      ];
      orderedGroup.forEach((p) => state.visibleProjectIds.push(String(p.id)));

      const section = document.createElement("section");
      section.className = "project-group";
      section.dataset.provenance = group.key;
      section.dataset.groupTitle = group.title;
      section.dataset.groupCount = String(orderedGroup.length);
      const headingId = `group-heading-${group.key}`;
      section.setAttribute("aria-labelledby", headingId);

      const header = document.createElement("header");
      header.className = "project-group-header";

      const titleRow = document.createElement("div");
      titleRow.className = "project-group-title-row";

      const h2 = document.createElement("h2");
      h2.id = headingId;
      h2.className = "project-group-title";
      h2.textContent = group.title;

      const badge = document.createElement("span");
      badge.className = `provenance-pill ${group.pillClass}`;
      badge.textContent = group.badge;

      const count = document.createElement("span");
      count.className = "project-group-count";
      count.textContent = `${orderedGroup.length} ${orderedGroup.length === 1 ? "project" : "projects"}`;

      titleRow.append(h2, badge, count);

      const desc = document.createElement("p");
      desc.className = "project-group-desc";
      desc.textContent = group.description;

      header.append(titleRow, desc);

      const grid = document.createElement("ul");
      grid.className = "project-grid";
      grid.setAttribute("role", "list");
      grid.setAttribute("aria-labelledby", headingId);

      orderedGroup.forEach((project) => {
        grid.appendChild(
          createProjectCard(project, {
            isLcp: cardIndex === 0,
            lazyThumb: cardIndex > 1,
            showFeaturedBadge: resolvedTrack === "all"
          })
        );
        cardIndex += 1;
      });

      section.append(header, grid);
      catalogFrag.appendChild(section);
    }

    dom.catalogGroups.replaceChildren(catalogFrag);

    if (updateHash && window.scrollY > 24) {
      window.scrollTo({ top: 0, behavior: "smooth" });
    }

    buildSectionProgressRail({ deferMeasure: !updateHash });
    updatePageScrollFades();
    syncViewportState();
  }

  function lockBackgroundScroll() {
    if (document.body && document.body.classList.contains("is-modal-open")) return;
    state.lockedScrollY = window.scrollY || document.documentElement.scrollTop || 0;
    document.documentElement.classList.add("is-modal-open");
    if (document.body) {
      document.body.style.top = `-${state.lockedScrollY}px`;
      document.body.classList.add("is-modal-open");
    }
  }

  function unlockBackgroundScroll() {
    const restoreY = state.lockedScrollY || 0;
    document.documentElement.classList.remove("is-modal-open");
    if (document.body) {
      document.body.classList.remove("is-modal-open");
      document.body.style.top = "";
    }
    window.scrollTo({ top: restoreY, behavior: "instant" });
    syncViewportState();
  }

  function formatModalDocFilename(project) {
    const raw = (project.liveUrl || "").trim();
    if (!raw) return project.folder || "preview.html";
    const parts = raw.split("/").filter(Boolean);
    const file = parts[parts.length - 1] || "index.html";
    if (file.toLowerCase() !== "index.html") {
      return file;
    }
    const parent = parts[parts.length - 2] || "";
    const slug = (project.folder || parent).replace(/^\d+-/, "");
    return parent && parent !== project.folder && parent !== "deliverables"
      ? `${slug}/${parent}/${file}`
      : `${slug}/${file}`;
  }

  function openCaseStudyModal(projectId) {
    const project = state.projects.find((p) => String(p.id) === String(projectId));
    if (!project || !dom.modal) return;

    state.activeModalProjectId = String(project.id);
    dom.modal.dataset.provenance = project.provenance || "core";
    dom.modalWave.textContent = CATEGORY_LABELS[project.id] || "Project";

    if (dom.modalProvenance) {
      const prov = PROVENANCE_MAP[project.provenance || "core"];
      if (prov) {
        dom.modalProvenance.className = `provenance-pill ${prov.pillClass}`;
        dom.modalProvenance.textContent = prov.title;
        dom.modalProvenance.hidden = false;
      } else {
        dom.modalProvenance.hidden = true;
      }
    }

    if (dom.modalStatus) {
      const ready = isDeliverableReady(project);
      if (ready) {
        dom.modalStatus.hidden = true;
      } else {
        const pill = createStatusPill(project.status);
        dom.modalStatus.replaceWith(pill);
        dom.modalStatus = pill;
        dom.modalStatus.hidden = false;
      }
    }

    dom.modalTitle.textContent = project.title;
    if (dom.modalMetric) {
      dom.modalMetric.replaceChildren();
      const parts = String(project.metric || "")
        .split("·")
        .map((part) => part.trim())
        .filter(Boolean);
      for (const part of parts) {
        const li = document.createElement("li");
        li.className = "modal-stat-pill";
        li.textContent = part;
        dom.modalMetric.appendChild(li);
      }
      dom.modalMetric.hidden = parts.length === 0;
    }

    if (dom.modalThumbFrame && dom.modalThumb) {
      if (project.thumbnail) {
        dom.modalThumb.removeAttribute("src");
        dom.modalThumb.src = project.thumbnail;
        dom.modalThumb.alt = project.thumbnailAlt || `Visual preview of ${project.title}`;
        if (dom.modalDocFilename) {
          dom.modalDocFilename.textContent = formatModalDocFilename(project);
        }
        dom.modalThumbFrame.hidden = false;
      } else {
        dom.modalThumbFrame.hidden = true;
      }
    }

    dom.modalTools.replaceChildren();
    for (const tool of project.tools || []) {
      const li = document.createElement("li");
      li.className = "tool-tag";
      li.textContent = tool;
      dom.modalTools.appendChild(li);
    }

    const cs = project.caseStudy || {};
    dom.csGoal.textContent = cs.projectGoalAndAudience || "";
    dom.csScope.textContent = cs.scopeAndOwnership || "";
    dom.csTools.textContent = cs.toolsAndWorkflow || "";
    dom.csEditorial.textContent = cs.keyEditorialDecisions || "";

    if (dom.csArtifactLinks) {
      dom.csArtifactLinks.replaceChildren();
      const primaryUrl = (project.liveUrl || "").trim();
      for (const item of project.extraLinks || []) {
        if (!item || !item.url || !item.label) continue;
        if (item.url.trim() === primaryUrl) continue;
        const a = document.createElement("a");
        a.className = "artifact-link";
        a.href = item.url;
        a.target = "_blank";
        a.rel = "noopener noreferrer";
        a.textContent = `${item.label} ↗`;
        dom.csArtifactLinks.appendChild(a);
      }
      const hasExtras = dom.csArtifactLinks.childElementCount > 0;
      dom.csArtifactLinks.hidden = !hasExtras;
      if (dom.csDeliverablesSection) {
        dom.csDeliverablesSection.hidden = !hasExtras;
      }
    }

    const scrollEl = dom.modal.querySelector(".modal-scroll");
    if (scrollEl) scrollEl.scrollTop = 0;

    dom.modalActions.replaceChildren();
    const sourceUrl = resolveSourceUrl(project);
    if (/^https?:\/\//i.test(sourceUrl) || window.location.pathname.includes("/00-portfolio-hub/")) {
      const srcBtn = document.createElement("a");
      srcBtn.className = "btn-secondary";
      srcBtn.href = sourceUrl;
      if (/^https?:\/\//i.test(sourceUrl)) {
        srcBtn.target = "_blank";
        srcBtn.rel = "noopener noreferrer";
      }
      srcBtn.appendChild(createButtonLabel("View Source ↗"));
      dom.modalActions.appendChild(srcBtn);
    }

    if (isDeliverableReady(project)) {
      const openBtn = document.createElement("a");
      openBtn.className = "btn-primary";
      openBtn.href = project.liveUrl;
      openBtn.target = "_blank";
      openBtn.rel = "noopener noreferrer";
      openBtn.appendChild(createButtonLabel("View Project"));
      dom.modalActions.appendChild(openBtn);
    }

    lockBackgroundScroll();
    if (!dom.modal.open) {
      dom.modal.showModal();
    }
    updateModalScrollFades();
    requestAnimationFrame(updateModalScrollFades);
  }

  function bindEvents() {
    if (dom.themeToggle) {
      dom.themeToggle.addEventListener("click", toggleTheme);
    }

    // Reset button visual focus/hover state immediately after touch taps
    document.addEventListener("pointerup", (event) => {
      if (event.pointerType !== "touch") return;
      const target = event.target instanceof Element ? event.target.closest("button, a") : null;
      if (target instanceof HTMLElement) {
        setTimeout(() => target.blur(), 0);
      }
    }, { passive: true });

    if (dom.pageBackToTop) {
      dom.pageBackToTop.addEventListener("click", () => {
        window.scrollTo({ top: 0, behavior: "smooth" });
      });
    }

    if (dom.modalBackToTop && dom.modalScroll) {
      dom.modalBackToTop.addEventListener("click", () => {
        dom.modalScroll.scrollTo({ top: 0, behavior: "smooth" });
      });
    }

    window.addEventListener("storage", (e) => {
      if (e.key === "color-scheme") {
        applyTheme(getStoredTheme(), { instant: true });
      }
    });

    window.addEventListener("scroll", syncViewportState, { passive: true });
    window.addEventListener("resize", syncViewportState, { passive: true });
    window.addEventListener("orientationchange", () => {
      syncViewportState();
      setTimeout(syncViewportState, 160);
    }, { passive: true });
    if (window.visualViewport) {
      window.visualViewport.addEventListener("resize", syncViewportState, { passive: true });
      window.visualViewport.addEventListener("scroll", syncViewportState, { passive: true });
    }
    window.addEventListener("load", syncViewportState);
    if (document.fonts && document.fonts.ready) {
      document.fonts.ready.then(syncViewportState).catch(() => {});
    }

    // Immediate real-time sync whenever responsive media breakpoints cross during live resize
    const watchedBreakpoints = [
      "(max-width: 559px)",
      "(max-width: 799px)",
      "(max-width: 839px)",
      "(max-height: 435px)",
      "(max-height: 639px)",
      "(min-height: 820px)",
      "(min-aspect-ratio: 16/10)",
      "(hover: none) and (pointer: coarse)"
    ];
    for (const query of watchedBreakpoints) {
      const mql = window.matchMedia(query);
      if (typeof mql.addEventListener === "function") {
        mql.addEventListener("change", () => {
          syncDeviceClass();
          syncViewportState();
        });
      }
    }

    if (typeof ResizeObserver === "function") {
      const ro = new ResizeObserver(syncViewportState);
      if (document.documentElement) ro.observe(document.documentElement);
      if (document.body) ro.observe(document.body);
    }
    updatePageScrollFades();
    bindKeyboardShortcuts();

    if (dom.pageType !== "samples") return;

    if (dom.filterPopoverBtn && dom.filterPopoverMenu) {
      dom.filterPopoverBtn.addEventListener("click", (event) => {
        event.stopPropagation();
        const isOpen = dom.filterPopoverBtn.getAttribute("aria-expanded") === "true";
        setFilterPopoverOpen(!isOpen);
      });

      for (const item of dom.filterMenuItems) {
        item.addEventListener("click", () => {
          setFilterPopoverOpen(false);
          renderSamplesView(item.dataset.track || "all", { updateHash: true });
        });
      }

      if (dom.filterBackdrop) {
        dom.filterBackdrop.addEventListener("click", () => {
          setFilterPopoverOpen(false);
        });
      }

      document.addEventListener("click", (event) => {
        if (dom.filterPopoverMenu.hidden) return;
        const target = event.target instanceof Node ? event.target : null;
        if (target && dom.filterPopoverWrap && !dom.filterPopoverWrap.contains(target)) {
          setFilterPopoverOpen(false);
        }
      });

      document.addEventListener("keydown", (event) => {
        if (event.key === "Escape" && !dom.filterPopoverMenu.hidden) {
          setFilterPopoverOpen(false);
          dom.filterPopoverBtn.focus();
        }
      });

      window.addEventListener("resize", () => {
        if (!dom.filterPopoverMenu.hidden) {
          setFilterPopoverOpen(false);
        }
      }, { passive: true });
    }

    for (const tab of dom.tabs) {
      tab.addEventListener("click", () => {
        renderSamplesView(tab.dataset.track || "all", { updateHash: true });
      });

      tab.addEventListener("keydown", (event) => {
        const currentIndex = dom.tabs.indexOf(tab);
        if (currentIndex === -1) return;
        let nextIndex = -1;
        if (event.key === "ArrowRight") nextIndex = (currentIndex + 1) % dom.tabs.length;
        else if (event.key === "ArrowLeft") nextIndex = (currentIndex - 1 + dom.tabs.length) % dom.tabs.length;
        else if (event.key === "Home") nextIndex = 0;
        else if (event.key === "End") nextIndex = dom.tabs.length - 1;

        if (nextIndex !== -1) {
          event.preventDefault();
          const nextTab = dom.tabs[nextIndex];
          nextTab.focus();
          renderSamplesView(nextTab.dataset.track || "all", { updateHash: true });
        }
      });
    }

    window.addEventListener("hashchange", () => {
      const raw = window.location.hash.replace(/^#/, "").trim().toLowerCase();
      if (raw && !VALID_TRACKS.has(raw)) return;
      const hashTrack = getTrackFromHash();
      if (hashTrack !== state.activeTrack) {
        renderSamplesView(hashTrack, { updateHash: false });
      }
    });

    document.addEventListener("click", (event) => {
      const target = event.target instanceof Element ? event.target : null;
      if (!target) return;

      if (target.closest('[aria-disabled="true"]')) {
        event.preventDefault();
        return;
      }

      const caseStudyTrigger = target.closest("[data-open-case-study]");
      if (caseStudyTrigger) {
        openCaseStudyModal(caseStudyTrigger.getAttribute("data-open-case-study"));
      }
    });

    if (dom.modal) {
      // Only the explicit X button inside the modal header may close the popup
      dom.modal.addEventListener("cancel", (event) => {
        event.preventDefault();
      });

      dom.modal.addEventListener("close", () => {
        dom.modal.returnValue = "";
        state.activeModalProjectId = null;
        setBackToTopVisible(dom.modalBackToTop, false);
        unlockBackgroundScroll();
      });

      // Block wheel/touch scroll outside .modal-scroll and prevent boundary chaining to the background page
      dom.modal.addEventListener("wheel", (event) => {
        const scroller = dom.modalScroll;
        const target = event.target instanceof Node ? event.target : null;
        if (!scroller || !target || !scroller.contains(target)) {
          event.preventDefault();
          return;
        }
        const atTop = scroller.scrollTop <= 0 && event.deltaY < 0;
        const atBottom =
          scroller.scrollTop + scroller.clientHeight >= scroller.scrollHeight - 1 &&
          event.deltaY > 0;
        if (atTop || atBottom) {
          event.preventDefault();
        }
      }, { passive: false });

      dom.modal.addEventListener("touchmove", (event) => {
        const scroller = dom.modalScroll;
        const target = event.target instanceof Node ? event.target : null;
        if (!scroller || !target || !scroller.contains(target)) {
          event.preventDefault();
        }
      }, { passive: false });

      if (dom.modalScroll) {
        dom.modalScroll.addEventListener("scroll", updateModalScrollFades, { passive: true });
        if (dom.modalThumb) {
          dom.modalThumb.addEventListener("load", updateModalScrollFades, { passive: true });
        }
        if (typeof ResizeObserver === "function") {
          const modalRo = new ResizeObserver(() => {
            if (dom.modal.open) updateModalScrollFades();
          });
          modalRo.observe(dom.modalScroll);
        }
        window.addEventListener("resize", () => {
          if (dom.modal.open) updateModalScrollFades();
        }, { passive: true });
      }
    }
  }

  let shortcutsDialog = null;

  function ensureShortcutsDialog() {
    if (shortcutsDialog) return shortcutsDialog;

    const dialog = document.createElement("dialog");
    dialog.id = "shortcuts-modal";
    dialog.className = "shortcuts-modal";
    dialog.setAttribute("aria-labelledby", "shortcuts-modal-title");

    const groups = [
      {
        heading: "Navigation",
        rows: [
          ["About Me", ["A"]],
          ["Projects", ["P"]],
          ["Work Experience", ["E"]]
        ]
      },
      {
        heading: "Projects Page",
        rows: [
          ["Filter: All / APIs / DITA / Visual", ["1", "2", "3", "4"]],
          ["Toggle filter menu (compact view)", ["F"]],
          ["Previous / Next Case Study", ["←", "→"]]
        ]
      },
      {
        heading: "General",
        rows: [
          ["Toggle Light / Dark theme", ["T"]],
          ["Show or hide shortcuts", ["?"]],
          ["Close open dialog or menu", ["Esc"]]
        ]
      }
    ];

    const topbar = document.createElement("div");
    topbar.className = "shortcuts-topbar";

    const title = document.createElement("h2");
    title.id = "shortcuts-modal-title";
    title.className = "shortcuts-title";
    title.textContent = "Keyboard Shortcuts";

    const closeBtn = document.createElement("button");
    closeBtn.type = "button";
    closeBtn.className = "shortcuts-close-btn";
    closeBtn.setAttribute("aria-label", "Close keyboard shortcuts");
    closeBtn.title = "Close (Esc)";
    closeBtn.innerHTML = '<svg aria-hidden="true" viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M18 6 6 18M6 6l12 12"/></svg>';
    closeBtn.addEventListener("click", () => dialog.close());

    topbar.append(title, closeBtn);

    const body = document.createElement("div");
    body.className = "shortcuts-body";

    for (const group of groups) {
      const section = document.createElement("section");
      section.className = "shortcuts-group";

      const h3 = document.createElement("h3");
      h3.textContent = group.heading;
      section.appendChild(h3);

      for (const [label, keys] of group.rows) {
        const row = document.createElement("div");
        row.className = "shortcuts-row";

        const desc = document.createElement("span");
        desc.textContent = label;

        const keyWrap = document.createElement("span");
        keyWrap.className = "shortcuts-keys";
        for (const k of keys) {
          const kbd = document.createElement("kbd");
          kbd.className = "kbd-key";
          kbd.textContent = k;
          keyWrap.appendChild(kbd);
        }

        row.append(desc, keyWrap);
        section.appendChild(row);
      }
      body.appendChild(section);
    }

    dialog.append(topbar, body);
    dialog.addEventListener("click", (event) => {
      if (event.target === dialog) {
        dialog.close();
      }
    });

    document.body.appendChild(dialog);
    shortcutsDialog = dialog;
    return dialog;
  }

  function toggleShortcutsDialog() {
    const dialog = ensureShortcutsDialog();
    if (dialog.open) {
      dialog.close();
    } else {
      dialog.showModal();
    }
  }

  function isEditableTarget(target) {
    if (!(target instanceof Element)) return false;
    const tag = target.tagName;
    return (
      tag === "INPUT" ||
      tag === "TEXTAREA" ||
      tag === "SELECT" ||
      Boolean(target.closest('[contenteditable="true"], [contenteditable=""]'))
    );
  }

  function navigateToPage(targetPage, href) {
    if (dom.pageType === targetPage) {
      window.scrollTo({ top: 0, behavior: "smooth" });
      return;
    }
    window.location.href = href;
  }

  function stepCaseStudyModal(delta) {
    if (!dom.modal || !dom.modal.open || state.visibleProjectIds.length < 2) return;
    const idx = state.visibleProjectIds.indexOf(String(state.activeModalProjectId));
    if (idx === -1) return;
    const nextIdx = (idx + delta + state.visibleProjectIds.length) % state.visibleProjectIds.length;
    openCaseStudyModal(state.visibleProjectIds[nextIdx]);
  }

  function bindKeyboardShortcuts() {
    if (dom.themeToggle) {
      dom.themeToggle.title = "Toggle light and dark theme (T)";
    }
    if (dom.modal) {
      const closeBtn = dom.modal.querySelector(".modal-close-btn");
      if (closeBtn) closeBtn.title = "Close case study (Esc)";
    }

    document.addEventListener("keydown", (event) => {
      if (event.defaultPrevented || event.ctrlKey || event.metaKey || event.altKey) return;
      if (isEditableTarget(event.target)) return;

      const key = event.key;
      const lower = key.toLowerCase();

      // 1. Toggle keyboard shortcuts dialog with ?
      if (key === "?" || (key === "/" && event.shiftKey)) {
        event.preventDefault();
        toggleShortcutsDialog();
        return;
      }

      // 2. While shortcuts dialog is open, only Escape closes it
      if (shortcutsDialog && shortcutsDialog.open) {
        if (key === "Escape") {
          event.preventDefault();
          shortcutsDialog.close();
        }
        return;
      }

      // 3. While Case Study modal is open: Esc closes, Left/Right cycles projects, T toggles theme
      if (dom.modal && dom.modal.open) {
        if (key === "Escape") {
          event.preventDefault();
          dom.modal.close();
        } else if (key === "ArrowLeft") {
          event.preventDefault();
          stepCaseStudyModal(-1);
        } else if (key === "ArrowRight") {
          event.preventDefault();
          stepCaseStudyModal(1);
        } else if (lower === "t") {
          event.preventDefault();
          toggleTheme();
        }
        return;
      }

      // 4. Global shortcuts
      if (lower === "t") {
        event.preventDefault();
        toggleTheme();
        return;
      }
      if (lower === "a") {
        event.preventDefault();
        navigateToPage("about", "./index.html");
        return;
      }
      if (lower === "p") {
        event.preventDefault();
        navigateToPage("samples", "./samples.html");
        return;
      }
      if (lower === "e") {
        event.preventDefault();
        navigateToPage("experience", "./experience.html");
        return;
      }

      // 5. Projects page shortcuts (1-4 track filters, F compact filter menu)
      if (dom.pageType === "samples") {
        const trackMap = { "1": "all", "2": "software", "3": "enterprise", "4": "freelance" };
        if (Object.prototype.hasOwnProperty.call(trackMap, key)) {
          event.preventDefault();
          if (dom.filterPopoverMenu && !dom.filterPopoverMenu.hidden) {
            setFilterPopoverOpen(false);
          }
          renderSamplesView(trackMap[key], { updateHash: true });
          return;
        }
        if (lower === "f" && dom.filterPopoverWrap && dom.filterPopoverBtn) {
          if (getComputedStyle(dom.filterPopoverWrap).display !== "none") {
            event.preventDefault();
            const isOpen = dom.filterPopoverBtn.getAttribute("aria-expanded") === "true";
            setFilterPopoverOpen(!isOpen);
          }
        }
      }
    });
  }

  async function fetchJsonWithRetry(url, attempts = 2) {
    let lastErr;
    for (let i = 0; i < attempts; i++) {
      try {
        const res = await fetch(url);
        if (!res.ok) {
          throw new Error(`HTTP ${res.status}`);
        }
        return await res.json();
      } catch (err) {
        lastErr = err;
        if (i < attempts - 1) {
          await new Promise((r) => setTimeout(r, 350));
        }
      }
    }
    throw lastErr;
  }

  function markScrollReady() {
    requestAnimationFrame(() => {
      updatePageScrollFades();
      requestAnimationFrame(() => {
        if (document.body) document.body.classList.add("is-scroll-ready");
      });
    });
  }

  async function init() {
    syncDeviceClass();
    bindEvents();

    if (dom.pageType === "error") {
      markScrollReady();
      return;
    }

    if (dom.pageType === "about" || dom.pageType === "experience") {
      markScrollReady();
      const configData = await fetchJsonWithRetry("./data/site-config.json", 2).catch(() => null);
      if (configData && typeof configData === "object") {
        applySiteConfig(configData);
      }
      updatePageScrollFades();
      return;
    }

    try {
      const [configData, projectsData] = await Promise.all([
        fetchJsonWithRetry("./data/site-config.json", 2).catch(() => null),
        fetchJsonWithRetry("./data/projects.json", 2)
      ]);

      if (configData && typeof configData === "object") {
        applySiteConfig(configData);
      }

      if (!Array.isArray(projectsData)) {
        throw new Error("Invalid manifest format in data/projects.json: expected an array.");
      }

      state.projects = projectsData;
      renderSamplesView(getTrackFromHash(), { updateHash: false });
      markScrollReady();
    } catch (err) {
      markScrollReady();
      if (dom.catalogGroups) {
        dom.catalogGroups.replaceChildren();
        dom.catalogGroups.removeAttribute("aria-busy");
      }
      if (dom.errorBanner) {
        dom.errorBanner.hidden = false;
        dom.errorBanner.textContent = `Unable to load portfolio projects: ${err instanceof Error ? err.message : String(err)}`;
      }
    }
  }

  init();
})();
