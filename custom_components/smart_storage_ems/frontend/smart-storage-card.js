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
    pvProd: '☀️ PV Produkcja',
    houseLoad: '🏠 Dom Zużycie',
    battPower: '🔋 Moc Baterii',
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
    configErrorTitle: 'BLOKADA BEZPIECZEŃSTWA: BŁĄD KONFIGURACJI',
    configErrorSub: 'Sterowanie falownikiem wstrzymane dla ochrony magazynu. Popraw encję w opcjach integracji.',
  },
  en: {
    activeFallback: 'Active',
    standby: 'Standby (0 W)',
    charging: 'Charging',
    selfUse: 'Self-Use',
    discharging: 'Discharging',
    pvProd: '☀️ Solar PV',
    houseLoad: '🏠 House Load',
    battPower: '🔋 Battery Power',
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
    configErrorTitle: 'SAFETY HALT: CONFIGURATION ERROR',
    configErrorSub: 'Inverter control halted to protect battery and hardware. Fix entity in integration options.',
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
      const card = document.createElement('ha-card');
      card.style.background = 'linear-gradient(160deg, #0b1222 0%, #111c33 55%, #0f172a 100%)';
      card.style.border = '1px solid rgba(56, 189, 248, 0.24)';
      card.style.borderRadius = '18px';
      card.style.color = '#f1f5f9';
      card.style.boxShadow = '0 10px 32px rgba(2, 6, 23, 0.55), inset 0 1px 0 rgba(56, 189, 248, 0.12)';
      card.style.overflow = 'hidden';
      card.style.overflowAnchor = 'none';
      this.content = document.createElement('div');
      this.content.style.padding = '16px';
      this.content.style.overflowAnchor = 'none';
      card.appendChild(this.content);
      this.appendChild(card);
    }
    this.updateCard();
  }

  setConfig(config) {
    this.config = config || {};
  }

  getCardSize() {
    return 5;
  }

  _lang() {
    const raw = (this._hass?.locale?.language || this._hass?.language || 'en').toLowerCase();
    return raw.startsWith('pl') ? 'pl' : 'en';
  }

  _t() {
    return CARD_I18N[this._lang()];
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
      'Tryb Obserwatora (Off-Grid)': 'Observer Mode (Off-Grid)',
      'Autokonsumpcja (Auto)': 'Self-Consumption (Auto)',
      'Strażnik Importu (Wymuszono Auto)': 'Import Guard (Forced Auto)'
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

  _resolveEntity(configKey, candidates) {
    if (this.config && this.config[configKey]) {
      return this.config[configKey];
    }
    if (!this._hass) return null;
    for (const id of candidates) {
      if (this._hass.states[id]) {
        return id;
      }
    }
    return candidates[0];
  }

  updateCard() {
    if (!this._hass) return;
    const t = this._t();

    // Resolve entities with automatic fallback to Polish and English slugs
    const statusId = this._resolveEntity('status', [
      'sensor.smart_storage_ems_status'
    ]);
    const powerId = this._resolveEntity('target_power', [
      'sensor.smart_storage_ems_moc_zadana',
      'sensor.smart_storage_ems_target_power'
    ]);
    const minSocId = this._resolveEntity('dynamic_min_soc', [
      'sensor.smart_storage_ems_dynamiczny_min_soc',
      'sensor.smart_storage_ems_dynamic_min_soc'
    ]);
    const modeId = this._resolveEntity('operation_mode', [
      'select.smart_storage_ems_tryb_pracy',
      'select.smart_storage_ems_operation_mode'
    ]);
    const guardId = this._resolveEntity('import_guard', [
      'switch.smart_storage_ems_straznik_importu',
      'switch.smart_storage_ems_import_guard'
    ]);
    const stormId = this._resolveEntity('storm_reserve', [
      'switch.smart_storage_ems_rezerwa_burzowa',
      'switch.smart_storage_ems_storm_reserve'
    ]);
    const optBtnId = this._resolveEntity('optimize_now', [
      'button.smart_storage_ems_przelicz_mpc_teraz',
      'button.smart_storage_ems_optimize_now'
    ]);

    // Read status early so we can auto-discover inverter entities configured in Config Flow
    const statusState = this._getState(statusId);
    const statusVal = statusState ? this._translateStatus(statusState.state) : t.activeFallback;
    const cfgEntities = statusState?.attributes?.configured_entities || {};

    // Live power & solar entities (Priority: manual card YAML -> Config Flow entities -> legacy fallback)
    const socId = this._resolveEntity('battery_soc', [
      cfgEntities.battery_soc,
      'sensor.goodwe_battery_state_of_charge',
      'sensor.battery_state_of_charge'
    ].filter(Boolean));
    const pvId = this._resolveEntity('pv_power', [
      cfgEntities.pv_power,
      'sensor.goodwe_pv_power',
      'sensor.pv_power'
    ].filter(Boolean));
    const loadId = this._resolveEntity('load_power', [
      cfgEntities.load_power,
      'sensor.goodwe_house_consumption',
      'sensor.house_consumption'
    ].filter(Boolean));
    const battPowerId = this._resolveEntity('battery_power', [
      cfgEntities.battery_power,
      'sensor.goodwe_battery_power',
      'sensor.battery_power'
    ].filter(Boolean));

    // Skip DOM rebuild when none of this card's tracked entities or language changed (prevents dashboard scroll jumping)
    const renderKey = [
      this._lang(),
      ...[statusId, minSocId, modeId, guardId, stormId, optBtnId, socId, pvId, loadId, battPowerId].map((id) => {
        const st = id ? this._hass?.states?.[id] : null;
        return st ? `${st.state}|${st.last_updated}` : '';
      })
    ].join('||');
    if (this._lastRenderKey === renderKey) {
      return;
    }
    this._lastRenderKey = renderKey;

    // Build compact Variant A Decision Economics Box
    let economicsHtml = '';
    const econ = statusState?.attributes?.decision_economics;
    if (this.config?.show_economics !== false && econ && econ.buy_now !== undefined && econ.buy_now !== null) {
      const cur = t.currency;
      const buyStr = Number(econ.buy_now).toFixed(2);
      const sellPart = (econ.sell_now !== undefined && econ.sell_now !== null)
        ? `<span>${t.econSell}: <b>${Number(econ.sell_now).toFixed(2)} ${cur}</b></span>`
        : '';
      const valleyPart = (econ.min_buy_24h !== undefined && econ.min_buy_time)
        ? `<span>${t.econValley} ${escapeHtml(econ.min_buy_time)}: <b>${Number(econ.min_buy_24h).toFixed(2)} ${cur}</b></span>`
        : '';
      const peakPart = (econ.max_buy_24h !== undefined && econ.max_buy_time)
        ? `<span>${t.econPeak} ${escapeHtml(econ.max_buy_time)}: <b>${Number(econ.max_buy_24h).toFixed(2)} ${cur}</b></span>`
        : '';
      const summaryText = this._lang() === 'pl' ? (econ.summary_pl || '') : (econ.summary_en || econ.summary_pl || '');

      const priceParts = [
        `<span>💰 ${t.econBuy}: <b>${buyStr} ${cur}</b></span>`,
        sellPart,
        valleyPart,
        peakPart,
      ].filter(Boolean).join('<span class="ems-econ-sep">|</span>');

      economicsHtml = `
        <div class="ems-econ-box">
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
    const pvPower = Math.max(0, pvState ? parseFloat(pvState.state) || 0 : 0);

    const loadState = this._getState(loadId);
    const loadPower = loadState ? parseFloat(loadState.state) || 0 : 0;

    const battPowerState = this._getState(battPowerId);
    const battPower = battPowerState ? parseFloat(battPowerState.state) || 0 : 0;

    const modeState = this._getState(modeId);
    const currentMode = modeState ? modeState.state : 'auto_mpc';

    const guardState = this._getState(guardId);
    const guardActive = guardState ? guardState.state === 'on' : true;

    const stormState = this._getState(stormId);
    const stormActive = stormState ? stormState.state === 'on' : false;

    // Power badge styling
    let powerBadgeBg = '#757575';
    let powerLabel = t.standby;

    if (targetPower < -50) {
      powerBadgeBg = '#4caf50'; // Green
      powerLabel = `${t.charging} (${Math.abs(Math.round(targetPower))} W)`;
    } else if (targetPower > 50) {
      powerBadgeBg = '#2196f3'; // Blue
      powerLabel = `${t.selfUse} (${Math.round(targetPower)} W)`;
    } else if (/auto|autokonsumpcja|self/i.test(String(statusVal || ''))) {
      if (battPower > 50) {
        powerBadgeBg = '#2196f3'; // Blue
        powerLabel = `${t.selfUse} (${Math.round(battPower)} W)`;
      } else if (battPower < -50) {
        powerBadgeBg = '#4caf50'; // Green
        powerLabel = `${t.charging} (${Math.abs(Math.round(battPower))} W)`;
      }
    }

    // Battery power format (GoodWe / EMHASS convention: negative = charging, positive = discharging)
    let battPowerFormatted = `${Math.abs(Math.round(battPower))} W`;
    let battPowerColor = '#616161';
    if (battPower < -50) {
      battPowerFormatted = `-${Math.abs(Math.round(battPower))} W (${t.charging})`;
      battPowerColor = '#388e3c';
    } else if (battPower > 50) {
      battPowerFormatted = `+${Math.round(battPower)} W (${t.discharging})`;
      battPowerColor = '#1976d2';
    }

    const configError = statusState?.attributes?.config_error;
    const configDetails = statusState?.attributes?.config_error_details;
    const hasConfigError = !!configError || statusVal.toLowerCase().includes('błąd konfiguracji') || statusVal.toLowerCase().includes('configuration error');

    let configErrorHtml = '';
    if (hasConfigError) {
      const errTitle = t.configErrorTitle;
      const errSub = t.configErrorSub;
      const issueText = configDetails?.issue || statusVal;
      const entityText = configDetails?.entity_id ? `<code>${escapeHtml(configDetails.entity_id)}</code>` : '';
      const labelText = configDetails?.label ? `<strong>${escapeHtml(configDetails.label)}:</strong> ` : '';
      configErrorHtml = `
        <div style="background: rgba(229, 57, 53, 0.12); border: 2px solid var(--error-color, #e53935); border-radius: 10px; padding: 12px; margin-bottom: 2px;">
          <div style="display: flex; align-items: center; gap: 8px; color: var(--error-color, #e53935); font-weight: 700; font-size: 0.95rem;">
            <ha-icon icon="mdi:shield-alert" style="--mdc-icon-size: 24px;"></ha-icon>
            <span>${escapeHtml(errTitle)}</span>
          </div>
          <div style="margin-top: 6px; font-size: 0.85rem; color: var(--primary-text-color, inherit);">
            ${labelText}${entityText}
            <div style="margin-top: 4px; color: var(--error-color, #e53935); font-weight: 600;">⚠️ ${escapeHtml(issueText)}</div>
          </div>
          <div style="margin-top: 6px; font-size: 0.75rem; opacity: 0.85;">${escapeHtml(errSub)}</div>
        </div>
      `;
    }

    // Lock container height during innerHTML swap to prevent browser scroll clamping
    const prevHeight = this.content.offsetHeight;
    if (prevHeight > 0) {
      this.content.style.minHeight = `${prevHeight}px`;
    }
    this.content.innerHTML = `
      <style>
        .ems-container {
          display: flex;
          flex-direction: column;
          gap: 12px;
          font-family: inherit;
          color: #f1f5f9;
          container-type: inline-size;
        }
        .ems-header-row {
          display: flex;
          justify-content: space-between;
          align-items: center;
          flex-wrap: wrap;
          gap: 8px;
        }
        .ems-status-badge {
          background: rgba(56, 189, 248, 0.15);
          border: 1px solid rgba(56, 189, 248, 0.45);
          color: #38bdf8;
          padding: 5px 12px;
          border-radius: 999px;
          font-weight: 600;
          font-size: 0.82rem;
          box-shadow: 0 0 12px rgba(56, 189, 248, 0.15);
          max-width: 100%;
          white-space: nowrap;
          overflow: hidden;
          text-overflow: ellipsis;
        }
        .ems-power-badge {
          background-color: ${powerBadgeBg};
          color: #ffffff;
          padding: 5px 12px;
          border-radius: 999px;
          font-weight: 700;
          font-size: 0.82rem;
          white-space: nowrap;
          font-variant-numeric: tabular-nums;
        }
        .ems-metrics-grid {
          display: grid;
          grid-template-columns: repeat(3, minmax(0, 1fr));
          gap: 8px;
        }
        .ems-metric-card {
          background: rgba(30, 41, 59, 0.55);
          border: 1px solid rgba(148, 163, 184, 0.14);
          border-radius: 12px;
          padding: 10px 8px;
          text-align: center;
          min-width: 0;
        }
        .ems-metric-label {
          font-size: 0.72rem;
          color: #94a3b8;
          font-weight: 500;
          margin-bottom: 4px;
          white-space: nowrap;
          overflow: hidden;
          text-overflow: ellipsis;
        }
        .ems-metric-val {
          font-size: 1.02rem;
          font-weight: 700;
          color: #f8fafc;
          font-variant-numeric: tabular-nums;
          word-break: break-word;
        }
        .ems-battery-box {
          background: rgba(30, 41, 59, 0.55);
          border: 1px solid rgba(148, 163, 184, 0.14);
          border-radius: 12px;
          padding: 14px;
        }
        .ems-soc-row {
          display: flex;
          justify-content: space-between;
          align-items: baseline;
          gap: 8px;
          font-size: 0.95rem;
          font-weight: 600;
          color: #f8fafc;
          font-variant-numeric: tabular-nums;
        }
        .ems-progress-bg {
          background: #1e293b;
          border-radius: 999px;
          height: 20px;
          position: relative;
          overflow: hidden;
          margin-top: 16px;
          box-shadow: inset 0 1px 3px rgba(0, 0, 0, 0.45);
        }
        .ems-progress-fill {
          height: 100%;
          border-radius: 999px;
          background: linear-gradient(90deg, #22c55e 0%, #38bdf8 100%);
          width: ${Math.min(100, Math.max(0, currentSoc))}%;
          transition: width 0.4s ease-in-out;
          box-shadow: 0 0 12px rgba(56, 189, 248, 0.35);
        }
        .ems-min-marker {
          position: absolute;
          top: 0;
          bottom: 0;
          left: ${Math.min(100, Math.max(0, dynamicMinSoc))}%;
          width: 3px;
          background: #f43f5e;
          z-index: 2;
        }
        .ems-min-marker-label {
          position: absolute;
          top: -18px;
          left: ${Math.min(88, Math.max(12, dynamicMinSoc))}%;
          transform: translateX(-50%);
          font-size: 0.72rem;
          color: #fb7185;
          font-weight: 700;
          white-space: nowrap;
        }
        .ems-actions-grid {
          display: grid;
          grid-template-columns: repeat(4, minmax(0, 1fr));
          gap: 6px;
        }
        .ems-btn {
          background: rgba(30, 41, 59, 0.7);
          color: #e2e8f0;
          border: 1px solid rgba(148, 163, 184, 0.2);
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
          border-color: rgba(56, 189, 248, 0.5);
          background: rgba(30, 41, 59, 0.95);
        }
        .ems-btn.active {
          background: linear-gradient(135deg, #38bdf8 0%, #0ea5e9 100%);
          color: #0b1120;
          border-color: #38bdf8;
          box-shadow: 0 0 14px rgba(56, 189, 248, 0.35);
        }
        .ems-toggles-row {
          display: flex;
          justify-content: space-between;
          align-items: center;
          padding-top: 10px;
          border-top: 1px solid rgba(148, 163, 184, 0.14);
          flex-wrap: wrap;
          gap: 10px;
          color: #cbd5e1;
        }
        .ems-econ-box {
          background: rgba(30, 41, 59, 0.55);
          border: 1px solid rgba(148, 163, 184, 0.14);
          border-left: 3px solid #38bdf8;
          border-radius: 10px;
          padding: 9px 12px;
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
          color: #e2e8f0;
          font-variant-numeric: tabular-nums;
        }
        .ems-econ-line {
          display: flex;
          flex-wrap: wrap;
          align-items: center;
          gap: 5px;
        }
        .ems-econ-sep {
          opacity: 0.35;
        }
        .ems-econ-reason {
          font-size: 0.76rem;
          color: #94a3b8;
          line-height: 1.35;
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
          background: linear-gradient(145deg, #10203a 0%, #0b1528 100%);
          border: 1px solid rgba(56, 189, 248, 0.35);
          box-shadow: 0 0 14px rgba(56, 189, 248, 0.22);
          display: flex;
          align-items: center;
          justify-content: center;
          flex-shrink: 0;
        }
        .ems-title {
          font-size: 1.15rem;
          font-weight: 700;
          letter-spacing: -0.02em;
          color: #f8fafc;
          white-space: nowrap;
          overflow: hidden;
          text-overflow: ellipsis;
        }
        .ems-badges-wrap {
          display: flex;
          align-items: center;
          flex-wrap: wrap;
          gap: 6px;
        }
        .ems-switch-label {
          display: inline-flex;
          align-items: center;
          gap: 8px;
          cursor: pointer;
          font-size: 0.82rem;
          color: #cbd5e1;
          user-select: none;
        }
        .ems-switch {
          position: relative;
          display: inline-block;
          width: 38px;
          height: 22px;
          flex-shrink: 0;
        }
        .ems-switch input {
          opacity: 0;
          width: 0;
          height: 0;
          position: absolute;
        }
        .ems-slider {
          position: absolute;
          inset: 0;
          background: #1e293b;
          border: 1px solid rgba(148, 163, 184, 0.28);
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
          background: #f8fafc;
          border-radius: 50%;
          transition: transform 0.22s ease;
          box-shadow: 0 1px 4px rgba(0, 0, 0, 0.4);
        }
        .ems-switch input:checked + .ems-slider.cyan {
          background: linear-gradient(135deg, #38bdf8 0%, #0ea5e9 100%);
          border-color: #38bdf8;
          box-shadow: 0 0 10px rgba(56, 189, 248, 0.45);
        }
        .ems-switch input:checked + .ems-slider.emerald {
          background: linear-gradient(135deg, #22c55e 0%, #16a34a 100%);
          border-color: #22c55e;
          box-shadow: 0 0 10px rgba(34, 197, 94, 0.45);
        }
        .ems-switch input:checked + .ems-slider:before {
          transform: translateX(16px);
        }
        @container (max-width: 390px) {
          .ems-actions-grid {
            grid-template-columns: repeat(2, minmax(0, 1fr));
          }
          .ems-metric-card {
            padding: 8px 4px;
          }
          .ems-metric-val {
            font-size: 0.95rem;
          }
        }
      </style>

      <div class="ems-container">
        <!-- Brand Header + Status -->
        <div class="ems-top-bar">
          <div class="ems-brand">
            <div class="ems-logo-badge">
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none">
                <defs>
                  <linearGradient id="sseGrad" x1="0" y1="0" x2="24" y2="24" gradientUnits="userSpaceOnUse">
                    <stop offset="0%" stop-color="#22c55e"/>
                    <stop offset="100%" stop-color="#38bdf8"/>
                  </linearGradient>
                </defs>
                <rect x="6" y="4" width="12" height="17" rx="2.5" stroke="url(#sseGrad)" stroke-width="1.8"/>
                <rect x="9.5" y="1.8" width="5" height="2.2" rx="0.8" fill="url(#sseGrad)"/>
                <path d="M13 8L9.5 13H12.2L11 17L14.8 11.8H12.1L13 8Z" fill="url(#sseGrad)"/>
              </svg>
            </div>
            <span class="ems-title">${escapeHtml(this.config?.title || 'Smart Storage EMS')}</span>${(statusState?.attributes?.version || this._hass.states['sensor.smart_storage_ems_diagnostyka']?.attributes?.version || this._hass.states['sensor.smart_storage_ems_diagnostics']?.attributes?.version) ? `<span style="font-size: 0.68rem; font-weight: 500; color: rgba(148, 163, 184, 0.55); margin-left: 6px; letter-spacing: 0.02em;">v${escapeHtml(statusState?.attributes?.version || this._hass.states['sensor.smart_storage_ems_diagnostyka']?.attributes?.version || this._hass.states['sensor.smart_storage_ems_diagnostics']?.attributes?.version)}</span>` : ''}
          </div>
          <div class="ems-badges-wrap">
            <span class="ems-status-badge" style="${hasConfigError ? 'background: rgba(244, 63, 94, 0.18); border-color: rgba(244, 63, 94, 0.55); color: #fb7185;' : ''}">${escapeHtml(statusVal)}</span>
            <span class="ems-power-badge">${escapeHtml(powerLabel)}</span>
          </div>
        </div>

        ${configErrorHtml}

        <!-- Metrics Grid -->
        <div class="ems-metrics-grid">
          <div class="ems-metric-card">
            <div class="ems-metric-label">${t.pvProd}</div>
            <div class="ems-metric-val" style="color: #f59e0b; font-size: 1.18rem;">${Math.round(pvPower)} W</div>
          </div>
          <div class="ems-metric-card">
            <div class="ems-metric-label">${t.houseLoad}</div>
            <div class="ems-metric-val" style="font-size: 1.18rem;">${Math.round(loadPower)} W</div>
          </div>
          <div class="ems-metric-card">
            <div class="ems-metric-label">${t.battPower}</div>
            <div class="ems-metric-val" style="color: ${battPowerColor}; font-size: 1.02rem;">${battPowerFormatted}</div>
          </div>
        </div>

        <!-- Battery SoC Box -->
        <div class="ems-battery-box">
          <div class="ems-soc-row">
            <span>${t.socLabel}</span>
            <span style="font-size: 1.25rem;">${currentSoc.toFixed(1)}%</span>
          </div>
          <div style="position: relative;">
            <div class="ems-min-marker-label">Min: ${dynamicMinSoc.toFixed(0)}%</div>
            <div class="ems-progress-bg">
              <div class="ems-min-marker"></div>
              <div class="ems-progress-fill"></div>
            </div>
          </div>
        </div>

        ${economicsHtml}

        <!-- Mode Buttons -->
        <div class="ems-actions-grid">
          <button class="ems-btn ${currentMode === 'auto_mpc' ? 'active' : ''}" data-mode="auto_mpc">${t.btnAuto}</button>
          <button class="ems-btn ${currentMode === 'hold_standby' ? 'active' : ''}" data-mode="hold_standby">${t.btnStandby}</button>
          <button class="ems-btn ${currentMode === 'force_charge' ? 'active' : ''}" data-mode="force_charge">${t.btnCharge}</button>
          <button class="ems-btn ${currentMode === 'self_use' ? 'active' : ''}" data-mode="self_use">${t.btnSelfUse}</button>
        </div>

        <!-- Toggles and Optimize Button -->
        <div class="ems-toggles-row">
          <div style="display: flex; flex-wrap: wrap; gap: 14px; align-items: center;">
            <label class="ems-switch-label">
              <span class="ems-switch">
                <input type="checkbox" id="guardToggle" ${guardActive ? 'checked' : ''} />
                <span class="ems-slider cyan"></span>
              </span>
              ${t.importGuard}
            </label>
            <label class="ems-switch-label">
              <span class="ems-switch">
                <input type="checkbox" id="stormToggle" ${stormActive ? 'checked' : ''} />
                <span class="ems-slider emerald"></span>
              </span>
              ${t.stormReserve}
            </label>
          </div>
          <button class="ems-btn" id="optimizeNowBtn" style="padding: 7px 14px; font-size: 0.80rem;">${t.optimizeNow}</button>
        </div>
      </div>
    `;

    // Event Handlers
    this.content.querySelectorAll('.ems-btn[data-mode]').forEach(btn => {
      btn.onclick = (e) => {
        const mode = e.currentTarget.getAttribute('data-mode');
        this._hass.callService('select', 'select_option', {
          entity_id: modeId,
          option: mode
        });
      };
    });

    const guardToggle = this.content.querySelector('#guardToggle');
    if (guardToggle) {
      guardToggle.onchange = (e) => {
        this._hass.callService('switch', e.target.checked ? 'turn_on' : 'turn_off', {
          entity_id: guardId
        });
      };
    }

    const stormToggle = this.content.querySelector('#stormToggle');
    if (stormToggle) {
      stormToggle.onchange = (e) => {
        this._hass.callService('switch', e.target.checked ? 'turn_on' : 'turn_off', {
          entity_id: stormId
        });
      };
    }

    const optBtn = this.content.querySelector('#optimizeNowBtn');
    if (optBtn) {
      optBtn.onclick = () => {
        optBtn.textContent = t.calculating;
        this._hass.callService('button', 'press', {
          entity_id: optBtnId
        });
        setTimeout(() => { optBtn.textContent = t.optimizeNow; }, 2000);
      };
    }

    if (prevHeight > 0) {
      requestAnimationFrame(() => {
        if (this.content) this.content.style.minHeight = '';
      });
    }
  }
}

customElements.define('smart-storage-card', SmartStorageCard);

window.customCards = window.customCards || [];
window.customCards.push({
  type: 'smart-storage-card',
  name: 'Smart Storage EMS Card',
  description: 'Interactive control card for home battery storage, solar PV, and EMHASS MPC optimization.'
});
