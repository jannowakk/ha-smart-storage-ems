/**
 * Smart Storage EMS - Custom Lovelace Dashboard Card
 * Pure vanilla Web Component for Home Assistant (Zero external dependencies)
 */

const CARD_I18N = {
  pl: {
    activeFallback: 'Aktywny',
    standby: 'Standby (0 W)',
    charging: 'Ładowanie',
    selfUse: 'Autokonsumpcja',
    discharging: 'Rozładowanie',
    pvProd: 'PV Produkcja',
    houseLoad: 'Dom Zużycie',
    battPower: 'Moc Baterii',
    socLabel: 'Poziom Naładowania (SoC)',
    btnAuto: 'Auto MPC',
    btnStandby: 'Standby',
    btnCharge: 'Ładuj',
    btnSelfUse: 'Autokonsumpcja',
    importGuard: 'Strażnik Importu',
    stormReserve: 'Rezerwa Burzowa',
    optimizeNow: 'Przelicz MPC',
    calculating: 'Obliczam...',
    econBuy: 'Zakup',
    econSell: 'RCE',
    econValley: 'Dolina',
    econPeak: 'Szczyt',
    currency: 'zł',
  },
  en: {
    activeFallback: 'Active',
    standby: 'Standby (0 W)',
    charging: 'Charging',
    selfUse: 'Self-Use',
    discharging: 'Discharging',
    pvProd: 'Solar PV',
    houseLoad: 'House Load',
    battPower: 'Battery Power',
    socLabel: 'Battery State of Charge (SoC)',
    btnAuto: 'Auto MPC',
    btnStandby: 'Standby',
    btnCharge: 'Force Charge',
    btnSelfUse: 'Self-Use',
    importGuard: 'Zero Import Guard',
    stormReserve: 'Storm Reserve',
    optimizeNow: 'Optimize MPC',
    calculating: 'Calculating...',
    econBuy: 'Buy',
    econSell: 'RCE',
    econValley: 'Valley',
    econPeak: 'Peak',
    currency: 'PLN',
  },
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

class SmartStorageCard extends HTMLElement {
  set hass(hass) {
    this._hass = hass;
    if (!this.content) {
      this.style.display = 'block';
      this.style.width = '100%';
      const card = document.createElement('ha-card');
      card.style.display = 'block';
      card.style.width = '100%';
      card.style.background = 'transparent';
      card.style.border = 'none';
      card.style.boxShadow = 'none';
      card.style.overflow = 'hidden';
      this.content = document.createElement('div');
      this.content.style.width = '100%';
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
    return 5;
  }

  getGridOptions() {
    return {
      columns: 12,
      rows: 'auto',
      min_columns: 6,
      min_rows: 3,
    };
  }

  _lang() {
    const raw = (this._hass?.locale?.language || this._hass?.language || 'en').toLowerCase();
    return raw.startsWith('pl') ? 'pl' : 'en';
  }

  _t() {
    return CARD_I18N[this._lang()];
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

  _translateStatus(val) {
    if (!val || this._lang() === 'pl') return val;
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
      'Eksport PV (Wysokie RCE / Standby)': 'PV Export (High RCE / Standby)',
      'Oczekiwanie na gotowość encji HA...': 'Waiting for HA entities...',
      'Tryb Obserwatora (Tylko Symulacja)': 'Observer Mode (Simulation Only)',
      'Autokonsumpcja (Auto)': 'Self-Consumption (Auto)',
      'Strażnik Importu (Wymuszono Auto)': 'Import Guard (Forced Auto)',
    };
    if (exact[val]) return exact[val];
    return String(val)
      .replace(/^Ładowanie z sieci \((\d+W)\)$/, 'Grid Charging ($1)')
      .replace(/^Blokada Szczytu Cenowego \(Auto (\d+W)\)$/, 'Price Peak Blocked (Auto $1)')
      .replace(/^Ładowanie z PV \(Auto (\d+W)\)$/, 'PV Charging (Auto $1)')
      .replace(/^Eksport na sieć \((\d+W)\)$/, 'Grid Export ($1)');
  }

  _getState(entityId, defaultVal = null) {
    if (!this._hass || !entityId) return defaultVal;
    return this._hass.states[entityId] || defaultVal;
  }

  _powerToWatts(stateObj) {
    if (!stateObj) return 0;
    const val = parseFloat(stateObj.state);
    if (!Number.isFinite(val)) return 0;
    const rawUnit = stateObj.attributes?.unit_of_measurement;
    const unit = typeof rawUnit === 'string' ? rawUnit.trim().toLowerCase() : '';
    const scaled = (unit === 'kw' || unit === 'kilowatt' || unit === 'kilowatts') ? val * 1000 : val;
    return Number.isFinite(scaled) ? scaled : 0;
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

  _buildSiblingCandidates(statusId, domain, slugs) {
    const candidates = [];
    const match = typeof statusId === 'string'
      ? statusId.match(/^sensor\.(.+)_status(_\d+)?$/)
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

  updateCard() {
    if (!this._hass) return;
    const t = this._t();
    const dark = this._isDark();

    const statusId = this._resolveStatusEntity();
    const powerId = this._resolveEntity(
      'target_power',
      this._buildSiblingCandidates(statusId, 'sensor', ['moc_zadana', 'target_power'])
    );
    const minSocId = this._resolveEntity(
      'dynamic_min_soc',
      this._buildSiblingCandidates(statusId, 'sensor', ['dynamiczny_min_soc', 'dynamic_min_soc'])
    );
    const modeId = this._resolveEntity(
      'operation_mode',
      this._buildSiblingCandidates(statusId, 'select', ['tryb_pracy', 'operation_mode'])
    );
    const guardId = this._resolveEntity(
      'import_guard',
      this._buildSiblingCandidates(statusId, 'switch', ['straznik_importu', 'import_guard'])
    );
    const stormId = this._resolveEntity(
      'storm_reserve',
      this._buildSiblingCandidates(statusId, 'switch', ['rezerwa_burzowa', 'storm_reserve'])
    );
    const optBtnId = this._resolveEntity(
      'optimize_now',
      this._buildSiblingCandidates(statusId, 'button', ['przelicz_mpc_teraz', 'optimize_now'])
    );

    const statusState = this._getState(statusId);
    const statusVal = statusState ? this._translateStatus(statusState.state) : t.activeFallback;
    const cfgEntities = statusState?.attributes?.configured_entities || {};

    const socId = this._resolveEntity('battery_soc', [cfgEntities.battery_soc]);
    const pvId = this._resolveEntity('pv_power', [cfgEntities.pv_power]);
    const loadId = this._resolveEntity('load_power', [cfgEntities.load_power]);
    const battPowerId = this._resolveEntity('battery_power', [cfgEntities.battery_power]);

    const trackedIds = [statusId, powerId, minSocId, modeId, guardId, stormId, optBtnId, socId, pvId, loadId, battPowerId];
    const renderKey = [
      this._lang(),
      dark ? 'd' : 'l',
      this.config?.title || '',
      ...trackedIds.map((id) => {
        const st = id ? this._hass?.states?.[id] : null;
        return st ? `${st.state}|${st.last_updated}|${st.attributes?.unit_of_measurement || ''}` : '';
      }),
    ].join('||');

    if (this._lastRenderKey === renderKey) {
      return;
    }
    this._lastRenderKey = renderKey;

    // Build compact Decision Economics Box
    let economicsHtml = '';
    const econ = statusState?.attributes?.decision_economics;
    if (this.config?.show_economics !== false && econ && econ.buy_now !== undefined && econ.buy_now !== null) {
      const cur = t.currency;
      const buyStr = Number(econ.buy_now).toFixed(2);
      const sellPart = (econ.sell_now !== undefined && econ.sell_now !== null)
        ? `<span>${t.econSell}: <b>${Number(econ.sell_now).toFixed(2)} ${cur}</b></span>`
        : '';
      const peakTimeLabel = this._lang() === 'pl'
        ? (econ.max_buy_time_pl || econ.max_buy_time)
        : (econ.max_buy_time_en || econ.max_buy_time);
      const isFlatEcon = econ.is_flat_window === true
        || (econ.min_buy_24h !== undefined && econ.max_buy_24h !== undefined
            && Math.abs(Number(econ.max_buy_24h) - Number(econ.min_buy_24h)) < 0.01);
      const valleyPart = (!isFlatEcon && econ.min_buy_24h !== undefined && econ.min_buy_time)
        ? `<span>${t.econValley} ${escapeHtml(econ.min_buy_time)}: <b>${Number(econ.min_buy_24h).toFixed(2)} ${cur}</b></span>`
        : '';
      const peakPart = (!isFlatEcon && econ.max_buy_24h !== undefined && peakTimeLabel)
        ? `<span>${t.econPeak} ${escapeHtml(peakTimeLabel)}: <b>${Number(econ.max_buy_24h).toFixed(2)} ${cur}</b></span>`
        : '';
      const summaryText = this._lang() === 'pl' ? (econ.summary_pl || '') : (econ.summary_en || econ.summary_pl || '');

      const priceParts = [
        `<span class="ems-inline-icon"><ha-icon icon="mdi:cash-multiple" style="--mdc-icon-size:14px;color:var(--ems-pos);"></ha-icon>${t.econBuy}: <b>${buyStr} ${cur}</b></span>`,
        sellPart,
        valleyPart,
        peakPart,
      ].filter(Boolean).join('<span class="ems-econ-sep">|</span>');

      economicsHtml = `
        <div class="ems-econ-box ems-clickable" data-more-info="${escapeHtml(statusId || '')}">
          <div class="ems-econ-prices">
            <div class="ems-econ-line">${priceParts}</div>
          </div>
          ${summaryText ? `<div class="ems-econ-reason">↳ ${escapeHtml(summaryText)}</div>` : ''}
        </div>
      `;
    }

    const powerState = this._getState(powerId);
    const targetPower = powerState ? parseFloat(powerState.state) || 0 : 0;

    const minSocState = this._getState(minSocId);
    const dynamicMinSoc = minSocState ? parseFloat(minSocState.state) || 15 : 15;

    const socState = this._getState(socId);
    const currentSoc = socState ? parseFloat(socState.state) || 0 : 0;

    const pvState = this._getState(pvId);
    const pvPower = Math.max(0, this._powerToWatts(pvState));

    const loadState = this._getState(loadId);
    const loadPower = this._powerToWatts(loadState);

    const battPowerState = this._getState(battPowerId);
    const invertBattPower = Boolean(
      this.config?.invert_battery_power ?? statusState?.attributes?.invert_battery_power
    );
    const rawBattPower = this._powerToWatts(battPowerState);
    const battPower = invertBattPower ? -rawBattPower : rawBattPower;

    const modeState = this._getState(modeId);
    const currentMode = modeState ? modeState.state : 'auto_mpc';

    const guardState = this._getState(guardId);
    const guardActive = guardState ? guardState.state === 'on' : true;

    const stormState = this._getState(stormId);
    const stormActive = stormState ? stormState.state === 'on' : false;

    let battPowerFormatted = `${Math.abs(Math.round(battPower))} W`;
    let battPowerColor = 'var(--ems-muted)';
    if (battPower < -50) {
      battPowerFormatted = `${Math.abs(Math.round(battPower))} W (${t.charging})`;
      battPowerColor = 'var(--ems-pos)';
    } else if (battPower > 50) {
      battPowerFormatted = `${Math.round(battPower)} W (${t.discharging})`;
      battPowerColor = 'var(--ems-accent)';
    }

    const configError = statusState?.attributes?.config_error;
    const configDetails = statusState?.attributes?.config_error_details;
    const hasConfigError =
      !!configError ||
      statusVal.toLowerCase().includes('błąd konfiguracji') ||
      statusVal.toLowerCase().includes('configuration error');

    let configErrorHtml = '';
    if (hasConfigError) {
      const errTitle = this._lang() === 'pl' ? 'BLOKADA BEZPIECZEŃSTWA: BŁĄD KONFIGURACJI' : 'SAFETY HALT: CONFIGURATION ERROR';
      const errSub = this._lang() === 'pl'
        ? 'Sterowanie falownikiem wstrzymane dla ochrony magazynu. Popraw encję w opcjach integracji.'
        : 'Inverter control halted to protect battery and hardware. Fix entity in integration options.';
      const issueText = configDetails?.issue || statusVal;
      const entityText = configDetails?.entity_id ? `<code>${escapeHtml(configDetails.entity_id)}</code>` : '';
      const labelText = configDetails?.label ? `<strong>${escapeHtml(configDetails.label)}:</strong> ` : '';
      configErrorHtml = `
        <div class="ems-error-box">
          <div class="ems-error-title">
            <ha-icon icon="mdi:shield-alert" style="--mdc-icon-size: 20px;"></ha-icon>
            <span>${escapeHtml(errTitle)}</span>
          </div>
          <div class="ems-error-body">
            ${labelText}${entityText}
            <div class="ems-error-issue">
              <ha-icon icon="mdi:alert-outline" style="--mdc-icon-size: 15px;"></ha-icon>
              <span>${escapeHtml(issueText)}</span>
            </div>
          </div>
          <div class="ems-error-sub">${escapeHtml(errSub)}</div>
        </div>
      `;
    }

    const versionStr =
      statusState?.attributes?.version ||
      this._hass.states['sensor.smart_storage_ems_diagnostyka']?.attributes?.version ||
      this._hass.states['sensor.smart_storage_ems_diagnostics']?.attributes?.version;

    if (!this._domBuilt) {
      this._domBuilt = true;
      this._ids = {};
      this._lastErrorHtml = null;
      this._lastEconHtml = null;

      this.content.innerHTML = `
      <style>
        .ems-container {
          --ems-bg: linear-gradient(160deg, #0b1222 0%, #111c33 55%, #0f172a 100%);
          --ems-border: rgba(56, 189, 248, 0.24);
          --ems-shadow: 0 10px 30px rgba(2, 6, 23, 0.45);
          --ems-surface: rgba(30, 41, 59, 0.55);
          --ems-surface-hover: rgba(30, 41, 59, 0.85);
          --ems-surface-border: rgba(148, 163, 184, 0.14);
          --ems-text: #f8fafc;
          --ems-muted: #94a3b8;
          --ems-pos: #34d399;
          --ems-accent: #38bdf8;
          --ems-warn: #f59e0b;
          --ems-err: #fb7185;
          --ems-track: #1e293b;
          --ems-sep: rgba(148, 163, 184, 0.14);
          --ems-btn-bg: rgba(30, 41, 59, 0.72);
          --ems-btn-hover: rgba(30, 41, 59, 0.95);
          --ems-btn-text: #e2e8f0;

          width: 100%;
          min-width: 0;
          box-sizing: border-box;
          background: var(--ems-bg);
          border: 1px solid var(--ems-border);
          box-shadow: var(--ems-shadow);
          border-radius: 18px;
          padding: 16px;
          display: flex;
          flex-direction: column;
          gap: 12px;
          font-family: inherit;
          color: var(--ems-text);
          font-variant-numeric: tabular-nums;
          container-type: inline-size;
          contain: layout style;
          overflow: hidden;
          overflow-anchor: none;
        }
        .ems-container.is-light {
          --ems-bg: var(--ha-card-background, var(--card-background-color, #ffffff));
          --ems-border: var(--ha-card-border-color, var(--divider-color, rgba(15, 23, 42, 0.12)));
          --ems-shadow: var(--ha-card-box-shadow, 0 4px 18px rgba(15, 23, 42, 0.08));
          --ems-surface: var(--secondary-background-color, #f4f6f9);
          --ems-surface-hover: rgba(15, 23, 42, 0.06);
          --ems-surface-border: rgba(15, 23, 42, 0.08);
          --ems-text: var(--primary-text-color, #0f172a);
          --ems-muted: var(--secondary-text-color, #475569);
          --ems-pos: #15803d;
          --ems-accent: #0369a1;
          --ems-warn: #b45309;
          --ems-err: #b91c1c;
          --ems-track: rgba(15, 23, 42, 0.12);
          --ems-sep: rgba(15, 23, 42, 0.1);
          --ems-btn-bg: rgba(15, 23, 42, 0.05);
          --ems-btn-hover: rgba(15, 23, 42, 0.1);
          --ems-btn-text: #0f172a;
        }
        .ems-container *, .ems-container *::before, .ems-container *::after {
          box-sizing: border-box;
        }
        .ems-clickable {
          cursor: pointer;
          transition: background 0.15s ease, border-color 0.15s ease, opacity 0.15s ease;
        }
        .ems-clickable:hover {
          background: var(--ems-surface-hover);
        }
        .ems-top-bar {
          display: flex;
          justify-content: space-between;
          align-items: center;
          flex-wrap: wrap;
          gap: 10px;
          margin-bottom: 2px;
        }
        .ems-brand {
          display: flex;
          align-items: center;
          gap: 10px;
          min-width: 0;
        }
        .ems-logo-badge {
          width: 34px;
          height: 34px;
          border-radius: 10px;
          background: linear-gradient(135deg, #10b981 0%, #0ea5e9 100%);
          box-shadow: 0 4px 12px rgba(14, 165, 233, 0.25);
          display: flex;
          align-items: center;
          justify-content: center;
          flex-shrink: 0;
        }
        .ems-title {
          font-size: 1.08rem;
          font-weight: 700;
          letter-spacing: -0.02em;
          color: var(--ems-text);
          white-space: nowrap;
          overflow: hidden;
          text-overflow: ellipsis;
        }
        .ems-ver {
          font-size: 0.68rem;
          font-weight: 500;
          color: var(--ems-muted);
          opacity: 0.7;
          margin-left: 4px;
        }
        .ems-badges-wrap {
          display: flex;
          align-items: center;
          flex-wrap: wrap;
          gap: 6px;
        }
        .ems-status-badge {
          background: rgba(56, 189, 248, 0.14);
          border: 1px solid rgba(56, 189, 248, 0.35);
          color: var(--ems-accent);
          padding: 4px 11px;
          border-radius: 999px;
          font-weight: 600;
          font-size: 0.78rem;
          max-width: 100%;
          white-space: nowrap;
          overflow: hidden;
          text-overflow: ellipsis;
        }
        .ems-status-badge.is-err {
          background: rgba(244, 63, 94, 0.14);
          border-color: rgba(244, 63, 94, 0.45);
          color: var(--ems-err);
        }
        .ems-power-badge {
          background-color: #64748b;
          color: #ffffff;
          padding: 4px 11px;
          border-radius: 999px;
          font-weight: 700;
          font-size: 0.78rem;
          white-space: nowrap;
          cursor: pointer;
        }
        .ems-power-badge:hover { opacity: 0.9; }
        .ems-metrics-grid {
          display: grid;
          grid-template-columns: repeat(3, minmax(0, 1fr));
          gap: 8px;
          width: 100%;
        }
        .ems-metric-card {
          background: var(--ems-surface);
          border: 1px solid var(--ems-surface-border);
          border-radius: 12px;
          padding: 10px 8px;
          text-align: center;
          min-width: 0;
        }
        .ems-metric-label {
          display: inline-flex;
          align-items: center;
          justify-content: center;
          gap: 4px;
          max-width: 100%;
          font-size: 0.72rem;
          color: var(--ems-muted);
          font-weight: 500;
          margin-bottom: 4px;
          white-space: nowrap;
          overflow: hidden;
          text-overflow: ellipsis;
        }
        .ems-metric-val {
          font-size: 1.05rem;
          font-weight: 700;
          color: var(--ems-text);
          word-break: break-word;
        }
        .ems-battery-box {
          background: var(--ems-surface);
          border: 1px solid var(--ems-surface-border);
          border-radius: 12px;
          padding: 14px;
        }
        .ems-soc-row {
          display: flex;
          justify-content: space-between;
          align-items: baseline;
          gap: 8px;
          font-size: 0.92rem;
          font-weight: 600;
          color: var(--ems-text);
        }
        .ems-progress-bg {
          background: var(--ems-track);
          border-radius: 999px;
          height: 18px;
          position: relative;
          overflow: hidden;
          margin-top: 16px;
        }
        .ems-progress-fill {
          height: 100%;
          border-radius: 999px;
          background: linear-gradient(90deg, #22c55e 0%, #38bdf8 100%);
          width: 0%;
          transition: width 0.4s ease-in-out;
        }
        .ems-min-marker {
          position: absolute;
          top: 0;
          bottom: 0;
          left: 15%;
          width: 3px;
          background: #f43f5e;
          z-index: 2;
        }
        .ems-min-marker-label {
          position: absolute;
          top: -18px;
          left: 15%;
          transform: translateX(-50%);
          font-size: 0.72rem;
          color: var(--ems-err);
          font-weight: 700;
          white-space: nowrap;
          cursor: pointer;
        }
        .ems-econ-box {
          background: var(--ems-surface);
          border: 1px solid var(--ems-surface-border);
          border-left: 3px solid var(--ems-accent);
          border-radius: 12px;
          padding: 10px 12px;
          display: flex;
          flex-direction: column;
          gap: 5px;
        }
        .ems-econ-prices {
          display: flex;
          justify-content: space-between;
          align-items: center;
          flex-wrap: wrap;
          gap: 6px;
          font-size: 0.78rem;
          color: var(--ems-text);
        }
        .ems-econ-line {
          display: flex;
          flex-wrap: wrap;
          align-items: center;
          gap: 5px;
        }
        .ems-inline-icon {
          display: inline-flex;
          align-items: center;
          gap: 4px;
        }
        .ems-econ-sep { opacity: 0.35; }
        .ems-econ-reason {
          font-size: 0.76rem;
          color: var(--ems-muted);
          line-height: 1.35;
        }
        .ems-actions-grid {
          display: grid;
          grid-template-columns: repeat(4, minmax(0, 1fr));
          gap: 6px;
          width: 100%;
        }
        .ems-btn {
          background: var(--ems-btn-bg);
          color: var(--ems-btn-text);
          border: 1px solid var(--ems-surface-border);
          border-radius: 10px;
          padding: 9px 6px;
          min-height: 36px;
          font-size: 0.78rem;
          font-weight: 600;
          cursor: pointer;
          text-align: center;
          transition: all 0.2s ease;
          white-space: nowrap;
          overflow: hidden;
          text-overflow: ellipsis;
        }
        .ems-btn:hover {
          border-color: var(--ems-accent);
          background: var(--ems-btn-hover);
        }
        .ems-btn.active {
          background: linear-gradient(135deg, #38bdf8 0%, #0ea5e9 100%);
          color: #0b1120;
          border-color: #38bdf8;
          box-shadow: 0 0 12px rgba(56, 189, 248, 0.3);
        }
        .ems-toggles-row {
          display: flex;
          justify-content: space-between;
          align-items: center;
          padding-top: 10px;
          border-top: 1px solid var(--ems-sep);
          flex-wrap: wrap;
          gap: 10px;
          color: var(--ems-muted);
        }
        .ems-switch-label {
          display: inline-flex;
          align-items: center;
          gap: 8px;
          cursor: pointer;
          font-size: 0.80rem;
          color: var(--ems-text);
          user-select: none;
        }
        .ems-switch {
          position: relative;
          display: inline-block;
          width: 38px;
          height: 22px;
          flex-shrink: 0;
        }
        .ems-switch input { opacity: 0; width: 0; height: 0; position: absolute; }
        .ems-slider {
          position: absolute;
          inset: 0;
          background: var(--ems-track);
          border: 1px solid var(--ems-surface-border);
          border-radius: 999px;
          transition: all 0.22s ease;
        }
        .ems-slider:before {
          content: "";
          position: absolute;
          height: 16px;
          width: 16px;
          left: 2px;
          top: 2px;
          background: #ffffff;
          border-radius: 50%;
          transition: transform 0.22s ease;
          box-shadow: 0 1px 4px rgba(0, 0, 0, 0.35);
        }
        .ems-switch input:checked + .ems-slider.cyan {
          background: linear-gradient(135deg, #38bdf8 0%, #0ea5e9 100%);
          border-color: #38bdf8;
        }
        .ems-switch input:checked + .ems-slider.emerald {
          background: linear-gradient(135deg, #22c55e 0%, #16a34a 100%);
          border-color: #22c55e;
        }
        .ems-switch input:checked + .ems-slider:before { transform: translateX(16px); }
        .ems-error-box {
          background: rgba(244, 63, 94, 0.1);
          border: 1px solid rgba(244, 63, 94, 0.35);
          border-left: 3px solid var(--ems-err);
          border-radius: 12px;
          padding: 12px;
        }
        .ems-error-title {
          display: flex;
          align-items: center;
          gap: 8px;
          color: var(--ems-err);
          font-weight: 700;
          font-size: 0.88rem;
        }
        .ems-error-body { margin-top: 6px; font-size: 0.82rem; color: var(--ems-text); }
        .ems-error-issue {
          display: flex;
          align-items: center;
          gap: 5px;
          margin-top: 4px;
          color: var(--ems-err);
          font-weight: 600;
        }
        .ems-error-sub { margin-top: 6px; font-size: 0.74rem; color: var(--ems-muted); }
        .ems-slot:empty { display: none; }

        @container (max-width: 390px) {
          .ems-actions-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
          .ems-metric-card { padding: 8px 4px; }
          .ems-metric-val { font-size: 0.94rem; }
        }
      </style>

      <div class="ems-container" data-el="container">
        <div class="ems-top-bar">
          <div class="ems-brand">
            <div class="ems-logo-badge">
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#ffffff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <rect x="6" y="4" width="12" height="17" rx="2.5"/>
                <line x1="10" y1="2" x2="14" y2="2"/>
                <path d="M13 8.5L9.8 13h2.4L11 16.5L14.2 12h-2.4L13 8.5z" fill="#ffffff" stroke="none"/>
              </svg>
            </div>
            <span class="ems-title" data-el="title"></span><span class="ems-ver" data-el="ver" style="display:none;"></span>
          </div>
          <div class="ems-badges-wrap">
            <span class="ems-status-badge ems-clickable" data-el="statusBadge"></span>
          </div>
        </div>

        <div class="ems-slot" data-el="errorSlot"></div>

        <div class="ems-metrics-grid">
          <div class="ems-metric-card ems-clickable" data-el="pvCard">
            <div class="ems-metric-label"><ha-icon icon="mdi:solar-power-variant" style="--mdc-icon-size:14px;color:var(--ems-warn);"></ha-icon><span data-el="pvLabel"></span></div>
            <div class="ems-metric-val" data-el="pvVal" style="color: var(--ems-warn); font-size: 1.14rem;"></div>
          </div>
          <div class="ems-metric-card ems-clickable" data-el="loadCard">
            <div class="ems-metric-label"><ha-icon icon="mdi:home-lightning-bolt-outline" style="--mdc-icon-size:14px;color:var(--ems-accent);"></ha-icon><span data-el="loadLabel"></span></div>
            <div class="ems-metric-val" data-el="loadVal" style="font-size: 1.14rem;"></div>
          </div>
          <div class="ems-metric-card ems-clickable" data-el="battCard">
            <div class="ems-metric-label"><ha-icon icon="mdi:battery-charging" style="--mdc-icon-size:14px;color:var(--ems-pos);"></ha-icon><span data-el="battLabel"></span></div>
            <div class="ems-metric-val" data-el="battVal" style="font-size: 0.98rem;"></div>
          </div>
        </div>

        <div class="ems-battery-box ems-clickable" data-el="socBox">
          <div class="ems-soc-row">
            <span data-el="socLabel"></span>
            <span data-el="socVal" style="font-size: 1.22rem;"></span>
          </div>
          <div style="position: relative;">
            <div class="ems-min-marker-label" data-el="minLabel"></div>
            <div class="ems-progress-bg">
              <div class="ems-min-marker" data-el="minMarker"></div>
              <div class="ems-progress-fill" data-el="progressFill"></div>
            </div>
          </div>
        </div>

        <div class="ems-slot" data-el="econSlot"></div>

        <div class="ems-actions-grid">
          <button class="ems-btn" data-mode="auto_mpc" data-el="btnAuto"></button>
          <button class="ems-btn" data-mode="hold_standby" data-el="btnStandby"></button>
          <button class="ems-btn" data-mode="force_charge" data-el="btnCharge"></button>
          <button class="ems-btn" data-mode="self_use" data-el="btnSelfUse"></button>
        </div>

        <div class="ems-toggles-row">
          <div style="display: flex; flex-wrap: wrap; gap: 14px; align-items: center;">
            <label class="ems-switch-label">
              <span class="ems-switch">
                <input type="checkbox" id="guardToggle" data-el="guardToggle" />
                <span class="ems-slider cyan"></span>
              </span>
              <span data-el="guardLabel"></span>
            </label>
            <label class="ems-switch-label">
              <span class="ems-switch">
                <input type="checkbox" id="stormToggle" data-el="stormToggle" />
                <span class="ems-slider emerald"></span>
              </span>
              <span data-el="stormLabel"></span>
            </label>
          </div>
          <button class="ems-btn" id="optimizeNowBtn" data-el="optBtn" style="padding: 7px 14px; font-size: 0.78rem;"></button>
        </div>
      </div>
    `;

      this._els = {};
      this.content.querySelectorAll('[data-el]').forEach((el) => {
        this._els[el.getAttribute('data-el')] = el;
      });

      this._els.statusBadge.addEventListener('click', () => this._fireMoreInfo(this._ids.statusId));
      this._els.pvCard.addEventListener('click', () => this._fireMoreInfo(this._ids.pvId));
      this._els.loadCard.addEventListener('click', () => this._fireMoreInfo(this._ids.loadId));
      this._els.battCard.addEventListener('click', () => this._fireMoreInfo(this._ids.battPowerId));
      this._els.socBox.addEventListener('click', () => this._fireMoreInfo(this._ids.socId));
      this._els.minLabel.addEventListener('click', (e) => {
        e.stopPropagation();
        this._fireMoreInfo(this._ids.minSocId);
      });
      this._els.econSlot.addEventListener('click', () => this._fireMoreInfo(this._ids.statusId));

      this.content.querySelectorAll('.ems-btn[data-mode]').forEach((btn) => {
        btn.addEventListener('click', (e) => {
          const mode = e.currentTarget.getAttribute('data-mode');
          if (this._hass && this._ids.modeId) {
            this._hass.callService('select', 'select_option', {
              entity_id: this._ids.modeId,
              option: mode,
            });
          }
        });
      });

      this._els.guardToggle.addEventListener('change', (e) => {
        if (this._hass && this._ids.guardId) {
          this._hass.callService('switch', e.target.checked ? 'turn_on' : 'turn_off', {
            entity_id: this._ids.guardId,
          });
        }
      });

      this._els.stormToggle.addEventListener('change', (e) => {
        if (this._hass && this._ids.stormId) {
          this._hass.callService('switch', e.target.checked ? 'turn_on' : 'turn_off', {
            entity_id: this._ids.stormId,
          });
        }
      });

      this._els.optBtn.addEventListener('click', () => {
        const curT = this._t();
        this._els.optBtn.textContent = curT.calculating;
        if (this._hass && this._ids.optBtnId) {
          this._hass.callService('button', 'press', {
            entity_id: this._ids.optBtnId,
          });
        }
        clearTimeout(this._optResetTimer);
        this._optResetTimer = setTimeout(() => {
          this._optResetTimer = null;
          if (this._els?.optBtn) {
            this._els.optBtn.textContent = this._t().optimizeNow;
          }
        }, 2000);
      });
    }

    this._ids = { statusId, powerId, minSocId, modeId, guardId, stormId, optBtnId, socId, pvId, loadId, battPowerId };
    const els = this._els;

    els.container.classList.toggle('is-light', !dark);
    els.title.textContent = this.config?.title || 'Smart Storage EMS';
    if (versionStr) {
      els.ver.textContent = `v${versionStr}`;
      els.ver.style.display = '';
      this._syncDocumentTitle(versionStr);
    } else {
      els.ver.style.display = 'none';
    }

    els.statusBadge.textContent = statusVal;
    els.statusBadge.classList.toggle('is-err', hasConfigError);

    if (this._lastErrorHtml !== configErrorHtml) {
      this._lastErrorHtml = configErrorHtml;
      els.errorSlot.innerHTML = configErrorHtml;
    }

    els.pvLabel.textContent = t.pvProd;
    els.pvVal.textContent = `${Math.round(pvPower)} W`;
    els.loadLabel.textContent = t.houseLoad;
    els.loadVal.textContent = `${Math.round(loadPower)} W`;
    els.battLabel.textContent = t.battPower;
    els.battVal.textContent = battPowerFormatted;
    els.battVal.style.color = battPowerColor;

    els.socLabel.textContent = t.socLabel;
    els.socVal.textContent = `${currentSoc.toFixed(1)}%`;
    els.minLabel.textContent = `Min: ${dynamicMinSoc.toFixed(0)}%`;
    els.minLabel.style.left = `${Math.min(88, Math.max(12, dynamicMinSoc))}%`;
    els.minMarker.style.left = `${Math.min(100, Math.max(0, dynamicMinSoc))}%`;
    els.progressFill.style.width = `${Math.min(100, Math.max(0, currentSoc))}%`;

    if (this._lastEconHtml !== economicsHtml) {
      this._lastEconHtml = economicsHtml;
      els.econSlot.innerHTML = economicsHtml;
    }

    els.btnAuto.textContent = t.btnAuto;
    els.btnAuto.classList.toggle('active', currentMode === 'auto_mpc');
    els.btnStandby.textContent = t.btnStandby;
    els.btnStandby.classList.toggle('active', currentMode === 'hold_standby');
    els.btnCharge.textContent = t.btnCharge;
    els.btnCharge.classList.toggle('active', currentMode === 'force_charge');
    els.btnSelfUse.textContent = t.btnSelfUse;
    els.btnSelfUse.classList.toggle('active', currentMode === 'self_use');

    els.guardToggle.checked = guardActive;
    els.guardLabel.textContent = t.importGuard;
    els.stormToggle.checked = stormActive;
    els.stormLabel.textContent = t.stormReserve;
    if (!this._optResetTimer) {
      els.optBtn.textContent = t.optimizeNow;
    }
  }

  _syncDocumentTitle(versionStr) {
    if (!versionStr || !this.isConnected) return;
    this._appliedTitleVersion = String(versionStr);
    const apply = () => {
      if (!this.isConnected || !this._appliedTitleVersion) return;
      const prefix = `v${this._appliedTitleVersion} – `;
      const cur = document.title || '';
      if (cur.startsWith(prefix)) return;
      const clean = cur.replace(/^v\d+\.\d+\.\d+[^\s]*\s+[–-]\s+/, '');
      document.title = clean ? `${prefix}${clean}` : `v${this._appliedTitleVersion}`;
    };
    apply();
    if (!this._titleObserver) {
      const titleEl = document.querySelector('title');
      if (titleEl) {
        this._titleObserver = new MutationObserver(apply);
        this._titleObserver.observe(titleEl, { childList: true, characterData: true, subtree: true });
      }
    }
  }

  disconnectedCallback() {
    if (this._titleObserver) {
      this._titleObserver.disconnect();
      this._titleObserver = null;
    }
    if (this._appliedTitleVersion) {
      const prefix = `v${this._appliedTitleVersion} – `;
      if ((document.title || '').startsWith(prefix)) {
        document.title = document.title.slice(prefix.length);
      }
      this._appliedTitleVersion = null;
    }
  }
}

if (!customElements.get('smart-storage-card')) {
  customElements.define('smart-storage-card', SmartStorageCard);
}
if (!customElements.get('smart-storage-card-next')) {
  class SmartStorageCardNext extends SmartStorageCard {}
  customElements.define('smart-storage-card-next', SmartStorageCardNext);
}

window.customCards = window.customCards || [];
window.customCards.push({
  type: 'smart-storage-card',
  name: 'Smart Storage EMS Card',
  description: 'Interactive control card for home battery storage, solar PV, and EMHASS MPC optimization.',
});
