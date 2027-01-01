/**
 * Smart Storage EMS - Custom Autodiagnostic Dashboard Card
 * Pure vanilla Web Component for Home Assistant (Zero external dependencies)
 */

const DIAG_I18N = {
  pl: {
    card_title: 'Smart Storage EMS: Autodiagnostyka',
    waiting_title: 'Oczekiwanie na encję diagnostyczną...',
    not_found: 'Nie odnaleziono:',
    no_data: 'Brak danych',
    unknown: 'Nieznany',
    none: 'Brak',
    no_data_or_error: 'Brak danych / Błąd',
    system_healthy: 'System w 100% sprawny',
    tab_health: 'Sensory i Falownik',
    tab_emhass: 'Wektory 48h i Solver',
    tab_logs: 'Decyzje i Logi',
    status_label: 'Status:',
    btn_recalc: 'Przelicz MPC',
    btn_recalc_running: 'Przeliczam...',
    btn_copy_support: 'Kopiuj dla supportu',
    btn_copied: 'Skopiowano! Wklej na czat',
    btn_copy_support_hint: 'Zanonimizowany — bezpieczny na FB',
    btn_report: 'JSON',
    sec_auto_checks: 'Wykryte ostrzeżenia konfiguracji',
    kpi_emhass: 'EMHASS MPC',
    kpi_tariff: 'Aktywna Taryfa',
    kpi_min_soc: 'Dynamiczny Min SoC',
    vector_prefix: 'Wektor:',
    samples: 'próbek',
    sec_sensors: 'Integralność i Jednostki Sensorów',
    col_sensor: 'Sensor',
    col_value: 'Wartość',
    col_status: 'Status',
    sec_inverter: 'Odczyt Zwrotny Falownika (Home Assistant)',
    sec_eeprom: 'Pamięć Falownika (Ochrona EEPROM)',
    writes_unit: 'zapisów',
    per_day_unit: '/ dobę',
    eeprom_today: 'Dziś',
    eeprom_month: 'Miesiąc',
    eeprom_year: 'Rok',
    eeprom_total: 'Łącznie',
    eeprom_prev: 'poprz.',
    eeprom_since: 'od',
    lbl_last_write: 'Ostatni fizyczny zapis:',
    steps_48h: 'kroków (48h)',
    stat_min: 'MIN',
    stat_avg: 'ŚREDNIA',
    stat_max: 'MAX',
    emhass_err_title: 'Ostatni Błąd Komunikacji z EMHASS:',
    conn_err: 'Błąd połączenia',
    err_status: 'Status:',
    err_time: 'Czas:',
    emhass_ok: 'Komunikacja z EMHASS bez zakłóceń. Brak zarejestrowanych błędów HTTP.',
    vectors_heading: 'Krzywe Wejściowe Wysłane do Solvera (Horyzont 48h):',
    vec_load: 'Prognoza Zużycia Domu',
    vec_buy: 'Ceny Zakupu Energii (Taryfa)',
    vec_pv: 'Prognoza Produkcji PV',
    vec_sell: 'Wycena Sprzedaży (PSE RCE)',
    no_decisions: 'Brak zarejestrowanych decyzji po starcie.',
    no_logs: 'Brak komunikatów diagnostycznych w buforze RAM.',
    sec_decisions: 'Ostatnie Decyzje Sterujące EMS',
    sec_logs: 'Konsola Logów na Żywo (Bufor RAM)',
    sort_newest: 'Najnowsze u góry',
    sort_oldest: 'Najstarsze u góry',
    issues_detected: (n) => `Wykryto ${n} uwag`
  },
  en: {
    card_title: 'Smart Storage EMS: Autodiagnostics',
    waiting_title: 'Waiting for diagnostic entity...',
    not_found: 'Not found:',
    no_data: 'No data',
    unknown: 'Unknown',
    none: 'None',
    no_data_or_error: 'No data / Error',
    system_healthy: 'System 100% healthy',
    tab_health: 'Sensors & Inverter',
    tab_emhass: '48h Vectors & Solver',
    tab_logs: 'Decisions & Logs',
    status_label: 'Status:',
    btn_recalc: 'Run MPC Now',
    btn_recalc_running: 'Running...',
    btn_copy_support: 'Copy for Support',
    btn_copied: 'Copied! Paste in chat',
    btn_copy_support_hint: 'Anonymized — safe to share',
    btn_report: 'JSON',
    sec_auto_checks: 'Detected Configuration Warnings',
    kpi_emhass: 'EMHASS MPC',
    kpi_tariff: 'Active Tariff',
    kpi_min_soc: 'Dynamic Min SoC',
    vector_prefix: 'Vector:',
    samples: 'samples',
    sec_sensors: 'Sensor Integrity & Units',
    col_sensor: 'Sensor',
    col_value: 'Value',
    col_status: 'Status',
    sec_inverter: 'Inverter Readback (Home Assistant)',
    sec_eeprom: 'Inverter Memory (EEPROM Protection)',
    writes_unit: 'writes',
    per_day_unit: '/ day',
    eeprom_today: 'Today',
    eeprom_month: 'Month',
    eeprom_year: 'Year',
    eeprom_total: 'Total',
    eeprom_prev: 'prev.',
    eeprom_since: 'since',
    lbl_last_write: 'Last physical write:',
    steps_48h: 'steps (48h)',
    stat_min: 'MIN',
    stat_avg: 'AVG',
    stat_max: 'MAX',
    emhass_err_title: 'Last EMHASS Communication Error:',
    conn_err: 'Connection error',
    err_status: 'Status:',
    err_time: 'Time:',
    emhass_ok: 'EMHASS communication healthy. No HTTP errors recorded.',
    vectors_heading: 'Input Curves Sent to Solver (48h Horizon):',
    vec_load: 'Home Load Forecast',
    vec_buy: 'Grid Buy Prices (Tariff)',
    vec_pv: 'PV Production Forecast',
    vec_sell: 'Grid Export Prices',
    no_decisions: 'No control decisions recorded since startup.',
    no_logs: 'No diagnostic log entries in RAM buffer.',
    sec_decisions: 'Recent EMS Control Decisions',
    sec_logs: 'Live Log Console (RAM Buffer)',
    sort_newest: 'Newest first',
    sort_oldest: 'Oldest first',
    issues_detected: (n) => `${n} ${n === 1 ? 'issue' : 'issues'} detected`
  }
};

function escapeHtml(str) {
  if (str === null || str === undefined) return '';
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

class SmartStorageDiagnosticCard extends HTMLElement {
  constructor() {
    super();
    this._activeTab = 'health';
  }

  _lang() {
    const raw = (this._hass?.locale?.language || this._hass?.language || 'en').toLowerCase();
    return raw.startsWith('pl') ? 'pl' : 'en';
  }

  _t(key, ...args) {
    const lang = this._lang();
    const val = DIAG_I18N[lang][key] ?? DIAG_I18N.en[key] ?? key;
    return typeof val === 'function' ? val(...args) : val;
  }

  _currency() {
    return this._hass?.config?.currency || 'PLN';
  }

  _translateLabel(label) {
    if (!label || this._lang() === 'pl') return label;
    const map = {
      'SoC Baterii': 'Battery SoC',
      'Moc PV': 'PV Power',
      'Moc Domu': 'House Load Power',
      'Import z Sieci': 'Grid Import',
      'Moc Baterii': 'Battery Power',
      'Temperatura Zewnętrzna': 'Outside Temperature',
      'Sensor Off-Grid': 'Off-Grid Sensor',
      'Prognoza PV (wektor)': 'PV Forecast (vector)',
      'Prognoza Zużycia (wektor)': 'Load Forecast (vector)',
      'Ceny Zakupu': 'Buy Prices',
      'Ceny Sprzedaży': 'Sell Prices',
      'Energia PV Dziś': 'PV Energy Today',
      'Energia PV Jutro': 'PV Energy Tomorrow',
      'Tryb EMS': 'EMS Mode',
      'Tryb Inwertera': 'Inverter Mode',
      'Limit Mocy EMS': 'EMS Power Limit',
      'Limit Eksportu': 'Export Limit',
      'Tryb Pracy (FoxESS)': 'Work Mode (FoxESS)',
      'Moc Ładowania Wymuszonego (FoxESS)': 'Force Charge Power (FoxESS)',
      'Moc Rozładowania Wymuszonego (FoxESS)': 'Force Discharge Power (FoxESS)',
      'Limit Mocy Eksportu (FoxESS)': 'Export Power Limit (FoxESS)',
      'Tryb Pracy (Sofar)': 'Work Mode (Sofar)',
      'Moc Ładowania (Sofar)': 'Charge Power (Sofar)',
      'Moc Rozładowania (Sofar)': 'Discharge Power (Sofar)',
      'Zatwierdzenie Passive Mode (Sofar)': 'Passive Mode Commit (Sofar)'
    };
    return map[label] || label;
  }

  _translateIssue(issue) {
    if (!issue || this._lang() === 'pl') return issue;
    return String(issue)
      .replace(/^Encja sterująca (.+) nie istnieje w Home Assistant!$/, 'Control entity $1 does not exist in Home Assistant!')
      .replace(/^Encja (.+) nie istnieje w Home Assistant!$/, 'Entity $1 does not exist in Home Assistant!')
      .replace(/^Encja w stanie niedostępnym \((.+)\)$/, 'Entity is in unavailable state ($1)')
      .replace(/^Niezgodność jednostki! Encja raportuje '([^']+)', co jest niezgodne z oczekiwaną domeną '([^']+)' \(dozwolone: ([^)]+)\)\.$/, "Unit mismatch! Entity reports '$1', incompatible with domain '$2' (allowed: $3).")
      .replace(/^Niezgodność jednostki! Encja raportuje '([^']+)', co wskazuje na dane niezgodne z domeną '([^']+)'.*$/, "Unit mismatch! Entity reports '$1', incompatible with domain '$2'.")
      .replace(/^Wartość ([^\s]+) wykracza poza spodziewany fizyczny zakres \(([^)]+)\)!$/, 'Value $1 is outside expected physical range ($2)!')
      .replace(/^Wartość '([^']+)' nie jest skończoną liczbą!$/, "Value '$1' is not a finite number!")
      .replace(/^Wartość '([^']+)' nie jest poprawną liczbą!$/, "Value '$1' is not a valid number!")
      .replace(/^Encja istnieje, ale brakuje atrybutu '([^']+)'!$/, "Entity exists, but attribute '$1' is missing!")
      .replace(/^Atrybut '([^']+)' ma tylko (\d+) próbek \(oczekiwano min\. 24\/48\)!$/, "Attribute '$1' has only $2 samples (expected min. 24/48)!")
      .replace(/^Passive: Timeout ustawiony na '([^']+)' zamiast 'Disabled'\..*$/, "Passive: Timeout is set to '$1' instead of 'Disabled'. Set it to 'Disabled' and press 'Passive: Update Timeout' once (otherwise charging drops to 0 W after ~60 s once timeout expires).");
  }

  _translateBackendText(text) {
    if (!text || this._lang() === 'pl') return text;
    const exact = {
      'Inicjalizacja': 'Initializing',
      'Inicjalizacja / Oczekiwanie na MPC': 'Initializing / Waiting for MPC',
      'Trwa optymalizacja MPC (EMHASS)...': 'MPC optimization in progress (EMHASS)...',
      'Błąd połączenia / optymalizacji EMHASS': 'EMHASS connection / optimization error',
      'Zabezpieczenie Off-Grid (Pauza)': 'Off-Grid Protection (Paused)',
      'Ręczny Standby (Hold)': 'Manual Standby (Hold)',
      'Ręczne Wymuszone Ładowanie': 'Manual Forced Charge',
      'Czysta Autokonsumpcja': 'Pure Self-Consumption',
      'Ochrona Rezerwy (Standby)': 'Reserve Protection (Standby)',
      'Oszczędzanie Baterii (Standby)': 'Battery Preservation (Standby)',
      'Autokonsumpcja (Auto)': 'Self-Consumption (Auto)',
      'Strażnik Importu (Wymuszono Auto)': 'Import Guard (Forced Auto)',
      'Tryb Ręczny': 'Manual Mode',
      'Autokonsumpcja PV': 'PV Self-Consumption',
      'Arbitraż RCE': 'Export Arbitrage',
      'Ochrona Rezerwy': 'Reserve Protection',
      'Autokonsumpcja': 'Self-Consumption',
      'Strażnik Importu': 'Import Guard',
      'Pauza': 'Paused',
      'Wymuszone Ładowanie (3000W)': 'Forced Charge (3000W)',
      'Standby (Zamrożenie)': 'Standby (Hold)',
      'Wymuszono Auto': 'Forced Auto',
      'Wykryto pracę wyspową / off-grid': 'Island / off-grid mode detected',
      'Użytkownik wybrał tryb hold_standby': 'User selected hold_standby mode',
      'Użytkownik wybrał tryb force_charge': 'User selected force_charge mode',
      'Użytkownik wybrał tryb self_use (Bypass EMS)': 'User selected self_use mode (EMS Bypass)',
      'Plan EMHASS w taniej dolinie cenowej': 'EMHASS plan in cheap price valley',
      'EMHASS żądał importu w drogiej strefie taryfowej. Zablokowano ładowanie z sieci.': 'EMHASS requested grid import during peak tariff zone. Grid charging blocked.',
      'Ładowanie darmową energią ze słońca (p_grid <= 50W)': 'Charging with free solar energy (p_grid <= 50W)',
      'Planowana sprzedaż energii w szczycie cenowym RCE': 'Planned energy export during peak feed-in price',
      'Tania strefa cenowa i plan EMHASS 0W – zachowanie energii w baterii na szczyt cenowy.': 'Cheap tariff zone and EMHASS 0W plan – preserving battery energy for peak zone.',
      'Normalne pokrywanie potrzeb domu ze słońca i baterii': 'Normal home load balancing from solar and battery'
    };
    if (exact[text]) return exact[text];
    return String(text)
      .replace(/^Ładowanie z sieci \((\d+W)\)$/, 'Grid Charging ($1)')
      .replace(/^Blokada Szczytu Cenowego \(Auto (\d+W)\)$/, 'Price Peak Blocked (Auto $1)')
      .replace(/^Ładowanie z PV \(Auto (\d+W)\)$/, 'PV Charging (Auto $1)')
      .replace(/^Eksport na sieć \((\d+W)\)$/, 'Grid Export ($1)')
      .replace(/^SoC \(([^)]+)\) <= Min SoC \(([^)]+)\)\. Zabezpieczenie rezerwy\.$/, 'SoC ($1) <= Min SoC ($2). Reserve protection active.')
      .replace(/^Import z sieci \(([^)]+)\) przekroczył próg \(([^)]+)\) przy baterii ([^%]+%)\. Wymuszenie autokonsumpcji\.$/, 'Grid import ($1) exceeded threshold ($2) at $3 battery. Enforcing self-consumption.');
  }

  _isDark() {
    if (this._hass?.themes && typeof this._hass.themes.darkMode === 'boolean') {
      return this._hass.themes.darkMode;
    }
    return true;
  }

  _fireMoreInfo(entityId) {
    if (!entityId) return;
    this.dispatchEvent(
      new CustomEvent('hass-more-info', {
        bubbles: true,
        composed: true,
        detail: { entityId },
      })
    );
  }

  set hass(hass) {
    this._hass = hass;
    if (!this.content) {
      this.style.display = 'block';
      this.style.width = '100%';
      this.style.overflowAnchor = 'none';
      this.style.contain = 'layout style';
      const card = document.createElement('ha-card');
      this._card = card;
      card.style.display = 'block';
      card.style.width = '100%';
      card.style.background = 'transparent';
      card.style.border = 'none';
      card.style.boxShadow = 'none';
      card.style.overflow = 'hidden';
      card.style.overflowAnchor = 'none';
      this.content = document.createElement('div');
      this.content.style.width = '100%';
      this.content.style.overflowAnchor = 'none';
      card.appendChild(this.content);
      this.appendChild(card);
    }
    this.updateCard();
  }

  setConfig(config) {
    this.config = config || {};
    this._lastRenderKey = null;
  }

  getCardSize() {
    return 6;
  }

  getGridOptions() {
    return {
      columns: 12,
      rows: 'auto',
      min_columns: 6,
      min_rows: 3,
    };
  }

  getLayoutOptions() {
    return {
      grid_columns: 12,
      grid_rows: 'auto',
    };
  }

  _resolveEntity(configKey, candidates) {
    if (this.config && this.config[configKey]) {
      return this.config[configKey];
    }
    if (!this._hass || !this._hass.states) return null;
    for (const id of candidates) {
      if (id && this._hass.states[id]) {
        return id;
      }
    }
    return null;
  }

  _resolveStatusEntity() {
    if (this.config && this.config.status) {
      return this.config.status;
    }
    if (!this._hass || !this._hass.states) return null;
    if (this._hass.states['sensor.smart_storage_ems_status']) {
      return 'sensor.smart_storage_ems_status';
    }
    for (const [id, st] of Object.entries(this._hass.states)) {
      if (!id.startsWith('sensor.') || !st || !st.attributes) continue;
      const attrs = st.attributes;
      if (
        attrs.configured_entities &&
        typeof attrs.configured_entities === 'object' &&
        (attrs.decision_economics !== undefined ||
          attrs.tariff_mode !== undefined ||
          attrs.buy_prices !== undefined ||
          attrs.version !== undefined)
      ) {
        return id;
      }
    }
    return null;
  }

  _buildSiblingCandidates(baseId, domain, slugs) {
    const candidates = [];
    const match = typeof baseId === 'string'
      ? baseId.match(/^sensor\.(.+)_(?:status|diagnostyka|diagnostics)(_\d+)?$/)
      : null;
    if (match) {
      const prefix = match[1];
      const numSuffix = match[2] || '';
      if (numSuffix) {
        for (const slug of slugs) {
          candidates.push(`${domain}.${prefix}_${slug}${numSuffix}`);
        }
      }
      for (const slug of slugs) {
        candidates.push(`${domain}.${prefix}_${slug}`);
      }
    }
    for (const slug of slugs) {
      candidates.push(`${domain}.smart_storage_ems_${slug}`);
    }
    return [...new Set(candidates)];
  }

  _resolveDiagEntity(statusEntityId) {
    const fromSibling = this._resolveEntity(
      'diagnostic_sensor',
      this._buildSiblingCandidates(statusEntityId, 'sensor', ['diagnostyka', 'diagnostics'])
    );
    if (fromSibling) return fromSibling;
    if (this._hass && this._hass.states) {
      for (const [id, st] of Object.entries(this._hass.states)) {
        if (!id.startsWith('sensor.') || !st || !st.attributes) continue;
        const attrs = st.attributes;
        if (
          attrs.entities_health &&
          typeof attrs.entities_health === 'object' &&
          (attrs.recent_logs !== undefined ||
            attrs.ostatnie_decyzje !== undefined ||
            attrs.emhass_summary !== undefined)
        ) {
          return id;
        }
      }
    }
    return 'sensor.smart_storage_ems_diagnostyka';
  }

  _downloadJson(data, filename = 'smart_storage_diagnostics.json') {
    const jsonStr = JSON.stringify(data, null, 2);
    const blob = new Blob([jsonStr], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  }

  async _copyToClipboard(text) {
    try {
      if (navigator.clipboard && window.isSecureContext) {
        await navigator.clipboard.writeText(text);
        return true;
      }
    } catch (_) {
      // Fallback for LAN HTTP (e.g. http://192.168.x.x:8123)
    }
    try {
      const ta = document.createElement('textarea');
      ta.value = text;
      ta.setAttribute('readonly', '');
      ta.style.position = 'fixed';
      ta.style.top = '-9999px';
      ta.style.left = '-9999px';
      document.body.appendChild(ta);
      ta.select();
      const ok = document.execCommand('copy');
      document.body.removeChild(ta);
      return ok;
    } catch (_) {
      return false;
    }
  }

  _collectInverterSiblings(attrs) {
    const states = this._hass?.states || {};
    const invType = String(attrs?.config_summary?.inverter_type || '').toLowerCase();
    const prefixes = new Set();
    if (invType && invType !== 'generic') prefixes.add(invType);

    // Infer device prefix from configured inverter_readback, entities_health, and eeprom last write
    const knownIds = [
      ...Object.keys(attrs?.inverter_readback || {}),
      ...Object.values(attrs?.entities_health || {}).map(e => e?.entity_id).filter(Boolean),
      attrs?.eeprom_writes?.last_write_entity,
      ...Object.keys(attrs?.eeprom_writes?.writes_by_entity || {}),
    ].filter(Boolean);
    const genericPrefixes = new Set(['smart', 'p', 'soc', 'optim', 'solcast', 'open', 'rce', 'pse', 'tauron', 'energa', 'pge', 'enea', 'dev', 'prod', 'sensor', 'moc', 'tryb', 'licznik']);
    for (const eid of knownIds) {
      const obj = String(eid).split('.')[1] || '';
      const toks = obj.toLowerCase().split('_').filter(Boolean);
      for (const tok of toks.slice(0, 2)) {
        if (tok.length >= 2 && !genericPrefixes.has(tok) && !/^\d+$/.test(tok)) {
          prefixes.add(tok);
          break;
        }
      }
    }

    // Tier 1: critical fault/config/control entities (EN + PL)
    const tier1 = [
      'fault', 'alarm', 'error', 'blad', 'diag', 'work_mode', 'grid_mode', 'tryb',
      'peak_shav', 'energy_pattern', 'low_batt', 'shutdown', 'tou', 'time_of_use',
      'bms', 'passive', 'timeout', 'relay', 'eps', 'offgrid', 'off_grid', 'deye_energy_manager',
    ];
    // Tier 2: live electrical telemetry (EN + PL)
    const tier2 = [
      'grid', 'siec', 'voltage', 'napiecie', 'freq', 'czestotliwosc',
      'charge', 'discharge', 'ladowan', 'rozladowan', 'export', 'sell', 'sprzedaz', 'limit',
    ];
    // Skip cumulative energy counters & privacy-sensitive entities
    const skipWords = [
      'token', 'password', 'secret', 'api_key', 'serial', 'mac_address', 'ssid', 'ip_address',
      'host', 'url', 'latitude', 'longitude', 'location', 'email',
      'total_energy', 'today_energy', 'daily_energy', 'monthly_energy', 'yearly_energy',
      'total_battery', 'today_battery', 'lifetime', 'meter_2_',
    ];
    const allowedDomains = new Set(['sensor', 'binary_sensor', 'select', 'switch', 'number']);
    const t1Items = [];
    const t2Items = [];

    for (const [eid, st] of Object.entries(states)) {
      const [domain, obj] = eid.split('.');
      if (!allowedDomains.has(domain) || !obj) continue;
      const low = obj.toLowerCase();
      if (low.startsWith('smart_storage_ems')) continue;
      if (skipWords.some(w => low.includes(w))) continue;

      // Always flag conflicting parallel managers (e.g. Deye Energy Manager) even if prefix differs
      const isConflict = low.includes('deye_energy_manager') || low.includes('predbat');
      const matchesPrefix = isConflict || [...prefixes].some(p => low.startsWith(`${p}_`) || low.includes(`_${p}_`));
      if (!matchesPrefix) continue;

      const u = st.attributes?.unit_of_measurement;
      const val = u ? `${st.state} ${u}` : st.state;
      if (tier1.some(k => low.includes(k))) {
        t1Items.push([eid, val]);
      } else if (tier2.some(k => low.includes(k))) {
        t2Items.push([eid, val]);
      }
    }

    const result = {};
    for (const [eid, val] of [...t1Items, ...t2Items].slice(0, 35)) {
      result[eid] = val;
    }
    return result;
  }

  _anonymizeSupportText(text) {
    if (!text) return '';
    return String(text)
      .replace(/\b(?:10\.\d{1,3}\.\d{1,3}\.\d{1,3}|192\.168\.\d{1,3}\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3})\b/g, '<LAN_IP>')
      .replace(/(Bearer\s+)[A-Za-z0-9._\-+/=]{8,}/gi, '$1<REDACTED>')
      .replace(/((?:api_token|license_token|token|password|passwd|secret|api_key)\s*[=:]\s*)['"]?[^\s,'"\}\]]+['"]?/gi, '$1<REDACTED>')
      .replace(/(https?:\/\/)([^:@/\s]+):([^@/\s]+)@/g, '$1<USER>:<PASS>@');
  }

  _buildSupportBundle(diagState, attrs) {
    const siblings = this._collectInverterSiblings(attrs);
    return {
      generated_at: new Date().toISOString(),
      ems_version: attrs.version || null,
      ha_language: this._hass?.language || null,
      state: diagState.state,
      config_summary: attrs.config_summary || {},
      tariff_context: attrs.tariff_context || {},
      engine_status: attrs.engine_status || {},
      auto_checks: attrs.auto_checks || [],
      offgrid_diagnostics: attrs.offgrid_diagnostics || {},
      live_sensors: attrs.live_sensors || {},
      plan_summary: attrs.plan_summary || {},
      plan_timeline: attrs.plan_timeline || [],
      emhass_summary: attrs.emhass_summary || {},
      emhass_status: attrs.status_emhass || attrs.status_optymalizatora || null,
      emhass_last_run: attrs.ostatnie_przeliczenie_mpc || null,
      emhass_last_error: attrs.blad_emhass || attrs.blad_optymalizatora || null,
      tariff_fallback: attrs.taryfa || null,
      dynamic_min_soc_fallback: attrs.dynamiczny_min_soc ?? null,
      forecasts_sources: {
        pv: attrs.zrodlo_prognozy_pv || null,
        load: attrs.zrodlo_prognozy_zuzycia || null,
      },
      guards: attrs.guards || {},
      eeprom_writes: attrs.eeprom_writes || {},
      inverter_readback: attrs.inverter_readback || attrs.odczyt_falownika || {},
      inverter_siblings_snapshot: siblings,
      entities_health: attrs.entities_health || {},
      recent_decisions: (attrs.ostatnie_decyzje || []).slice(0, 12),
      recent_logs: (attrs.recent_logs || []).slice(-30),
    };
  }

  _formatSupportMarkdown(bundle) {
    const lines = [];
    const cfg = bundle.config_summary || {};
    const tc = bundle.tariff_context || {};
    const eng = bundle.engine_status || {};
    const live = bundle.live_sensors || {};
    const plan = bundle.plan_summary || {};
    const og = bundle.offgrid_diagnostics || {};
    const eeprom = bundle.eeprom_writes || {};

    const fmtBool = (v) => (v === true ? 'TAK' : v === false ? 'NIE' : '?');
    const tariffStr = tc.tariff || cfg.tariff_mode || bundle.tariff_fallback || '?';
    lines.push(`=== Smart Storage EMS Support Report (zanonimizowany) ===`);
    lines.push(`Wersja: v${bundle.ems_version || '?'} | Data: ${bundle.generated_at} | Stan: ${bundle.state}`);
    lines.push(`Falownik: ${cfg.inverter_type || '?'} | Taryfa: ${tariffStr}${tc.day_type ? ` [${tc.day_type}, strefa=${tc.zone || '?'}]` : ''}${tc.buy_now_pln != null ? ` | buy=${tc.buy_now_pln} sell=${tc.sell_now_pln ?? '?'} PLN` : ''}${cfg.sell_price_mode ? ` (sell: ${cfg.sell_price_mode})` : ''} | Obserwator: ${fmtBool(cfg.observer_only_mode)}`);
    if (eng && Object.keys(eng).length > 0) {
      lines.push(`Silnik: backend=${eng.backend || '?'} | license=${eng.license_tier || '?'}/${eng.license_status || '?'} | binding=${eng.binding_mode || eng.binding_source || '?'} | fallback=${fmtBool(eng.fallback_active)}${eng.last_error ? ` | err=${eng.last_error}` : ''}`);
    }
    lines.push(`MinSoC: dyn=${bundle.dynamic_min_soc_fallback ?? '?'}% (base=${cfg.base_min_soc_pct ?? '?'}% / winter=${cfg.winter_min_soc_pct ?? '?'}%) | PriceGuard: ${fmtBool(cfg.enable_price_guard)} | BattExport: ${fmtBool(cfg.allow_battery_export)}`);
    if (cfg.inverter_type === 'deye') {
      lines.push(`Deye: hold=${cfg.deye_hold_mode || '?'} | maxGridChgA=${cfg.deye_max_grid_charge_current ?? 'auto'} | maxDischA=${cfg.deye_max_discharge_current ?? 'auto'} | nomV=${cfg.deye_nominal_voltage ?? '?'}V`);
    }
    lines.push(`Live: SoC=${live.battery_soc_pct ?? '?'}% | Batt=${live.battery_power_w ?? '?'}W (inv=${fmtBool(cfg.invert_battery_power)}) | PV=${live.pv_power_w ?? '?'}W | Load=${live.load_power_w ?? '?'}W | GridImp=${live.grid_import_w ?? '?'}W (inv=${fmtBool(cfg.invert_grid_import)})`);
    lines.push(`Optymalizator: ${bundle.emhass_status || '?'} (optim=${plan.optim_status || '?'}, last=${bundle.emhass_last_run || '?'}) | PV=${bundle.forecasts_sources?.pv || '?'} | Load=${bundle.forecasts_sources?.load || '?'}`);
    if (bundle.emhass_last_error) {
      lines.push(`OPTIMIZER ERROR: ${JSON.stringify(bundle.emhass_last_error)}`);
    }
    if (Object.keys(plan).length > 0) {
      lines.push(`Plan 48h: maxChg=${plan.max_charge_w ?? '?'}W | maxDisch=${plan.max_discharge_w ?? '?'}W | maxGridImp=${plan.max_grid_import_w ?? '?'}W | SoC=${plan.min_soc_pct ?? '?'}%..${plan.max_soc_pct ?? '?'}% | chg=${plan.charge_kwh ?? '?'}kWh / disch=${plan.discharge_kwh ?? '?'}kWh`);
    }
    if (Array.isArray(bundle.plan_timeline) && bundle.plan_timeline.length > 0) {
      lines.push(`\n--- PLAN 24H (MINI-TIMELINE) ---`);
      bundle.plan_timeline.forEach(p => lines.push(`- ${p}`));
    }
    if (og.entity_id) {
      lines.push(`Off-Grid: ${og.entity_id} raw=${og.raw_state} invert=${og.invert} => active=${og.is_offgrid} (zdarzen w logu: ${og.events_in_log_buffer ?? 0})`);
    }
    lines.push(`EEPROM: today=${eeprom.writes_today ?? '?'} total=${eeprom.total_count ?? '?'} last=${eeprom.last_write_entity || '-'}=${eeprom.last_write_value ?? '-'}`);

    if (Array.isArray(bundle.auto_checks) && bundle.auto_checks.length > 0) {
      lines.push(`\n--- ALERTY AUTOMATYCZNE ---`);
      bundle.auto_checks.forEach(c => lines.push(`[${String(c.severity || 'info').toUpperCase()}] ${c.id}: ${c.detail}`));
    }

    const healthIssues = Object.values(bundle.entities_health || {}).filter(e => e && e.issue);
    if (healthIssues.length > 0) {
      lines.push(`\n--- PROBLEMY ENCJI ---`);
      healthIssues.forEach(e => lines.push(`- ${e.label} (${e.entity_id}): ${e.value} -> ${e.issue}`));
    }

    const rbEntries = Object.entries(bundle.inverter_readback || {});
    if (rbEntries.length > 0) {
      lines.push(`\n--- ODCZYT FALOWNIKA (STEROWANIE) ---`);
      for (const [eid, info] of rbEntries) {
        if (info && typeof info === 'object') {
          const extras = [];
          if (info.unit) extras.push(info.unit);
          if (info.min !== undefined || info.max !== undefined) extras.push(`range=${info.min ?? '?'}..${info.max ?? '?'}`);
          if (Array.isArray(info.options) && info.options.length > 0) extras.push(`opts=[${info.options.join(', ')}]`);
          lines.push(`- ${info.label || eid} (${eid}): ${info.state}${extras.length ? ` (${extras.join(', ')})` : ''}`);
        } else {
          lines.push(`- ${eid}: ${info}`);
        }
      }
    }

    const sibEntries = Object.entries(bundle.inverter_siblings_snapshot || {});
    if (sibEntries.length > 0) {
      lines.push(`\n--- POKREWNE ENCJE FALOWNIKA (AUTO) ---`);
      for (const [eid, val] of sibEntries) {
        lines.push(`- ${eid}: ${val}`);
      }
    }

    if (Array.isArray(bundle.recent_decisions) && bundle.recent_decisions.length > 0) {
      lines.push(`\n--- OSTATNIE DECYZJE (max 8) ---`);
      bundle.recent_decisions.slice(0, 8).forEach(d => {
        const ts = d.timestamp ? String(d.timestamp).split(' ')[1] || d.timestamp : '';
        lines.push(`- [${ts}] ${d.trigger} -> ${d.action}: ${d.reason}`);
      });
    }

    if (Array.isArray(bundle.recent_logs) && bundle.recent_logs.length > 0) {
      lines.push(`\n--- OSTATNIE LOGI (max 20) ---`);
      bundle.recent_logs.slice(-20).forEach(l => {
        const ts = l.timestamp ? String(l.timestamp).split(' ')[1] || l.timestamp : '';
        lines.push(`[${ts}] [${l.level}] [${l.logger}] ${l.message}`);
      });
    }

    return this._anonymizeSupportText(lines.join('\n'));
  }

  updateCard() {
    if (!this._hass || !this.content) return;

    try {
      this._renderCard();
    } catch (err) {
      console.error('SmartStorageDiagnosticCard error in updateCard:', err);
      this.content.innerHTML = `
        <div style="padding: 16px; color: var(--error-color, #e53935);">
          <b>Smart Storage Diagnostic Card Error:</b> ${escapeHtml(err.message || String(err))}
        </div>
      `;
    }
  }

  _renderCard() {
    const logConsole = this.content.querySelector('#log-console');
    const prevScrollTop = logConsole ? logConsole.scrollTop : (this._savedLogScrollTop || 0);

    const lang = this._lang();
    const dark = this._isDark();
    const currency = this._currency();

    const statusEntityId = this._resolveStatusEntity();
    const diagEntityId = this._resolveDiagEntity(statusEntityId);
    const diagState = this._hass.states[diagEntityId];
    const baseEntityId = statusEntityId || diagEntityId;
    this._baseEntityId = baseEntityId;

    const minSocEntityId = this._resolveEntity(
      'dynamic_min_soc',
      this._buildSiblingCandidates(baseEntityId, 'sensor', ['dynamiczny_min_soc', 'dynamic_min_soc'])
    );
    const writesCandidates = [
      this.config?.writes_sensor,
      ...this._buildSiblingCandidates(baseEntityId, 'sensor', [
        'licznik_zapisow_falownika',
        'inverter_write_counter',
        'inverter_writes',
      ]),
      'sensor.smart_storage_ems_licznik_zapisow_falownika_2',
      'sensor.smart_storage_ems_inverter_write_counter_2',
    ].filter(Boolean);
    const writesSensor =
      writesCandidates
        .map((id) => this._hass.states[id])
        .find((st) => st && st.state !== 'unavailable' && st.state !== 'unknown') ||
      writesCandidates.map((id) => this._hass.states[id]).find(Boolean);

    const renderKey = [
      lang,
      dark ? 'd' : 'l',
      this._activeTab,
      this._logSortNewest !== false ? 'new' : 'old',
      this.config?.title || '',
      diagState ? `${diagState.state}|${diagState.last_updated}` : 'missing',
      writesSensor ? `${writesSensor.state}|${writesSensor.last_updated}` : 'none',
    ].join('||');

    if (this._lastRenderKey === renderKey) {
      return;
    }
    this._lastRenderKey = renderKey;

    if (!diagState) {
      this.content.innerHTML = `
        <div style="padding: 16px; text-align: center; color: var(--secondary-text-color);">
          <ha-icon icon="mdi:alert-circle-outline" style="color: var(--warning-color); --mdc-icon-size: 40px;"></ha-icon>
          <div style="margin-top: 8px; font-weight: bold;">${escapeHtml(this._t('waiting_title'))}</div>
          <div style="font-size: 0.85em; opacity: 0.8;">${escapeHtml(this._t('not_found'))} ${escapeHtml(diagEntityId)}</div>
        </div>
      `;
      return;
    }

    const attrs = diagState.attributes || {};
    const entitiesHealth = attrs.entities_health || {};
    const inverterReadback = attrs.odczyt_falownika || {};
    const recentDecisions = attrs.ostatnie_decyzje || [];
    const recentLogs = attrs.recent_logs || [];
    const emhassSummary = attrs.emhass_summary || {};
    const emhassError = attrs.blad_emhass;
    const tariffMode = attrs.taryfa || this._t('no_data');
    const dynMinSoc = attrs.dynamiczny_min_soc !== undefined ? `${attrs.dynamiczny_min_soc}%` : '--';
    const rawEmhassStatus = attrs.status_emhass;
    const emhassStatus = !rawEmhassStatus
      ? (attrs.ostatnie_przeliczenie_mpc && !emhassError ? 'OK' : this._t('unknown'))
      : (rawEmhassStatus === 'Brak danych / Błąd' && lang !== 'pl' ? this._t('no_data_or_error') : rawEmhassStatus);
    const emhassOk = !emhassError && (emhassStatus === 'OK' || emhassStatus === 'Optymalny' || emhassStatus === 'Optimal');
    const timeLocale = lang === 'pl' ? 'pl-PL' : 'en-GB';
    const lastMpc = attrs.ostatnie_przeliczenie_mpc ? new Date(attrs.ostatnie_przeliczenie_mpc).toLocaleTimeString(timeLocale) : this._t('none');

    let errorCount = 0;
    Object.values(entitiesHealth).forEach((e) => {
      if (e.issue) errorCount++;
    });
    if (emhassError) errorCount++;

    const statusBadgeColor = errorCount > 0 ? 'var(--dg-err)' : 'var(--dg-pos)';
    const statusBadgeText = errorCount > 0 ? this._t('issues_detected', errorCount) : this._t('system_healthy');

    const emsVersion =
      attrs.version ||
      (statusEntityId ? this._hass.states[statusEntityId]?.attributes?.version : '') ||
      '';

    const tabsHtml = `
      <div class="dg-tabs">
        <button id="tab-health" class="dg-tab ${this._activeTab === 'health' ? 'active' : ''}">${this._t('tab_health')}</button>
        <button id="tab-emhass" class="dg-tab ${this._activeTab === 'emhass' ? 'active' : ''}">${this._t('tab_emhass')}</button>
        <button id="tab-logs" class="dg-tab ${this._activeTab === 'logs' ? 'active' : ''}">${this._t('tab_logs')} (${recentLogs.length})</button>
      </div>
    `;

    const overviewHtml = `
      <div class="dg-banner">
        <div class="dg-banner-left dg-clickable" data-more-info="${escapeHtml(diagEntityId)}">
          <ha-icon icon="${errorCount > 0 ? 'mdi:alert-circle' : 'mdi:check-circle'}" style="color: ${statusBadgeColor}; --mdc-icon-size: 26px; flex-shrink: 0;"></ha-icon>
          <div style="min-width: 0;">
            <div class="dg-banner-title">${escapeHtml(statusBadgeText)}</div>
            <div class="dg-banner-sub">${escapeHtml(this._t('status_label'))} ${escapeHtml(this._translateBackendText(diagState.state))}</div>
          </div>
        </div>
        <div class="dg-banner-actions">
          <button id="btn-opt" class="dg-btn-sec">
            <ha-icon icon="mdi:calculator-variant" style="--mdc-icon-size: 15px;"></ha-icon> ${escapeHtml(this._t('btn_recalc'))}
          </button>
          <button id="btn-copy-support" class="dg-btn-pri" title="${escapeHtml(this._t('btn_copy_support_hint'))}">
            <ha-icon icon="mdi:content-copy" style="--mdc-icon-size: 15px;"></ha-icon> ${escapeHtml(this._t('btn_copy_support'))}
          </button>
          <button id="btn-download" class="dg-btn-sec">
            <ha-icon icon="mdi:download" style="--mdc-icon-size: 15px;"></ha-icon> ${escapeHtml(this._t('btn_report'))}
          </button>
        </div>
      </div>
      <div style="font-size:0.72rem;opacity:0.72;text-align:right;margin-top:4px;">🔒 ${escapeHtml(this._t('btn_copy_support_hint'))}</div>
      <div id="dg-copy-fallback" style="display:none;margin-top:8px;">
        <textarea id="dg-copy-textarea" readonly style="width:100%;height:140px;font-family:monospace;font-size:0.74rem;background:var(--dg-surface);color:var(--dg-text);border:1px solid var(--dg-accent);border-radius:8px;padding:8px;box-sizing:border-box;"></textarea>
      </div>
      ${Array.isArray(attrs.auto_checks) && attrs.auto_checks.length > 0 ? `
        <div style="display:flex;flex-direction:column;gap:6px;">
          ${attrs.auto_checks.map(chk => {
            const isErr = chk.severity === 'error';
            const isWarn = chk.severity === 'warning';
            const cls = isErr ? 'dg-status-strip err' : (isWarn ? 'dg-status-strip warn' : 'dg-status-strip ok');
            const ic = isErr ? 'mdi:alert-octagon' : (isWarn ? 'mdi:alert' : 'mdi:information');
            return `<div class="${cls}"><div class="dg-strip-head"><ha-icon icon="${ic}" style="--mdc-icon-size:16px;"></ha-icon><span>${escapeHtml(chk.detail || '')}</span></div></div>`;
          }).join('')}
        </div>
      ` : ''}

      <div class="dg-kpi-grid">
        <div class="dg-kpi dg-clickable" data-more-info="${escapeHtml(diagEntityId)}">
          <div class="dg-kpi-lbl">${escapeHtml(this._t('kpi_emhass'))}</div>
          <div class="dg-kpi-val" style="color: ${emhassOk ? 'var(--dg-pos)' : 'var(--dg-err)'};">${escapeHtml(emhassStatus)} (${escapeHtml(lastMpc)})</div>
        </div>
        <div class="dg-kpi dg-clickable" data-more-info="${escapeHtml(statusEntityId || diagEntityId)}">
          <div class="dg-kpi-lbl">${escapeHtml(this._t('kpi_tariff'))}</div>
          <div class="dg-kpi-val" style="text-transform: uppercase;">${escapeHtml(tariffMode)}</div>
        </div>
        <div class="dg-kpi dg-clickable" data-more-info="${escapeHtml(minSocEntityId || diagEntityId)}">
          <div class="dg-kpi-lbl">${escapeHtml(this._t('kpi_min_soc'))}</div>
          <div class="dg-kpi-val">${escapeHtml(dynMinSoc)}</div>
        </div>
      </div>
    `;

    let tabContentHtml = '';
    if (this._activeTab === 'health') {
      let rowsHtml = '';
      Object.entries(entitiesHealth).forEach(([entId, data]) => {
        const isOk = !data.issue;
        const iconColor = isOk ? 'var(--dg-pos)' : 'var(--dg-err)';
        const iconName = isOk ? 'mdi:check-circle-outline' : 'mdi:alert-circle';
        const rawAttrInfo = data.raw_attribute
          ? `<div class="dg-vec-meta">${escapeHtml(this._t('vector_prefix'))} ${escapeHtml(data.raw_attribute.count)} ${escapeHtml(this._t('samples'))} (min: ${escapeHtml(data.raw_attribute.min)}, max: ${escapeHtml(data.raw_attribute.max)})</div>`
          : '';
        const noteInfo = data.note && !data.issue
          ? `<div class="dg-vec-meta">${escapeHtml(data.note)}</div>`
          : '';
        const issueAlert = data.issue
          ? `<div class="dg-issue-row"><ha-icon icon="mdi:alert-outline" style="--mdc-icon-size:14px;"></ha-icon><span>${escapeHtml(this._translateIssue(data.issue))}</span></div>`
          : '';

        rowsHtml += `
          <tr class="dg-tr dg-clickable" data-more-info="${escapeHtml(entId)}">
            <td style="padding: 7px 6px; vertical-align: top;">
              <div class="dg-ent-name">${escapeHtml(this._translateLabel(data.label || entId))}</div>
              <div class="dg-ent-id">${escapeHtml(entId)}</div>
              ${rawAttrInfo}
              ${noteInfo}
              ${issueAlert}
            </td>
            <td class="dg-ent-val">
              ${escapeHtml(data.state !== null && data.state !== undefined ? data.state : '--')} ${escapeHtml(data.unit || '')}
            </td>
            <td style="padding: 7px 4px; text-align: center; vertical-align: top; width: 32px;">
              <ha-icon icon="${iconName}" style="color: ${iconColor}; --mdc-icon-size: 19px;"></ha-icon>
            </td>
          </tr>
        `;
      });

      let inverterHtml = '';
      Object.entries(inverterReadback).forEach(([label, state]) => {
        inverterHtml += `
          <div class="dg-kv-box">
            <span class="dg-kv-k">${escapeHtml(this._translateLabel(label))}:</span>
            <span class="dg-kv-v">${escapeHtml(state)}</span>
          </div>
        `;
      });

      const eepromHtml = (() => {
        const isEnabled = attrs.configuration
          ? (attrs.configuration.enable_eeprom_counter === true)
          : (writesSensor && writesSensor.state !== 'unavailable' && writesSensor.state !== 'unknown');
        if (!isEnabled) return '';
        const eeprom = (writesSensor && writesSensor.attributes) || attrs.eeprom_writes || {};
        const diagEeprom = attrs.eeprom_writes || {};
        const total = (writesSensor && writesSensor.state && !isNaN(parseInt(writesSensor.state)))
          ? parseInt(writesSensor.state)
          : (eeprom.total_count ?? diagEeprom.total_count ?? 0);
        const writesToday = eeprom.writes_today ?? diagEeprom.writes_today ?? null;
        const writesMonth = eeprom.writes_this_month ?? diagEeprom.writes_this_month ?? null;
        const writesPrevMonth = eeprom.writes_prev_month ?? diagEeprom.writes_prev_month ?? null;
        const writesYear = eeprom.writes_this_year ?? diagEeprom.writes_this_year ?? null;
        const writesPrevYear = eeprom.writes_prev_year ?? diagEeprom.writes_prev_year ?? null;
        const avgPerDay = eeprom.avg_per_day ?? diagEeprom.avg_per_day ?? null;
        const trackingSince = eeprom.tracking_since || diagEeprom.tracking_since || null;

        const rawEnt = eeprom.last_write_entity || eeprom.ostatni_zapis_encja || diagEeprom.last_write_entity;
        const rawVal = eeprom.last_write_value !== undefined ? eeprom.last_write_value : (eeprom.ostatnia_wartosc !== undefined ? eeprom.ostatnia_wartosc : diagEeprom.last_write_value);
        const lastEnt = rawEnt ? `${rawEnt.split('.').pop()} (${rawVal !== undefined ? rawVal : '-'})` : this._t('none');
        const rawTime = eeprom.last_write_time || eeprom.czas_ostatniego_zapisu || diagEeprom.last_write_time;
        const lastTime = rawTime ? new Date(rawTime).toLocaleTimeString() : '-';
        const byEnt = eeprom.writes_by_entity || eeprom.zapisy_wedlug_encji || diagEeprom.writes_by_entity || {};
        const breakdown = Object.entries(byEnt).map(([k, v]) => `<span class="dg-eeprom-chip">${escapeHtml(k.split('.').pop())}: <b>${escapeHtml(v)}</b></span>`).join('');

        const hasPeriodStats = avgPerDay !== null || writesToday !== null;
        const isHigh = hasPeriodStats
          ? ((avgPerDay !== null && Number(avgPerDay) > 25) || (writesToday !== null && Number(writesToday) > 30))
          : false;
        const pillText = avgPerDay !== null
          ? `${Number(avgPerDay).toFixed(1)} ${this._t('per_day_unit')}`
          : `${total} ${this._t('writes_unit')}`;

        const statsGridHtml = hasPeriodStats ? `
          <div class="dg-eeprom-grid">
            <div class="dg-eeprom-stat">
              <div class="dg-eeprom-stat-lbl">${this._t('eeprom_today')}</div>
              <div class="dg-eeprom-stat-val">${escapeHtml(writesToday !== null ? writesToday : '—')}</div>
              <div class="dg-eeprom-stat-sub">&nbsp;</div>
            </div>
            <div class="dg-eeprom-stat">
              <div class="dg-eeprom-stat-lbl">${this._t('eeprom_month')}</div>
              <div class="dg-eeprom-stat-val">${escapeHtml(writesMonth !== null ? writesMonth : '—')}</div>
              <div class="dg-eeprom-stat-sub">${this._t('eeprom_prev')} ${escapeHtml(writesPrevMonth !== null ? writesPrevMonth : '—')}</div>
            </div>
            <div class="dg-eeprom-stat">
              <div class="dg-eeprom-stat-lbl">${this._t('eeprom_year')}</div>
              <div class="dg-eeprom-stat-val">${escapeHtml(writesYear !== null ? writesYear : '—')}</div>
              <div class="dg-eeprom-stat-sub">${this._t('eeprom_prev')} ${escapeHtml(writesPrevYear !== null ? writesPrevYear : '—')}</div>
            </div>
            <div class="dg-eeprom-stat">
              <div class="dg-eeprom-stat-lbl">${this._t('eeprom_total')}</div>
              <div class="dg-eeprom-stat-val">${escapeHtml(total)}</div>
              <div class="dg-eeprom-stat-sub">${trackingSince ? `${this._t('eeprom_since')} ${escapeHtml(trackingSince)}` : '&nbsp;'}</div>
            </div>
          </div>
        ` : '';

        return `
          <div class="dg-eeprom-box ${writesSensor ? 'dg-clickable' : ''}" data-more-info="${escapeHtml(writesSensor?.entity_id || '')}">
            <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 8px; gap: 10px;">
              <div style="font-weight: 700; font-size: 0.88em; display: flex; align-items: center; gap: 6px; min-width: 0; line-height: 1.25;">
                <ha-icon icon="mdi:chip" style="--mdc-icon-size: 18px; flex-shrink: 0; color: ${isHigh ? 'var(--dg-warn)' : 'var(--dg-pos)'};"></ha-icon>
                <span>${this._t('sec_eeprom')}</span>
              </div>
              <span class="dg-eeprom-pill ${isHigh ? 'warn' : 'ok'}">
                ${escapeHtml(pillText)}
              </span>
            </div>
            ${statsGridHtml}
            <div class="dg-eeprom-meta">
              <div style="word-break: break-word;">${this._t('lbl_last_write')} <b>${escapeHtml(lastEnt)}</b> (${escapeHtml(lastTime)})</div>
              ${breakdown ? `<div class="dg-eeprom-chips">${breakdown}</div>` : ''}
            </div>
          </div>
        `;
      })();

      tabContentHtml = `
        <div class="dg-sec">
          <div class="dg-sec-title"><ha-icon icon="mdi:server-network" style="--mdc-icon-size: 17px;"></ha-icon> ${this._t('sec_sensors')}</div>
          <div class="dg-table-wrap">
            <table class="dg-table">
              <thead>
                <tr>
                  <th style="padding: 6px;">${this._t('col_sensor')}</th>
                  <th style="padding: 6px; text-align: right;">${this._t('col_value')}</th>
                  <th style="padding: 6px; text-align: center;">${this._t('col_status')}</th>
                </tr>
              </thead>
              <tbody>${rowsHtml}</tbody>
            </table>
          </div>
        </div>

        <div class="dg-sec">
          <div class="dg-sec-title"><ha-icon icon="mdi:solar-power" style="--mdc-icon-size: 17px;"></ha-icon> ${this._t('sec_inverter')}</div>
          <div class="dg-kv-grid">${inverterHtml}</div>
          ${eepromHtml}
        </div>
      `;
    } else if (this._activeTab === 'emhass') {
      const renderVectorCard = (title, stats, unit, icon) => {
        if (!stats) return '';
        return `
          <div class="dg-vec-card">
            <div class="dg-vec-head">
              <ha-icon icon="${icon}" style="--mdc-icon-size: 16px; color: var(--dg-accent);"></ha-icon>
              <span>${escapeHtml(title)}</span>
              <span class="dg-vec-steps">${escapeHtml(stats.count)} ${escapeHtml(this._t('steps_48h'))}</span>
            </div>
            <div class="dg-vec-stats">
              <div><div class="dg-kpi-lbl">${escapeHtml(this._t('stat_min'))}</div><div class="dg-kpi-val">${escapeHtml(stats.min)} ${escapeHtml(unit)}</div></div>
              <div><div class="dg-kpi-lbl">${escapeHtml(this._t('stat_avg'))}</div><div class="dg-kpi-val" style="color: var(--dg-accent);">${escapeHtml(stats.avg)} ${escapeHtml(unit)}</div></div>
              <div><div class="dg-kpi-lbl">${escapeHtml(this._t('stat_max'))}</div><div class="dg-kpi-val">${escapeHtml(stats.max)} ${escapeHtml(unit)}</div></div>
            </div>
          </div>
        `;
      };

      const errBlock = emhassError
        ? `
          <div class="dg-status-strip err">
            <div class="dg-strip-head"><ha-icon icon="mdi:alert-outline" style="--mdc-icon-size:16px;"></ha-icon><span>${escapeHtml(this._t('emhass_err_title'))}</span></div>
            <div><strong>${escapeHtml(this._t('err_status'))}</strong> ${escapeHtml(emhassError.status || this._t('conn_err'))} (${escapeHtml(emhassError.action || 'MPC')})</div>
            <div style="font-family: monospace; font-size: 0.8em; margin-top: 4px; word-break: break-all;">${escapeHtml(emhassError.error || emhassError.message || '')}</div>
            <div style="font-size: 0.75em; opacity: 0.75; margin-top: 4px;">${escapeHtml(this._t('err_time'))} ${escapeHtml(emhassError.timestamp)}</div>
          </div>
        `
        : `
          <div class="dg-status-strip ok">
            <div class="dg-strip-head"><ha-icon icon="mdi:check-circle-outline" style="--mdc-icon-size:16px;"></ha-icon><span>${escapeHtml(this._t('emhass_ok'))}</span></div>
          </div>
        `;

      tabContentHtml = `
        ${errBlock}
        <div class="dg-sec-title">${this._t('vectors_heading')}</div>
        <div style="display: flex; flex-direction: column; gap: 8px;">
          ${renderVectorCard(this._t('vec_load'), emhassSummary.load_forecast_stats, 'W', 'mdi:home-lightning-bolt')}
          ${renderVectorCard(this._t('vec_buy'), emhassSummary.buy_price_stats, currency, 'mdi:cash-fast')}
          ${renderVectorCard(this._t('vec_pv'), emhassSummary.pv_forecast_stats, 'W', 'mdi:solar-power-variant')}
          ${renderVectorCard(this._t('vec_sell'), emhassSummary.sell_price_stats, currency, 'mdi:transmission-tower')}
        </div>
      `;
    } else if (this._activeTab === 'logs') {
      let decisionsHtml = '';
      if (recentDecisions.length === 0) {
        decisionsHtml = `<div class="dg-muted">${escapeHtml(this._t('no_decisions'))}</div>`;
      } else {
        recentDecisions.slice(0, 6).forEach((d) => {
          decisionsHtml += `
            <div class="dg-decision">
              <div class="dg-decision-head">
                <span>${escapeHtml(this._translateBackendText(d.trigger))} → ${escapeHtml(this._translateBackendText(d.action))}</span>
                <span class="dg-muted" style="font-size:0.8em;">${escapeHtml(d.timestamp ? d.timestamp.split(' ')[1] : '')}</span>
              </div>
              <div class="dg-decision-reason">${escapeHtml(this._translateBackendText(d.reason))}</div>
            </div>
          `;
        });
      }

      const isNewestFirst = this._logSortNewest !== false;
      const displayLogs = isNewestFirst ? [...recentLogs].reverse() : [...recentLogs];

      let logsHtml = '';
      if (displayLogs.length === 0) {
        logsHtml = `<div style="color: #94a3b8;">${escapeHtml(this._t('no_logs'))}</div>`;
      } else {
        displayLogs.forEach((l) => {
          let lvlColor = '#34d399';
          if (l.level === 'WARNING') lvlColor = '#fbbf24';
          if (l.level === 'ERROR') lvlColor = '#fb7185';
          logsHtml += `
            <div style="margin-bottom: 4px; word-break: break-all;">
              <span style="color: #94a3b8;">[${escapeHtml(l.timestamp ? l.timestamp.split(' ')[1] : '')}]</span>
              <span style="color: ${lvlColor}; font-weight: 700;">[${escapeHtml(l.level)}]</span>
              <span style="color: #38bdf8;">[${escapeHtml(l.logger)}]</span>
              <span style="color: #f1f5f9;">${escapeHtml(l.message)}</span>
            </div>
          `;
        });
      }

      const sortBtnLabel = isNewestFirst ? this._t('sort_newest') : this._t('sort_oldest');
      const sortIcon = isNewestFirst ? 'mdi:sort-clock-descending-outline' : 'mdi:sort-clock-ascending-outline';

      tabContentHtml = `
        <div class="dg-sec">
          <div class="dg-sec-title"><ha-icon icon="mdi:history" style="--mdc-icon-size: 17px;"></ha-icon> ${this._t('sec_decisions')}</div>
          <div>${decisionsHtml}</div>
        </div>

        <div class="dg-sec">
          <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px; gap: 8px;">
            <div class="dg-sec-title" style="margin-bottom: 0;"><ha-icon icon="mdi:console" style="--mdc-icon-size: 17px;"></ha-icon> ${this._t('sec_logs')}</div>
            <button id="btn-toggle-sort" class="dg-sort-btn">
              <ha-icon icon="${sortIcon}" style="--mdc-icon-size: 14px;"></ha-icon>
              <span>${escapeHtml(sortBtnLabel)}</span>
            </button>
          </div>
          <div id="log-console" class="dg-console">${logsHtml}</div>
        </div>
      `;
    }

    const nextHtml = `
      <style>
        .dg-root {
          --dg-bg: linear-gradient(160deg, #0b1222 0%, #111c33 55%, #0f172a 100%);
          --dg-border: rgba(56, 189, 248, 0.24);
          --dg-shadow: 0 10px 30px rgba(2, 6, 23, 0.45);
          --dg-surface: rgba(30, 41, 59, 0.55);
          --dg-surface-hover: rgba(30, 41, 59, 0.85);
          --dg-surface-border: rgba(148, 163, 184, 0.14);
          --dg-text: #f8fafc;
          --dg-muted: #94a3b8;
          --dg-pos: #34d399;
          --dg-pos-bg: rgba(52, 211, 153, 0.14);
          --dg-accent: #38bdf8;
          --dg-warn: #fbbf24;
          --dg-warn-bg: rgba(251, 191, 36, 0.14);
          --dg-err: #fb7185;
          --dg-err-bg: rgba(251, 113, 133, 0.14);
          --dg-btn-bg: rgba(30, 41, 59, 0.75);
          --dg-sep: rgba(148, 163, 184, 0.14);

          width: 100%;
          min-width: 0;
          box-sizing: border-box;
          background: var(--dg-bg);
          border: 1px solid var(--dg-border);
          box-shadow: var(--dg-shadow);
          border-radius: 18px;
          padding: 16px;
          color: var(--dg-text);
          font-family: inherit;
          font-variant-numeric: tabular-nums;
          display: flex;
          flex-direction: column;
          gap: 12px;
          overflow: hidden;
          overflow-anchor: none;
          contain: layout style;
        }
        .dg-root.is-light {
          --dg-bg: var(--ha-card-background, var(--card-background-color, #ffffff));
          --dg-border: var(--ha-card-border-color, var(--divider-color, rgba(15, 23, 42, 0.12)));
          --dg-shadow: var(--ha-card-box-shadow, 0 4px 18px rgba(15, 23, 42, 0.08));
          --dg-surface: var(--secondary-background-color, #f4f6f9);
          --dg-surface-hover: rgba(15, 23, 42, 0.06);
          --dg-surface-border: rgba(15, 23, 42, 0.08);
          --dg-text: var(--primary-text-color, #0f172a);
          --dg-muted: var(--secondary-text-color, #475569);
          --dg-pos: #15803d;
          --dg-pos-bg: rgba(21, 128, 61, 0.12);
          --dg-accent: #0369a1;
          --dg-warn: #b45309;
          --dg-warn-bg: rgba(180, 83, 9, 0.12);
          --dg-err: #b91c1c;
          --dg-err-bg: rgba(185, 28, 28, 0.12);
          --dg-btn-bg: rgba(15, 23, 42, 0.05);
          --dg-sep: rgba(15, 23, 42, 0.1);
        }
        .dg-root *, .dg-root *::before, .dg-root *::after { box-sizing: border-box; }
        .dg-clickable { cursor: pointer; transition: background 0.15s ease; }
        .dg-clickable:hover { background: var(--dg-surface-hover); }
        .dg-top-bar { display: flex; align-items: center; justify-content: space-between; gap: 10px; }
        .dg-brand { display: flex; align-items: center; gap: 10px; min-width: 0; }
        .dg-logo {
          width: 34px; height: 34px; border-radius: 10px; flex-shrink: 0;
          background: linear-gradient(135deg, #10b981 0%, #0ea5e9 100%);
          box-shadow: 0 4px 12px rgba(14, 165, 233, 0.25);
          display: grid; place-items: center;
        }
        .dg-title { font-size: 1.02rem; font-weight: 700; letter-spacing: -0.02em; color: var(--dg-text); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
        .dg-ver { font-size: 0.68rem; font-weight: 500; color: var(--dg-muted); opacity: 0.7; margin-left: 4px; white-space: nowrap; flex-shrink: 0; }
        .dg-banner {
          display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px;
          padding: 12px; background: var(--dg-surface); border: 1px solid var(--dg-surface-border); border-radius: 12px;
        }
        .dg-banner-left { display: flex; align-items: center; gap: 10px; min-width: 0; flex: 1 1 210px; padding: 2px 4px; border-radius: 8px; }
        .dg-banner-title { font-weight: 700; font-size: 0.95rem; color: var(--dg-text); }
        .dg-banner-sub { font-size: 0.80rem; color: var(--dg-muted); overflow-wrap: anywhere; }
        .dg-banner-actions { display: flex; flex-wrap: wrap; gap: 8px; flex-shrink: 0; }
        .dg-btn-sec {
          padding: 7px 12px; min-height: 34px; background: var(--dg-btn-bg); border: 1px solid var(--dg-surface-border);
          border-radius: 999px; cursor: pointer; font-size: 0.80rem; font-weight: 600; color: var(--dg-text);
          display: inline-flex; align-items: center; gap: 5px;
        }
        .dg-btn-sec:hover { border-color: var(--dg-accent); }
        .dg-btn-pri {
          padding: 7px 12px; min-height: 34px; background: linear-gradient(135deg, #38bdf8 0%, #0ea5e9 100%);
          color: #0b1120; border: none; border-radius: 999px; cursor: pointer; font-size: 0.80rem; font-weight: 700;
          display: inline-flex; align-items: center; gap: 5px;
        }
        .dg-kpi-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 8px; width: 100%; }
        .dg-kpi { padding: 10px 8px; background: var(--dg-surface); border: 1px solid var(--dg-surface-border); border-radius: 12px; text-align: center; }
        .dg-kpi-lbl { font-size: 0.72rem; color: var(--dg-muted); margin-bottom: 3px; }
        .dg-kpi-val { font-weight: 700; font-size: 0.92rem; color: var(--dg-text); }
        .dg-tabs { display: flex; flex-wrap: wrap; gap: 6px; border-bottom: 1px solid var(--dg-sep); padding-bottom: 10px; }
        .dg-tab {
          flex: 1 1 100px; min-height: 36px; padding: 8px 10px; border: 1px solid var(--dg-surface-border);
          border-radius: 10px; cursor: pointer; background: var(--dg-btn-bg); color: var(--dg-text);
          font-weight: 700; font-size: 0.82rem; transition: all 0.15s ease;
        }
        .dg-tab:hover { border-color: var(--dg-accent); }
        .dg-tab.active { background: linear-gradient(135deg, #38bdf8 0%, #0ea5e9 100%); color: #0b1120; border-color: #38bdf8; }
        .dg-sec { display: flex; flex-direction: column; gap: 8px; }
        .dg-sec-title { font-weight: 700; font-size: 0.90rem; display: flex; align-items: center; gap: 6px; color: var(--dg-text); }
        .dg-table-wrap { width: 100%; overflow-x: auto; border-radius: 12px; border: 1px solid var(--dg-surface-border); background: var(--dg-surface); }
        .dg-table { width: 100%; border-collapse: collapse; font-size: 0.86rem; }
        .dg-table thead tr { border-bottom: 1px solid var(--dg-sep); font-size: 0.75rem; color: var(--dg-muted); text-align: left; }
        .dg-tr { border-bottom: 1px solid var(--dg-sep); }
        .dg-tr:last-child { border-bottom: none; }
        .dg-ent-name { font-weight: 600; font-size: 0.86rem; color: var(--dg-text); }
        .dg-ent-id { font-size: 0.72rem; color: var(--dg-muted); word-break: break-all; }
        .dg-ent-val { padding: 7px 6px; text-align: right; vertical-align: top; font-weight: 700; font-size: 0.86rem; white-space: nowrap; color: var(--dg-text); }
        .dg-vec-meta { font-size: 0.72rem; color: var(--dg-accent); margin-top: 2px; }
        .dg-issue-row { display: inline-flex; align-items: center; gap: 4px; font-size: 0.76rem; color: var(--dg-err); font-weight: 700; margin-top: 3px; }
        .dg-kv-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: 8px; }
        .dg-kv-box { display: flex; justify-content: space-between; gap: 8px; padding: 8px 10px; background: var(--dg-surface); border: 1px solid var(--dg-surface-border); border-radius: 10px; font-size: 0.82rem; }
        .dg-kv-k { color: var(--dg-muted); }
        .dg-kv-v { font-weight: 700; color: var(--dg-text); }
        .dg-eeprom-box { margin-top: 4px; padding: 12px; background: var(--dg-surface); border-radius: 12px; border: 1px solid var(--dg-surface-border); }
        .dg-eeprom-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 6px; margin-bottom: 8px; }
        @media (max-width: 520px) { .dg-eeprom-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
        .dg-eeprom-stat { padding: 7px 8px; border-radius: 8px; background: rgba(148, 163, 184, 0.08); border: 1px solid var(--dg-surface-border); text-align: center; min-width: 0; }
        .dg-eeprom-stat-lbl { font-size: 0.68rem; color: var(--dg-muted); text-transform: uppercase; letter-spacing: 0.03em; }
        .dg-eeprom-stat-val { font-size: 1.02rem; font-weight: 800; color: var(--dg-text); line-height: 1.25; margin-top: 2px; }
        .dg-eeprom-stat-sub { font-size: 0.68rem; color: var(--dg-muted); margin-top: 2px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
        .dg-eeprom-pill { font-size: 0.78rem; font-weight: 700; padding: 3px 10px; border-radius: 999px; white-space: nowrap; flex-shrink: 0; }
        .dg-eeprom-pill.ok { background: var(--dg-pos-bg); color: var(--dg-pos); }
        .dg-eeprom-pill.warn { background: var(--dg-warn-bg); color: var(--dg-warn); }
        .dg-eeprom-meta { font-size: 0.78rem; color: var(--dg-muted); display: flex; flex-direction: column; gap: 6px; margin-top: 4px; }
        .dg-eeprom-chips { display: flex; flex-wrap: wrap; gap: 5px; }
        .dg-eeprom-chip { background: rgba(148, 163, 184, 0.12); border: 1px solid var(--dg-surface-border); border-radius: 6px; padding: 2px 7px; font-size: 0.73rem; line-height: 1.35; }
        .dg-vec-card { padding: 12px; background: var(--dg-surface); border-radius: 12px; border: 1px solid var(--dg-surface-border); }
        .dg-vec-head { display: flex; align-items: center; gap: 6px; font-weight: 700; font-size: 0.84rem; margin-bottom: 8px; }
        .dg-vec-steps { font-size: 0.74rem; color: var(--dg-muted); margin-left: auto; font-weight: 500; }
        .dg-vec-stats { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); text-align: center; gap: 6px; }
        .dg-status-strip { padding: 10px 12px; border-radius: 10px; font-size: 0.82rem; }
        .dg-status-strip.ok { background: var(--dg-pos-bg); border-left: 3px solid var(--dg-pos); color: var(--dg-pos); font-weight: 600; }
        .dg-status-strip.warn { background: var(--dg-warn-bg); border-left: 3px solid var(--dg-warn); color: var(--dg-warn); }
        .dg-status-strip.err { background: var(--dg-err-bg); border-left: 3px solid var(--dg-err); color: var(--dg-err); }
        .dg-strip-head { display: flex; align-items: center; gap: 6px; font-weight: 700; }
        .dg-decision { padding: 8px 10px; border-left: 3px solid var(--dg-accent); background: var(--dg-surface); border-radius: 0 10px 10px 0; font-size: 0.82rem; margin-bottom: 6px; }
        .dg-decision-head { display: flex; justify-content: space-between; gap: 8px; font-weight: 700; margin-bottom: 2px; }
        .dg-decision-reason { font-size: 0.78rem; color: var(--dg-muted); }
        .dg-muted { font-size: 0.82rem; color: var(--dg-muted); }
        .dg-sort-btn {
          background: var(--dg-btn-bg); border: 1px solid var(--dg-surface-border); border-radius: 8px;
          padding: 4px 9px; font-size: 0.76rem; cursor: pointer; color: var(--dg-text);
          display: inline-flex; align-items: center; gap: 4px;
        }
        .dg-console {
          background: #0f172a; color: #f1f5f9; padding: 10px; border-radius: 10px;
          font-family: 'SF Mono', Monaco, Consolas, monospace; font-size: 0.76rem;
          max-height: 240px; overflow-y: auto; line-height: 1.45;
          border: 1px solid var(--dg-surface-border);
        }
      </style>

      <div class="dg-root ${dark ? '' : 'is-light'}">
        <div class="dg-top-bar">
          <div class="dg-brand">
            <div class="dg-logo">
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#ffffff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>
                <path d="M9 12l2 2 4-4"/>
              </svg>
            </div>
            <span class="dg-title">${escapeHtml(this.config?.title || this._t('card_title'))}</span>${emsVersion ? `<span class="dg-ver">v${escapeHtml(emsVersion)}</span>` : ''}
          </div>
        </div>
        ${overviewHtml}
        ${tabsHtml}
        ${tabContentHtml}
      </div>
    `;

    if (this._lastRenderedHtml === nextHtml) {
      return;
    }
    this._lastRenderedHtml = nextHtml;

    const prevHeight = this.content.offsetHeight;
    if (prevHeight > 0) {
      this.content.style.minHeight = `${prevHeight}px`;
    }
    this.content.innerHTML = nextHtml;

    if (this._minHeightRaf) {
      cancelAnimationFrame(this._minHeightRaf);
    }
    this._minHeightRaf = requestAnimationFrame(() => {
      this._minHeightRaf = requestAnimationFrame(() => {
        this._minHeightRaf = null;
        if (this.content) this.content.style.minHeight = '';
      });
    });

    // More-info click handlers on KPI tiles, sensor rows, banner, EEPROM box
    this.content.querySelectorAll('[data-more-info]').forEach((el) => {
      const eid = el.getAttribute('data-more-info');
      if (eid) {
        el.addEventListener('click', () => this._fireMoreInfo(eid));
      }
    });

    const newLogConsole = this.content.querySelector('#log-console');
    if (newLogConsole) {
      newLogConsole.scrollTop = prevScrollTop;
      newLogConsole.onscroll = () => {
        this._savedLogScrollTop = newLogConsole.scrollTop;
      };
    }

    const btnToggleSort = this.content.querySelector('#btn-toggle-sort');
    if (btnToggleSort) {
      btnToggleSort.onclick = () => {
        this._logSortNewest = !(this._logSortNewest !== false);
        this._savedLogScrollTop = 0;
        this._lastRenderKey = null;
        this.updateCard();
      };
    }

    const tabHealth = this.content.querySelector('#tab-health');
    const tabEmhass = this.content.querySelector('#tab-emhass');
    const tabLogs = this.content.querySelector('#tab-logs');

    if (tabHealth) tabHealth.onclick = () => { this._activeTab = 'health'; this._lastRenderKey = null; this.updateCard(); };
    if (tabEmhass) tabEmhass.onclick = () => { this._activeTab = 'emhass'; this._lastRenderKey = null; this.updateCard(); };
    if (tabLogs) tabLogs.onclick = () => { this._activeTab = 'logs'; this._lastRenderKey = null; this.updateCard(); };

    const btnOpt = this.content.querySelector('#btn-opt');
    if (btnOpt) {
      btnOpt.onclick = () => {
        btnOpt.textContent = this._t('btn_recalc_running');
        const optBtnId = this._resolveEntity(
          'optimize_now',
          this._buildSiblingCandidates(this._baseEntityId, 'button', ['przelicz_mpc_teraz', 'optimize_now'])
        );
        if (optBtnId) {
          this._hass.callService('button', 'press', { entity_id: optBtnId });
        }
        setTimeout(() => { btnOpt.innerHTML = `<ha-icon icon="mdi:calculator-variant" style="--mdc-icon-size: 15px;"></ha-icon> ${this._t('btn_recalc')}`; }, 2500);
      };
    }

    const btnCopySupport = this.content.querySelector('#btn-copy-support');
    if (btnCopySupport) {
      btnCopySupport.onclick = async () => {
        const bundle = this._buildSupportBundle(diagState, attrs);
        const md = this._formatSupportMarkdown(bundle);
        const ok = await this._copyToClipboard(md);
        if (ok) {
          btnCopySupport.innerHTML = `<ha-icon icon="mdi:check" style="--mdc-icon-size: 15px;"></ha-icon> ${escapeHtml(this._t('btn_copied'))}`;
          setTimeout(() => {
            btnCopySupport.innerHTML = `<ha-icon icon="mdi:content-copy" style="--mdc-icon-size: 15px;"></ha-icon> ${escapeHtml(this._t('btn_copy_support'))}`;
          }, 2600);
        } else {
          const box = this.content.querySelector('#dg-copy-fallback');
          const ta = this.content.querySelector('#dg-copy-textarea');
          if (box && ta) {
            ta.value = md;
            box.style.display = 'block';
            ta.focus();
            ta.select();
          }
        }
      };
    }

    const btnDownload = this.content.querySelector('#btn-download');
    if (btnDownload) {
      btnDownload.onclick = () => {
        const fullReport = this._buildSupportBundle(diagState, attrs);
        this._downloadJson(fullReport, `ems_diagnostics_${new Date().toISOString().slice(0,10)}.json`);
      };
    }
  }
}

if (!customElements.get('smart-storage-diagnostic-card')) {
  customElements.define('smart-storage-diagnostic-card', SmartStorageDiagnosticCard);
}
if (!customElements.get('smart-storage-diagnostic-card-next')) {
  class SmartStorageDiagnosticCardNext extends SmartStorageDiagnosticCard {}
  customElements.define('smart-storage-diagnostic-card-next', SmartStorageDiagnosticCardNext);
}

window.customCards = window.customCards || [];
window.customCards.push({
  type: 'smart-storage-diagnostic-card',
  name: 'Smart Storage EMS: Autodiagnostics',
  description: 'Interactive autodiagnostic dashboard inspecting sensors, units, inverter readback, EMHASS solver vectors, and live logs.'
});
