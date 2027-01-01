const LEDGER_I18N = {
  pl: {
    title: "Bilans Energii",
    active: "Aktywny",
    observer: "Obserwator",
    sincePrefix: "od",
    costNetMonth: "Koszt netto (miesiąc)",
    surplusNetMonth: "Nadwyżka netto (miesiąc)",
    costSub: "bez opłat stałych OSD",
    surplusSub: "eksport przewyższa zakup",
    today: "Dziś",
    todayCostSub: "koszt netto",
    todaySurplusSub: "nadwyżka netto",
    noData: "Brak danych",
    gridImport: "Zakup z sieci",
    gridExport: "Eksport / Depozyt",
    avgBuyPrice: "Średnia cena zakupu",
    tariffAvg: "Średnia taryfy",
    cheaper: "taniej",
    pricier: "drożej",
    cheapShare: "Pobór w tanich godzinach",
    batteryWork: "Praca magazynu (miesiąc)",
    cycleSingle: "pełnego cyklu",
    cyclePlural: "pełnych cykli",
    efcTooltip: "EFC — ekwiwalent pełnych cykli rozładowania 0–100%",
    coverage: "Kompletność danych",
    nettingOn: "Bilansowanie 1h",
    nettingOff: "Bez bilansowania 1h",
    missingHint: "Brak encji Energy Ledger — poczekaj na pierwszy zapis po restarcie HA.",
    qualityHint: "Status danych",
    months: [
      "Styczeń", "Luty", "Marzec", "Kwiecień", "Maj", "Czerwiec",
      "Lipiec", "Sierpień", "Wrzesień", "Październik", "Listopad", "Grudzień",
    ],
  },
  en: {
    title: "Energy Balance",
    active: "Active",
    observer: "Observer",
    sincePrefix: "since",
    costNetMonth: "Net cost (month)",
    surplusNetMonth: "Net surplus (month)",
    costSub: "excl. fixed grid fees",
    surplusSub: "export exceeds import",
    today: "Today",
    todayCostSub: "net cost",
    todaySurplusSub: "net surplus",
    noData: "No data",
    gridImport: "Grid import",
    gridExport: "Grid export",
    avgBuyPrice: "Avg. purchase price",
    tariffAvg: "Tariff average",
    cheaper: "cheaper",
    pricier: "higher",
    cheapShare: "Off-peak import share",
    batteryWork: "Battery work (month)",
    cycleSingle: "full cycle",
    cyclePlural: "full cycles",
    efcTooltip: "EFC — Equivalent Full Cycles (0–100% discharge)",
    coverage: "Data completeness",
    nettingOn: "1h netting",
    nettingOff: "No 1h netting",
    missingHint: "Energy Ledger entities missing — wait for the first tick after HA restart.",
    qualityHint: "Data status",
    months: [
      "January", "February", "March", "April", "May", "June",
      "July", "August", "September", "October", "November", "December",
    ],
  },
};

const LEDGER_SUFFIXES = {
  netMonth: ["energy_ledger_bilans_miesiac", "energy_ledger_net_cost_month"],
  netToday: ["energy_ledger_bilans_dzis", "energy_ledger_net_cost_today"],
  importMonth: ["energy_ledger_zakup_miesiac", "energy_ledger_import_cost_month"],
  exportMonth: ["energy_ledger_eksport_miesiac", "energy_ledger_export_revenue_month"],
  avgBuyPrice: ["energy_ledger_srednia_cena_zakupu", "energy_ledger_avg_buy_price_month"],
  cheapShare: ["energy_ledger_udzial_taniego_poboru", "energy_ledger_cheap_import_share_month"],
  cyclesMonth: ["energy_ledger_cykle_baterii", "energy_ledger_battery_cycles_month"],
  coverage: ["energy_ledger_pokrycie_danych", "energy_ledger_data_coverage"],
  mode: ["energy_ledger_tryb", "energy_ledger_mode"],
  quality: ["energy_ledger_jakosc", "energy_ledger_quality"],
};

class SmartStorageLedgerCard extends HTMLElement {
  setConfig(config) {
    this.config = config || {};
    this._entityMap = {
      netMonth: this.config.entity_net_cost_month || null,
      netToday: this.config.entity_net_cost_today || null,
      importMonth: this.config.entity_import_cost_month || null,
      exportMonth: this.config.entity_export_revenue_month || null,
      avgBuyPrice: this.config.entity_avg_buy_price_month || null,
      cheapShare: this.config.entity_cheap_import_share_month || null,
      cyclesMonth: this.config.entity_battery_cycles_month || null,
      coverage: this.config.entity_coverage || null,
      mode: this.config.entity_mode || null,
      quality: this.config.entity_quality || null,
    };
    this._resolvedCache = {};
    this._lastRenderKey = null;
    if (this._hass && this._card) {
      this._render();
    }
  }

  getCardSize() {
    return 5;
  }

  getGridOptions() {
    return {
      columns: 12,
      rows: "auto",
      min_columns: 6,
      min_rows: 3,
    };
  }

  set hass(hass) {
    this._hass = hass;
    if (!this._card) {
      this._build();
    }
    this._render();
  }

  _lang() {
    const raw = (this._hass?.locale?.language || this._hass?.language || "pl").toLowerCase();
    return raw.startsWith("pl") ? "pl" : "en";
  }

  _t() {
    return LEDGER_I18N[this._lang()] || LEDGER_I18N.pl;
  }

  _isDark() {
    if (this._hass?.themes && typeof this._hass.themes.darkMode === "boolean") {
      return this._hass.themes.darkMode;
    }
    return true;
  }

  _currency() {
    const cur = (this._hass?.config?.currency || "PLN").toUpperCase();
    if (cur === "PLN" && this._lang() === "pl") return "zł";
    return cur;
  }

  _fmtNum(v, decimals = 2) {
    if (!Number.isFinite(v)) return "-";
    const fixed = v.toFixed(decimals);
    return this._lang() === "pl" ? fixed.replace(".", ",") : fixed;
  }

  _fmtMoney(v, showPlus = false) {
    if (!Number.isFinite(v)) return "-";
    const sign = showPlus && v > 0 ? "+" : "";
    return `${sign}${this._fmtNum(v, 2)} ${this._currency()}`;
  }

  _fmtPeriod(isoStr) {
    const t = this._t();
    const now = new Date();
    const monthLabel = `${t.months[now.getMonth()]} ${now.getFullYear()}`;
    if (!isoStr || typeof isoStr !== "string") return monthLabel;
    const d = new Date(isoStr);
    if (Number.isNaN(d.getTime())) return monthLabel;
    const pad = (n) => String(n).padStart(2, "0");
    const since = `${pad(d.getDate())}.${pad(d.getMonth() + 1)}, ${pad(d.getHours())}:${pad(d.getMinutes())}`;
    return `${monthLabel} · ${t.sincePrefix} ${since}`;
  }

  _fireMoreInfo(entityId) {
    if (!entityId) return;
    this.dispatchEvent(
      new CustomEvent("hass-more-info", {
        bubbles: true,
        composed: true,
        detail: { entityId },
      })
    );
  }

  _resolve(key) {
    const configured = this._entityMap?.[key];
    if (configured) return configured;
    const cached = this._resolvedCache?.[key];
    if (cached && this._hass?.states?.[cached]) return cached;
    if (!this._hass?.states) return null;
    const suffixes = LEDGER_SUFFIXES[key] || [];
    const keys = Object.keys(this._hass.states);
    for (const suf of suffixes) {
      const exact = keys.find((k) => k.startsWith("sensor.smart_storage_ems") && k.endsWith(suf));
      if (exact) {
        this._resolvedCache[key] = exact;
        return exact;
      }
    }
    for (const suf of suffixes) {
      const re = new RegExp(`_${suf}(_\\d+)?$`);
      const match = keys.find((k) => k.startsWith("sensor.") && re.test(k));
      if (match) {
        this._resolvedCache[key] = match;
        return match;
      }
    }
    return null;
  }

  _state(entityId) {
    if (!entityId || !this._hass?.states) return null;
    return this._hass.states[entityId] || null;
  }

  _num(entityId) {
    const st = this._state(entityId);
    if (!st || st.state === "unknown" || st.state === "unavailable") return null;
    const v = Number(st.state);
    return Number.isFinite(v) ? v : null;
  }

  _str(entityId) {
    const st = this._state(entityId);
    if (!st || st.state === "unknown" || st.state === "unavailable") return null;
    return String(st.state);
  }

  _build() {
    this.style.display = "block";
    this.style.width = "100%";
    this.style.overflowAnchor = "none";

    this._card = document.createElement("ha-card");
    this._card.style.display = "block";
    this._card.style.width = "100%";
    this._card.style.overflowAnchor = "none";
    this._card.style.background = "transparent";
    this._card.style.border = "none";
    this._card.style.boxShadow = "none";
    this._card.style.overflow = "hidden";

    const style = document.createElement("style");
    style.textContent = `
      .ld-root {
        --ld-bg: linear-gradient(160deg, #0b1222 0%, #111c33 55%, #0f172a 100%);
        --ld-border: rgba(56, 189, 248, 0.24);
        --ld-shadow: 0 10px 30px rgba(2, 6, 23, 0.45);
        --ld-surface: rgba(30, 41, 59, 0.55);
        --ld-surface-hover: rgba(30, 41, 59, 0.8);
        --ld-surface-border: rgba(148, 163, 184, 0.14);
        --ld-text: #f8fafc;
        --ld-muted: #94a3b8;
        --ld-pos: #34d399;
        --ld-pos-bg: rgba(52, 211, 153, 0.14);
        --ld-accent: #38bdf8;
        --ld-warn: #fbbf24;
        --ld-warn-bg: rgba(251, 191, 36, 0.14);
        --ld-err: #fb7185;
        --ld-err-bg: rgba(251, 113, 133, 0.14);
        --ld-track: rgba(148, 163, 184, 0.16);
        --ld-sep: rgba(148, 163, 184, 0.14);

        width: 100%;
        min-width: 0;
        background: var(--ld-bg);
        border: 1px solid var(--ld-border);
        box-shadow: var(--ld-shadow);
        border-radius: 18px;
        padding: 16px;
        color: var(--ld-text);
        font-family: inherit;
        font-variant-numeric: tabular-nums;
        container-type: inline-size;
        display: flex;
        flex-direction: column;
        gap: 12px;
        box-sizing: border-box;
        overflow: hidden;
        overflow-anchor: none;
      }
      .ld-root *, .ld-root *::before, .ld-root *::after {
        box-sizing: border-box;
      }
      .ld-root.ld-light {
        --ld-bg: var(--ha-card-background, var(--card-background-color, #ffffff));
        --ld-border: var(--ha-card-border-color, var(--divider-color, rgba(15, 23, 42, 0.12)));
        --ld-shadow: var(--ha-card-box-shadow, 0 4px 18px rgba(15, 23, 42, 0.08));
        --ld-surface: var(--secondary-background-color, #f4f6f9);
        --ld-surface-hover: rgba(15, 23, 42, 0.06);
        --ld-surface-border: rgba(15, 23, 42, 0.08);
        --ld-text: var(--primary-text-color, #0f172a);
        --ld-muted: var(--secondary-text-color, #475569);
        --ld-pos: #15803d;
        --ld-pos-bg: rgba(21, 128, 61, 0.12);
        --ld-accent: #0369a1;
        --ld-warn: #b45309;
        --ld-warn-bg: rgba(180, 83, 9, 0.12);
        --ld-err: #b91c1c;
        --ld-err-bg: rgba(185, 28, 28, 0.12);
        --ld-track: rgba(15, 23, 42, 0.1);
        --ld-sep: rgba(15, 23, 42, 0.1);
      }
      .ld-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 10px;
      }
      .ld-brand {
        display: flex;
        align-items: center;
        gap: 10px;
        min-width: 0;
      }
      .ld-logo {
        width: 34px;
        height: 34px;
        border-radius: 10px;
        flex-shrink: 0;
        background: linear-gradient(135deg, #10b981 0%, #0ea5e9 100%);
        display: grid;
        place-items: center;
        box-shadow: 0 4px 12px rgba(14, 165, 233, 0.25);
      }
      .ld-logo svg {
        width: 18px;
        height: 18px;
        stroke: #ffffff;
        fill: none;
        stroke-width: 2;
        stroke-linecap: round;
        stroke-linejoin: round;
      }
      .ld-title-wrap { min-width: 0; }
      .ld-title {
        font-size: 1.05rem;
        font-weight: 700;
        line-height: 1.2;
        color: var(--ld-text);
      }
      .ld-period {
        font-size: 0.74rem;
        color: var(--ld-muted);
        margin-top: 2px;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
      }
      .ld-pill {
        font-size: 0.7rem;
        font-weight: 700;
        padding: 4px 10px;
        border-radius: 999px;
        white-space: nowrap;
        flex-shrink: 0;
      }
      .ld-pill.active { background: var(--ld-pos-bg); color: var(--ld-pos); }
      .ld-pill.observer { background: var(--ld-warn-bg); color: var(--ld-warn); }

      .ld-hero-grid {
        display: grid;
        grid-template-columns: minmax(0, 1.55fr) minmax(0, 1fr);
        gap: 8px;
        width: 100%;
      }
      .ld-flow-grid {
        display: grid;
        grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
        gap: 8px;
        width: 100%;
      }
      .ld-box {
        background: var(--ld-surface);
        border: 1px solid var(--ld-surface-border);
        border-radius: 12px;
        padding: 12px;
        transition: background 0.15s;
        min-width: 0;
      }
      .ld-box.clickable { cursor: pointer; }
      .ld-box.clickable:hover { background: var(--ld-surface-hover); }
      .ld-lbl {
        font-size: 0.74rem;
        color: var(--ld-muted);
        font-weight: 500;
      }
      .ld-hero-val {
        font-size: 1.85rem;
        font-weight: 800;
        letter-spacing: -0.03em;
        line-height: 1.15;
        margin-top: 4px;
      }
      .ld-today-val {
        font-size: 1.18rem;
        font-weight: 700;
        line-height: 1.2;
        margin-top: 6px;
      }
      .ld-sub {
        font-size: 0.72rem;
        color: var(--ld-muted);
        margin-top: 3px;
      }
      .ld-c-pos { color: var(--ld-pos); }
      .ld-c-cost { color: var(--ld-text); }

      .ld-flow-val {
        font-size: 1.06rem;
        font-weight: 700;
        margin-top: 4px;
      }
      .ld-flow-kwh {
        font-size: 0.78rem;
        color: var(--ld-muted);
        margin-top: 2px;
      }
      .ld-microbar {
        height: 3px;
        border-radius: 999px;
        background: var(--ld-track);
        margin-top: 8px;
        overflow: hidden;
      }
      .ld-microbar > div {
        height: 100%;
        border-radius: 999px;
        transition: width 0.25s ease;
      }

      .ld-eff {
        background: var(--ld-surface);
        border: 1px solid var(--ld-surface-border);
        border-left: 3px solid var(--ld-pos);
        border-radius: 12px;
        padding: 12px;
        display: grid;
        gap: 10px;
      }
      .ld-eff-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 8px;
      }
      .ld-price-right {
        text-align: right;
        display: flex;
        align-items: center;
        gap: 6px;
        flex-wrap: wrap;
        justify-content: flex-end;
      }
      .ld-price-main {
        font-size: 0.96rem;
        font-weight: 700;
      }
      .ld-delta {
        font-size: 0.7rem;
        font-weight: 700;
        padding: 2px 7px;
        border-radius: 999px;
        white-space: nowrap;
      }
      .ld-delta.good { background: var(--ld-pos-bg); color: var(--ld-pos); }
      .ld-delta.warn { background: var(--ld-warn-bg); color: var(--ld-warn); }

      .ld-bar-head {
        display: flex;
        justify-content: space-between;
        font-size: 0.78rem;
        margin-bottom: 5px;
      }
      .ld-bar-head strong { font-weight: 700; }
      .ld-bar-track {
        height: 8px;
        border-radius: 999px;
        background: var(--ld-track);
        overflow: hidden;
      }
      .ld-bar-fill {
        height: 100%;
        border-radius: 999px;
        background: linear-gradient(90deg, #22c55e 0%, #38bdf8 100%);
        transition: width 0.25s ease;
      }

      .ld-cycles-row {
        padding-top: 9px;
        border-top: 1px solid var(--ld-sep);
        display: flex;
        justify-content: space-between;
        align-items: center;
        font-size: 0.78rem;
        gap: 8px;
      }
      .ld-cycles-row span { color: var(--ld-muted); }
      .ld-cycles-row strong { color: var(--ld-text); font-weight: 700; }

      .ld-footer {
        display: flex;
        justify-content: space-between;
        align-items: center;
        font-size: 0.72rem;
        color: var(--ld-muted);
        padding: 0 2px;
        gap: 8px;
      }
      .ld-cov {
        display: inline-flex;
        align-items: center;
        gap: 6px;
      }
      .ld-dot {
        width: 7px;
        height: 7px;
        border-radius: 50%;
        background: var(--ld-pos);
        flex-shrink: 0;
      }
      .ld-dot.warn { background: var(--ld-warn); }
      .ld-dot.err { background: var(--ld-err); }

      .ld-alert {
        display: none;
        font-size: 0.75rem;
        padding: 8px 10px;
        border-radius: 10px;
        font-weight: 600;
      }
      .ld-alert.warn {
        display: block;
        background: var(--ld-warn-bg);
        border-left: 3px solid var(--ld-warn);
        color: var(--ld-warn);
      }
      .ld-alert.err {
        display: block;
        background: var(--ld-err-bg);
        border-left: 3px solid var(--ld-err);
        color: var(--ld-err);
      }

      @container (max-width: 360px) {
        .ld-hero-grid { grid-template-columns: 1fr; }
        .ld-hero-val { font-size: 1.6rem; }
      }
    `;

    this._root = document.createElement("div");
    this._root.className = "ld-root";
    this._root.innerHTML = `
      <div class="ld-header">
        <div class="ld-brand">
          <div class="ld-logo">
            <svg viewBox="0 0 24 24"><path d="M13 2L3 14h7l-1 8 10-12h-7l1-8z"/></svg>
          </div>
          <div class="ld-title-wrap">
            <div class="ld-title" data-el="title"></div>
            <div class="ld-period" data-el="period"></div>
          </div>
        </div>
        <div class="ld-pill active" data-el="mode"></div>
      </div>

      <div class="ld-hero-grid">
        <div class="ld-box clickable" data-click="netMonth">
          <div class="ld-lbl" data-el="heroLbl"></div>
          <div class="ld-hero-val ld-c-cost" data-el="heroVal"></div>
          <div class="ld-sub" data-el="heroSub"></div>
        </div>
        <div class="ld-box clickable" data-click="netToday">
          <div class="ld-lbl" data-el="todayLbl"></div>
          <div class="ld-today-val ld-c-cost" data-el="todayVal"></div>
          <div class="ld-sub" data-el="todaySub"></div>
        </div>
      </div>

      <div class="ld-flow-grid">
        <div class="ld-box clickable" data-click="importMonth">
          <div class="ld-lbl" data-el="impLbl"></div>
          <div class="ld-flow-val" data-el="impVal"></div>
          <div class="ld-flow-kwh" data-el="impKwh"></div>
          <div class="ld-microbar"><div data-el="impBar" style="width:0%;background:#38bdf8;"></div></div>
        </div>
        <div class="ld-box clickable" data-click="exportMonth">
          <div class="ld-lbl" data-el="expLbl"></div>
          <div class="ld-flow-val ld-c-pos" data-el="expVal"></div>
          <div class="ld-flow-kwh" data-el="expKwh"></div>
          <div class="ld-microbar"><div data-el="expBar" style="width:0%;background:#34d399;"></div></div>
        </div>
      </div>

      <div class="ld-eff">
        <div class="ld-eff-row">
          <div>
            <div class="ld-lbl" data-el="avgLbl"></div>
            <div class="ld-sub" data-el="tariffAvg"></div>
          </div>
          <div class="ld-price-right">
            <span class="ld-price-main" data-el="avgBuy"></span>
            <span class="ld-delta good" data-el="delta" style="display:none;"></span>
          </div>
        </div>

        <div>
          <div class="ld-bar-head">
            <span class="ld-lbl" data-el="cheapLbl"></span>
            <strong data-el="cheapPct"></strong>
          </div>
          <div class="ld-bar-track">
            <div class="ld-bar-fill" data-el="cheapBar" style="width:0%;"></div>
          </div>
        </div>

        <div class="ld-cycles-row" data-el="cyclesRow">
          <span data-el="cyclesLbl"></span>
          <strong data-el="cyclesVal"></strong>
        </div>
      </div>

      <div class="ld-footer">
        <span class="ld-cov"><span class="ld-dot" data-el="dot"></span><span data-el="covText"></span></span>
        <span data-el="netting"></span>
      </div>

      <div class="ld-alert" data-el="alert"></div>
    `;

    this._els = {};
    this._root.querySelectorAll("[data-el]").forEach((node) => {
      this._els[node.getAttribute("data-el")] = node;
    });

    this._activeEntityIds = {};
    this._root.querySelectorAll("[data-click]").forEach((node) => {
      const key = node.getAttribute("data-click");
      node.addEventListener("click", () => {
        this._fireMoreInfo(this._activeEntityIds[key]);
      });
    });

    this._card.appendChild(style);
    this._card.appendChild(this._root);
    this.appendChild(this._card);
  }

  _render() {
    if (!this._hass || !this._root) return;

    const ids = {};
    for (const key of Object.keys(LEDGER_SUFFIXES)) {
      ids[key] = this._resolve(key);
    }
    this._activeEntityIds = ids;

    const lang = this._lang();
    const dark = this._isDark();
    const cur = this._currency();

    const netMonthSt = this._state(ids.netMonth);
    const impSt = this._state(ids.importMonth);
    const expSt = this._state(ids.exportMonth);
    const avgSt = this._state(ids.avgBuyPrice);
    const covSt = this._state(ids.coverage);

    const renderKey = [
      lang,
      dark ? "d" : "l",
      cur,
      this.config?.title || "",
      ...Object.keys(LEDGER_SUFFIXES).map((k) => {
        const st = this._state(ids[k]);
        return st ? `${st.state}|${st.last_updated}` : "";
      }),
      netMonthSt?.attributes?.month_started_at || "",
      covSt?.attributes?.month_started_at || "",
      impSt?.attributes?.import_kwh_month ?? "",
      expSt?.attributes?.export_kwh_month ?? "",
      avgSt?.attributes?.tariff_avg_buy_price_month ?? "",
      covSt?.attributes?.hourly_netting ?? "",
      covSt?.attributes?.low_confidence ?? "",
    ].join("||");

    if (this._lastRenderKey === renderKey) return;
    this._lastRenderKey = renderKey;

    const t = this._t();
    this._root.classList.toggle("ld-light", !dark);

    const netMonth = this._num(ids.netMonth);
    const netToday = this._num(ids.netToday);
    const importMonth = this._num(ids.importMonth);
    const exportMonth = this._num(ids.exportMonth);
    const avgPrice = this._num(ids.avgBuyPrice);
    const cheapShare = this._num(ids.cheapShare);
    const cycles = this._num(ids.cyclesMonth);
    const coverage = this._num(ids.coverage);
    const mode = this._str(ids.mode);
    const quality = this._str(ids.quality);

    const netMonthAttrs = netMonthSt?.attributes || {};
    const impAttrs = impSt?.attributes || {};
    const expAttrs = expSt?.attributes || {};
    const avgAttrs = avgSt?.attributes || {};
    const covAttrs = covSt?.attributes || {};

    const impKwh = Number(impAttrs.import_kwh_month);
    const expKwh = Number(expAttrs.export_kwh_month);
    const tariffAvg = Number(avgAttrs.tariff_avg_buy_price_month);
    const hourlyNetting = covAttrs.hourly_netting !== false;
    const lowConfidence = Boolean(covAttrs.low_confidence) || (coverage !== null && coverage < 90.0);
    const sinceIso =
      netMonthAttrs.month_started_at ||
      covAttrs.month_started_at ||
      netMonthAttrs.started_at ||
      covAttrs.started_at;

    // Header
    this._els.title.textContent = this.config?.title || t.title;
    this._els.period.textContent = this._fmtPeriod(sinceIso);
    const isObserver = mode === "observer";
    this._els.mode.textContent = isObserver ? t.observer : t.active;
    this._els.mode.className = `ld-pill ${isObserver ? "observer" : "active"}`;

    // Hero — Month
    if (netMonth !== null) {
      const isSurplus = netMonth <= 0;
      const absVal = Math.abs(netMonth);
      this._els.heroLbl.textContent = isSurplus ? t.surplusNetMonth : t.costNetMonth;
      this._els.heroVal.textContent = isSurplus ? this._fmtMoney(absVal, absVal > 0) : this._fmtMoney(netMonth);
      this._els.heroVal.className = `ld-hero-val ${isSurplus ? "ld-c-pos" : "ld-c-cost"}`;
      this._els.heroSub.textContent = isSurplus ? t.surplusSub : t.costSub;
    } else {
      this._els.heroLbl.textContent = t.costNetMonth;
      this._els.heroVal.textContent = t.noData;
      this._els.heroVal.className = "ld-hero-val ld-c-cost";
      this._els.heroSub.textContent = "";
    }

    // Hero — Today
    this._els.todayLbl.textContent = t.today;
    if (netToday !== null) {
      const isSurplusToday = netToday <= 0;
      const absToday = Math.abs(netToday);
      this._els.todayVal.textContent = isSurplusToday ? this._fmtMoney(absToday, absToday > 0) : this._fmtMoney(netToday);
      this._els.todayVal.className = `ld-today-val ${isSurplusToday ? "ld-c-pos" : "ld-c-cost"}`;
      this._els.todaySub.textContent = isSurplusToday ? t.todaySurplusSub : t.todayCostSub;
    } else {
      this._els.todayVal.textContent = "-";
      this._els.todayVal.className = "ld-today-val ld-c-cost";
      this._els.todaySub.textContent = t.noData;
    }

    // Flow tiles
    this._els.impLbl.textContent = t.gridImport;
    this._els.expLbl.textContent = t.gridExport;
    this._els.impVal.textContent = importMonth !== null ? this._fmtMoney(importMonth) : "-";
    this._els.expVal.textContent = exportMonth !== null ? this._fmtMoney(exportMonth) : "-";
    this._els.impKwh.textContent = Number.isFinite(impKwh) ? `${this._fmtNum(impKwh, 1)} kWh` : "-";
    this._els.expKwh.textContent = Number.isFinite(expKwh) ? `${this._fmtNum(expKwh, 1)} kWh` : "-";

    const safeImp = Number.isFinite(impKwh) && impKwh > 0 ? impKwh : 0;
    const safeExp = Number.isFinite(expKwh) && expKwh > 0 ? expKwh : 0;
    const totalFlow = safeImp + safeExp;
    this._els.impBar.style.width = totalFlow > 0 ? `${Math.round((safeImp / totalFlow) * 100)}%` : "0%";
    this._els.expBar.style.width = totalFlow > 0 ? `${Math.round((safeExp / totalFlow) * 100)}%` : "0%";

    // Efficiency & Battery
    this._els.avgLbl.textContent = t.avgBuyPrice;
    this._els.tariffAvg.textContent =
      Number.isFinite(tariffAvg) && tariffAvg > 0
        ? `${t.tariffAvg}: ${this._fmtNum(tariffAvg, 2)} ${cur}/kWh`
        : "";

    if (avgPrice !== null && avgPrice > 0) {
      this._els.avgBuy.textContent = `${this._fmtNum(avgPrice, 2)} ${cur}/kWh`;
      if (Number.isFinite(tariffAvg) && tariffAvg > 0) {
        const diffPct = Math.round(((avgPrice - tariffAvg) / tariffAvg) * 100);
        if (diffPct <= 0) {
          this._els.delta.textContent = `${diffPct}% ${t.cheaper}`;
          this._els.delta.className = "ld-delta good";
        } else {
          this._els.delta.textContent = `+${diffPct}% ${t.pricier}`;
          this._els.delta.className = "ld-delta warn";
        }
        this._els.delta.style.display = "inline-block";
      } else {
        this._els.delta.style.display = "none";
      }
    } else {
      this._els.avgBuy.textContent = "-";
      this._els.delta.style.display = "none";
    }

    this._els.cheapLbl.textContent = t.cheapShare;
    if (cheapShare !== null) {
      const clamped = Math.max(0, Math.min(100, cheapShare));
      this._els.cheapPct.textContent = `${this._fmtNum(clamped, 1)}%`;
      this._els.cheapBar.style.width = `${clamped}%`;
    } else {
      this._els.cheapPct.textContent = "-";
      this._els.cheapBar.style.width = "0%";
    }

    this._els.cyclesLbl.textContent = t.batteryWork;
    this._els.cyclesRow.title = t.efcTooltip;
    if (cycles !== null) {
      const unit = cycles < 2 ? t.cycleSingle : t.cyclePlural;
      this._els.cyclesVal.textContent = `${this._fmtNum(cycles, 2)} ${unit}`;
    } else {
      this._els.cyclesVal.textContent = "-";
    }

    // Footer & conditional alert
    const hasMissing = [netMonth, netToday, importMonth, exportMonth, coverage].some((v) => v === null);
    this._els.covText.textContent =
      coverage !== null ? `${t.coverage}: ${this._fmtNum(coverage, 1)}%` : `${t.coverage}: -`;
    this._els.netting.textContent = hourlyNetting ? t.nettingOn : t.nettingOff;

    if (hasMissing) {
      this._els.dot.className = "ld-dot err";
      this._els.alert.className = "ld-alert err";
      this._els.alert.textContent = t.missingHint;
    } else if (lowConfidence || (quality && quality !== "valid")) {
      this._els.dot.className = "ld-dot warn";
      this._els.alert.className = "ld-alert warn";
      this._els.alert.textContent = `${t.qualityHint}: ${quality || "unknown"} (${t.coverage.toLowerCase()}: ${this._fmtNum(coverage, 1)}%).`;
    } else {
      this._els.dot.className = "ld-dot";
      this._els.alert.className = "ld-alert";
      this._els.alert.textContent = "";
    }
  }
}

if (!customElements.get("smart-storage-ledger-card")) {
  customElements.define("smart-storage-ledger-card", SmartStorageLedgerCard);
}
window.customCards = window.customCards || [];
window.customCards.push({
  type: "smart-storage-ledger-card",
  name: "Smart Storage Energy Ledger Card",
  description: "Factual hourly-netted energy balance, weighted buy price, and tariff efficiency",
});
