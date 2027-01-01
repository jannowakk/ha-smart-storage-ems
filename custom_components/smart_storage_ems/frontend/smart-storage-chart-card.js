/**
 * Smart Storage EMS - Dedicated High-Performance Interactive MPC Chart Card
 * State-of-the-Art Clean UI with 24h Visual Timeline & 3 Intuitive Views
 * Pure vanilla Web Component for Home Assistant (Zero external dependencies)
 */

const CHART_I18N = {
  pl: {
    defaultTitle: 'Smart Storage EMS: Plan Pracy Baterii i Prognozy',
    timelineTitle: 'Harmonogram Doby (24h):',
    tlCharge: 'Ładowanie',
    tlSelfUse: 'Zasilanie Domu',
    tlHold: 'Czuwanie / Rezerwa',
    tlExport: 'Eksport PV',
    kpiCharge: 'Ładowanie z sieci',
    kpiDischarge: 'Zasilanie z baterii',
    kpiSolar: 'Prognoza PV',
    kpiMinSoc: 'Min SoC (Rezerwa)',
    tabBattery: 'Bateria & SoC',
    tabSolar: 'Słońce vs Dom',
    tabPrices: 'Taryfy i Ceny',
    tabAll: 'Wszystko',
    horizonPrefix: 'Horyzont: 48h (Krok 30m)',
    horizonPrefix24: 'Horyzont: 24h (Krok 30m)',
    zoomToday: '24h',
    zoom48: '48h',
    sellNow: 'RCE Teraz',
    legCharging: 'Ładowanie Baterii (W)',
    legSelfUse: 'Autokonsumpcja (W)',
    legExport: 'Eksport Sieciowy (W)',
    legImport: 'Import Sieciowy (W)',
    legPv: 'Produkcja PV (W)',
    legLoad: 'Prognoza Dom (W)',
    legSoc: 'Krzywa SoC (%)',
    legMinSoc: 'Linia Rezerwy Min SoC',
    legTariff: 'Zakup / Taryfa',
    legRce: 'Sprzedaż RCE',
    waitTitle: 'Oczekiwanie na wyniki optymalizacji z EMHASS',
    waitSub1: 'Wykres pojawi się automatycznie po publikacji sensor.p_batt_forecast',
    waitSub2: '(Kliknij "Przelicz MPC Teraz" lub sprawdź URL EMHASS w konfiguracji)',
    nowMarker: 'TERAZ',
    locale: 'pl-PL',
    ttStandby: 'Standby (0 W)',
    ttCharging: 'Ładowanie',
    ttSelfUse: 'Autokonsumpcja',
    ttNoGrid: '0 W (Brak wymiany)',
    ttImport: 'Import',
    ttExport: 'Eksport',
    ttBuy: 'Zakup',
    ttSell: 'Sprzedaż (RCE)',
    ttBattPlan: 'Plan Baterii',
    ttGrid: 'Sieć OSD',
    ttSoc: 'Krzywa SoC',
    ttReserve: 'Rezerwa',
    ttPv: 'Prognoza PV',
    ttLoad: 'Prognoza Dom',
    zoneCheap: 'Tania',
    zoneMid: 'Średnia',
    zonePeak: 'Szczyt',
    zoneFlat: 'Stała',
    pillNoExpensive: '0.0 kWh drogiego zakupu',
    pillExpensive: 'drogiego zakupu',
    pillGridImport: 'Pobór z sieci',
    pillMinSoc: 'Min',
    pillAt: 'o',
    pillPvAllUsed: '100% PV wykorzystane',
    pillPvExport: 'nadwyżki PV do sieci',
    phaseCharge: 'Ładowanie',
    phaseDischarge: 'Z baterii',
    phaseExport: 'Eksport',
    phaseHold: 'Oszczędzanie',
    phaseDeficit: 'Brak zapasu',
    phaseIdle: 'Postój',
    reasonChargePv: 'Zostawia miejsce na słońce (PV)',
    reasonChargeExact: 'Wystarczy dokładnie do',
    reasonChargeForPeak: 'Doładowanie na szczyt',
    reasonChargeFullForPeak: 'Pełne ładowanie przed szczytem',
    reasonChargeFromPv: 'Ładowanie z nadwyżki PV',
    reasonChargePowerLimit: 'Ograniczone mocą ładowania',
    reasonChargeStandard: 'Ładowanie w tanim oknie',
    reasonHoldPeak: 'Trzyma baterię na droższy szczyt',
    reasonHoldPeakLowLoad: 'Pobór z sieci przy małej mocy — zachowuje baterię na większe obciążenie',
    reasonHoldReserve: 'Oszczędza zapas baterii',
    reasonDischargeAvoid: 'Unika drogiego zakupu',
    reasonDischargeForPv: 'Robi miejsce na nadwyżkę PV',
    reasonDischargeSelfUse: 'Autokonsumpcja (tania strefa)',
    reasonExportProfit: 'Sprzedaż z zyskiem (RCE > koszt)',
    reasonDeficit: 'Brak zapasu — dobiera w szczycie',
    reasonIdle: 'Bilans zerowy / postój',
    drawerNow: 'Teraz',
    drawerPeak: 'Szczyt',
    drawerSaves: 'Oszczędza',
    drawerReserve: 'Rezerwa',
    drawerGridCharge: 'Z sieci',
    drawerPvSpace: 'Miejsce na PV',
    drawerUnused: 'Niepotrzebne',
    drawerHint: 'Kliknij fazę na pasku, aby podświetlić na wykresie',
    pinLanding: 'Lądowanie na',
    pinPvCap: 'Miejsce na PV',
    pinHold: 'Czeka na szczyt',
    legExpensiveImport: 'Drogi zakup (Szczyt)',
    legTariffZones: 'Strefy taryfowe',
    ttSyncVisible: 'Tooltip: Widoczne',
    ttSyncAll: 'Tooltip: Pełny',
    ttSyncTitle: 'Koreluj tooltip z widocznymi elementami wykresu',
  },
  en: {
    defaultTitle: 'Smart Storage EMS: Battery Schedule & Forecasts',
    timelineTitle: '24h Daily Timeline:',
    tlCharge: 'Grid Charging',
    tlSelfUse: 'Home Powering',
    tlHold: 'Standby / Reserve',
    tlExport: 'PV Export',
    kpiCharge: 'Grid Charge',
    kpiDischarge: 'Battery Discharge',
    kpiSolar: 'Solar Forecast',
    kpiMinSoc: 'Min SoC Reserve',
    tabBattery: 'Battery & SoC',
    tabSolar: 'Solar vs Load',
    tabPrices: 'Tariffs & Prices',
    tabAll: 'All',
    horizonPrefix: 'Horizon: 48h (30m step)',
    horizonPrefix24: 'Horizon: 24h (30m step)',
    zoomToday: '24h',
    zoom48: '48h',
    sellNow: 'Sell Price Now',
    legCharging: 'Battery Charging (W)',
    legSelfUse: 'Self-Consumption (W)',
    legExport: 'Grid Export (W)',
    legImport: 'Grid Import (W)',
    legPv: 'Solar PV (W)',
    legLoad: 'House Load Forecast (W)',
    legSoc: 'SoC Trajectory (%)',
    legMinSoc: 'Min SoC Reserve',
    legTariff: 'Buy Tariff',
    legRce: 'Sell Price (RCE)',
    waitTitle: 'Waiting for EMHASS optimization results',
    waitSub1: 'The chart will appear automatically once sensor.p_batt_forecast updates',
    waitSub2: '(Click "Optimize MPC" or check your EMHASS URL in settings)',
    nowMarker: 'NOW',
    locale: 'en-GB',
    ttStandby: 'Standby (0 W)',
    ttCharging: 'Charging',
    ttSelfUse: 'Self-Use',
    ttNoGrid: '0 W (Balanced)',
    ttImport: 'Import',
    ttExport: 'Export',
    ttBuy: 'Buy',
    ttSell: 'Sell (RCE)',
    ttBattPlan: 'Battery Plan',
    ttGrid: 'Grid Power',
    ttSoc: 'SoC Trajectory',
    ttReserve: 'Reserve',
    ttPv: 'PV Forecast',
    ttLoad: 'Load Forecast',
    zoneCheap: 'Off-peak',
    zoneMid: 'Mid',
    zonePeak: 'Peak',
    zoneFlat: 'Flat',
    pillNoExpensive: '0.0 kWh peak import',
    pillExpensive: 'peak import',
    pillGridImport: 'Grid import',
    pillMinSoc: 'Min',
    pillAt: 'at',
    pillPvAllUsed: '100% PV self-used',
    pillPvExport: 'PV export surplus',
    phaseCharge: 'Charge',
    phaseDischarge: 'Battery',
    phaseExport: 'Export',
    phaseHold: 'Hold',
    phaseDeficit: 'Deficit',
    phaseIdle: 'Standby',
    reasonChargePv: 'Leaves room for solar (PV)',
    reasonChargeExact: 'Exact fit until',
    reasonChargeForPeak: 'Pre-charge for peak',
    reasonChargeFullForPeak: 'Full charge before peak',
    reasonChargeFromPv: 'Charging from PV surplus',
    reasonChargePowerLimit: 'Limited by charge power',
    reasonChargeStandard: 'Charging in cheap window',
    reasonHoldPeak: 'Holding battery for peak price',
    reasonHoldPeakLowLoad: 'Grid import at low load — saves battery for higher load',
    reasonHoldReserve: 'Preserving battery reserve',
    reasonDischargeAvoid: 'Avoiding peak grid import',
    reasonDischargeForPv: 'Making room for solar PV surplus',
    reasonDischargeSelfUse: 'Self-consumption (cheap zone)',
    reasonExportProfit: 'Profitable export (sell > cost)',
    reasonDeficit: 'Battery empty — peak grid import',
    reasonIdle: 'Balanced / standby',
    drawerNow: 'Now',
    drawerPeak: 'Peak',
    drawerSaves: 'Saves',
    drawerReserve: 'Reserve',
    drawerGridCharge: 'Grid charge',
    drawerPvSpace: 'Room for PV',
    drawerUnused: 'Not needed',
    drawerHint: 'Click a phase bar to highlight it on the chart',
    pinLanding: 'Landing at',
    pinPvCap: 'Room for PV',
    pinHold: 'Holding for peak',
    legExpensiveImport: 'Peak Grid Import',
    legTariffZones: 'Tariff Zones',
    ttSyncVisible: 'Tooltip: Visible',
    ttSyncAll: 'Tooltip: Full',
    ttSyncTitle: 'Sync tooltip with visible chart elements',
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

/**
 * Pure, deterministic Explainability & Time-Geometry Engine for Smart Storage EMS Chart.
 * Zero DOM/HA dependencies — unit-testable in Node.js.
 */
const SmartStoragePlanAnalyzer = {
  fmtHHMM(dt) {
    if (!dt || !(dt instanceof Date) || isNaN(dt.getTime())) return '--:--';
    return `${dt.getHours().toString().padStart(2, '0')}:${dt.getMinutes().toString().padStart(2, '0')}`;
  },

  fmtDayTime(dt, refDt, lang = 'pl') {
    if (!dt || !(dt instanceof Date) || isNaN(dt.getTime())) return '--:--';
    const hhmm = this.fmtHHMM(dt);
    const base = (refDt instanceof Date && !isNaN(refDt.getTime())) ? refDt : new Date();
    const dRef = new Date(base.getFullYear(), base.getMonth(), base.getDate());
    const dTarget = new Date(dt.getFullYear(), dt.getMonth(), dt.getDate());
    const dayDiff = Math.round((dTarget.getTime() - dRef.getTime()) / 86400000);
    if (dayDiff <= 0) return hhmm;
    if (dayDiff === 1) return lang === 'pl' ? `jutro ${hhmm}` : `tomorrow ${hhmm}`;
    const daysPl = ['nd.', 'pon.', 'wt.', 'śr.', 'czw.', 'pt.', 'sob.'];
    const daysEn = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
    const dayName = lang === 'pl' ? daysPl[dt.getDay()] : daysEn[dt.getDay()];
    return `${dayName} ${hhmm}`;
  },

  computeDtHours(points) {
    if (!points || points.length < 2) return 0.5;
    const diffs = [];
    for (let i = 1; i < points.length; i++) {
      const t0 = points[i - 1]?.time instanceof Date ? points[i - 1].time.getTime() : NaN;
      const t1 = points[i]?.time instanceof Date ? points[i].time.getTime() : NaN;
      if (!isNaN(t0) && !isNaN(t1) && t1 > t0) {
        const hrs = (t1 - t0) / 3600000.0;
        if (hrs >= 0.08 && hrs <= 4.0) diffs.push(hrs);
      }
    }
    if (diffs.length === 0) return 0.5;
    diffs.sort((a, b) => a - b);
    return diffs[Math.floor(diffs.length / 2)];
  },

  classifyPriceZones(points, tariffMode = '') {
    const valid = points
      .map(p => p.buy_price)
      .filter(v => v !== null && v !== undefined && !isNaN(v));
    if (valid.length === 0) {
      return { tariffType: 'flat', minPrice: null, maxPrice: null, spread: 0 };
    }
    const minPrice = Math.min(...valid);
    const maxPrice = Math.max(...valid);
    const spread = maxPrice - minPrice;
    if (spread < 0.05) {
      if (/^G1[23]/i.test(String(tariffMode || ''))) {
        return { tariffType: 'all_cheap', minPrice, maxPrice, spread };
      }
      return { tariffType: 'flat', minPrice, maxPrice, spread };
    }
    return { tariffType: 'variable', minPrice, maxPrice, spread };
  },

  enrichPoints(rawPoints, options = {}) {
    if (!rawPoints || rawPoints.length === 0) {
      return { points: [], dtHours: 0.5, priceStats: { tariffType: 'flat', minPrice: null, maxPrice: null, spread: 0 } };
    }
    const dtHours = this.computeDtHours(rawPoints);
    const dtMs = dtHours * 3600000.0;
    const priceStats = this.classifyPriceZones(rawPoints, options.tariffMode);
    const liveSoc = (typeof options.liveSocPct === 'number' && !isNaN(options.liveSocPct)) ? options.liveSocPct : null;

    const points = rawPoints.map((p, idx) => {
      const startTime = p.time instanceof Date ? p.time : new Date(p.time);
      const endTime = new Date(startTime.getTime() + dtMs);
      const socEnd = Number(p.soc) || 0;
      let socStart = socEnd;
      if (idx > 0) {
        socStart = Number(rawPoints[idx - 1].soc) || 0;
      } else if (liveSoc !== null && Math.abs(socEnd - liveSoc) <= 25) {
        socStart = liveSoc;
      }

      let priceZone = 'flat';
      if (priceStats.tariffType === 'all_cheap' && p.buy_price !== null && p.buy_price !== undefined && !isNaN(p.buy_price)) {
        priceZone = 'cheap';
      } else if (priceStats.tariffType === 'variable' && p.buy_price !== null && p.buy_price !== undefined && !isNaN(p.buy_price)) {
        const norm = (p.buy_price - priceStats.minPrice) / priceStats.spread;
        if (norm <= 0.25) priceZone = 'cheap';
        else if (norm <= 0.65) priceZone = 'mid';
        else priceZone = 'peak';
      }

      const gridImport = Math.max(0, Number(p.grid_import ?? Math.max(0, Number(p.grid) || 0)) || 0);
      const gridExport = Math.max(0, Number(p.grid_export ?? Math.max(0, -(Number(p.grid) || 0))) || 0);
      const expensiveImport = (priceZone === 'peak' && gridImport > 50);

      return {
        ...p,
        time: startTime,
        endTime,
        dtHours,
        soc_start: socStart,
        soc_end: socEnd,
        grid_import: gridImport,
        grid_export: gridExport,
        priceZone,
        expensive_import: expensiveImport,
      };
    });

    return { points, dtHours, priceStats };
  },

  _classifySlot(p) {
    const pBatt = Number(p.p_batt) || 0;
    const gImp = Number(p.grid_import) || 0;
    const gExp = Number(p.grid_export) || 0;
    const minSoc = Number(p.min_soc) || 0;
    const socEnd = Number(p.soc_end ?? p.soc) || 0;

    if (pBatt <= -80) return 'CHARGE';
    if (pBatt >= 80 && gExp >= 80) return 'EXPORT';
    if (pBatt >= 80) return 'DISCHARGE';
    if (gImp >= 80 && p.priceZone === 'peak' && socEnd <= minSoc + 2.5) return 'DEFICIT';
    if (gImp >= 80 && socEnd > minSoc + 2.5) return 'HOLD';
    return 'IDLE';
  },

  _buildPhase(points, startIdx, endIdx, type) {
    let energyKwh = 0;
    let gridImportKwh = 0;
    let pvKwh = 0;
    let priceSum = 0;
    let priceCnt = 0;
    let sellSum = 0;
    let sellCnt = 0;
    let powerSum = 0;
    let peakPowerW = 0;
    let gridImportWsum = 0;
    let peakSlots = 0;
    let chargeFromGridSlots = 0;
    let chargeFromPvSlots = 0;

    for (let i = startIdx; i <= endIdx; i++) {
      const p = points[i];
      const dt = p.dtHours || 0.5;
      const absBatt = Math.abs(p.p_batt || 0);
      energyKwh += (absBatt * dt) / 1000.0;
      gridImportKwh += ((p.grid_import || 0) * dt) / 1000.0;
      gridImportWsum += (p.grid_import || 0);
      if (p.priceZone === 'peak') peakSlots++;
      pvKwh += ((p.pv || 0) * dt) / 1000.0;
      powerSum += absBatt;
      if (absBatt > peakPowerW) peakPowerW = absBatt;
      if (p.buy_price !== null && p.buy_price !== undefined && !isNaN(p.buy_price)) {
        priceSum += p.buy_price;
        priceCnt++;
      }
      if (p.sell_price !== null && p.sell_price !== undefined && !isNaN(p.sell_price)) {
        sellSum += p.sell_price;
        sellCnt++;
      }
      if (type === 'CHARGE') {
        if ((p.grid_import || 0) > 80) chargeFromGridSlots++;
        else if ((p.pv || 0) > 80) chargeFromPvSlots++;
      }
    }

    const slotCount = endIdx - startIdx + 1;
    let chargeSource = null;
    if (type === 'CHARGE') {
      if (chargeFromGridSlots > 0 && chargeFromPvSlots > 0) chargeSource = 'mixed';
      else if (chargeFromGridSlots > 0) chargeSource = 'grid';
      else chargeSource = 'pv';
    }

    return {
      type,
      startIdx,
      endIdx,
      slotCount,
      startTime: points[startIdx].time,
      endTime: points[endIdx].endTime,
      socStart: points[startIdx].soc_start,
      socEnd: points[endIdx].soc_end,
      minSoc: points[startIdx].min_soc,
      energyKwh,
      gridImportKwh,
      pvKwh,
      avgPowerW: powerSum / slotCount,
      peakPowerW,
      avgGridImportW: gridImportWsum / slotCount,
      isPeakZone: peakSlots >= slotCount / 2,
      avgBuyPrice: priceCnt > 0 ? priceSum / priceCnt : null,
      avgSellPrice: sellCnt > 0 ? sellSum / sellCnt : null,
      chargeSource,
      reasonCode: null,
      reasonMeta: {},
    };
  },

  analyzePlan(fullPoints, displayCount, options = {}) {
    const rte = (typeof options.rte === 'number' && options.rte > 0.5 && options.rte <= 1.0) ? options.rte : 0.88;
    const maxChargeW = (typeof options.maxChargePowerW === 'number' && options.maxChargePowerW > 200) ? options.maxChargePowerW : null;

    const empty = {
      kpis: {
        tariffType: 'flat',
        expensiveImportKwh: 0,
        expensiveWindowStart: null,
        expensiveWindowEnd: null,
        totalGridImportKwh: 0,
        minSoc: 0,
        minSocTime: null,
        minSocIdx: -1,
        totalPvKwh: 0,
        pvExportKwh: 0,
      },
      phases: [],
      callouts: [],
      slotPhaseMap: [],
    };
    if (!fullPoints || fullPoints.length === 0) return empty;

    const visCount = Math.min(fullPoints.length, Math.max(1, displayCount || fullPoints.length));
    const displayPoints = fullPoints.slice(0, visCount);
    const priceStats = this.classifyPriceZones(displayPoints, options.tariffMode);

    // 1. Compute Health KPIs on displayed horizon
    let expensiveImportKwh = 0;
    let expensiveWindowStart = null;
    let expensiveWindowEnd = null;
    let totalGridImportKwh = 0;
    let totalPvKwh = 0;
    let pvExportKwh = 0;
    let minSoc = Infinity;
    let minSocTime = null;
    let minSocIdx = -1;

    for (let i = 0; i < displayPoints.length; i++) {
      const p = displayPoints[i];
      const dt = p.dtHours || 0.5;
      totalGridImportKwh += (p.grid_import * dt) / 1000.0;
      totalPvKwh += ((p.pv || 0) * dt) / 1000.0;
      if (p.grid_export > 50 && (p.pv || 0) > 50 && (p.p_batt || 0) <= 50) {
        pvExportKwh += (p.grid_export * dt) / 1000.0;
      }
      if (p.expensive_import) {
        expensiveImportKwh += (p.grid_import * dt) / 1000.0;
        if (!expensiveWindowStart) expensiveWindowStart = p.time;
        expensiveWindowEnd = p.endTime;
      }
      if (p.soc_end < minSoc) {
        minSoc = p.soc_end;
        minSocTime = p.endTime;
        minSocIdx = i;
      }
    }
    if (minSoc === Infinity) minSoc = 0;

    // 2. Classify & Coalesce Phases on displayPoints
    const slotTypes = displayPoints.map(p => this._classifySlot(p));
    let rawGroups = [];
    for (let i = 0; i < slotTypes.length; i++) {
      const tp = slotTypes[i];
      if (rawGroups.length === 0 || rawGroups[rawGroups.length - 1].type !== tp) {
        rawGroups.push({ type: tp, startIdx: i, endIdx: i });
      } else {
        rawGroups[rawGroups.length - 1].endIdx = i;
      }
    }

    // Absorb 1-slot micro-spikes (< 0.15 kWh) sandwiched between identical phases (except DEFICIT)
    if (rawGroups.length >= 3) {
      let changed = true;
      while (changed) {
        changed = false;
        for (let g = 1; g < rawGroups.length - 1; g++) {
          const cur = rawGroups[g];
          const prev = rawGroups[g - 1];
          const next = rawGroups[g + 1];
          if (cur.type !== 'DEFICIT' && cur.startIdx === cur.endIdx && prev.type === next.type) {
            const p = displayPoints[cur.startIdx];
            const kwh = (Math.abs(p.p_batt || 0) * (p.dtHours || 0.5)) / 1000.0;
            if (kwh < 0.15) {
              prev.endIdx = next.endIdx;
              rawGroups.splice(g, 2);
              changed = true;
              break;
            }
          }
        }
      }
    }

    // Merge IDLE slots (battery at 0W with PV~=Load) into adjacent HOLD when SoC is unchanged
    if (rawGroups.length >= 2) {
      let merged = true;
      while (merged) {
        merged = false;
        for (let g = 0; g < rawGroups.length; g++) {
          const cur = rawGroups[g];
          if (cur.type !== 'IDLE') continue;
          const prev = g > 0 ? rawGroups[g - 1] : null;
          const next = g < rawGroups.length - 1 ? rawGroups[g + 1] : null;
          if (prev && prev.type === 'HOLD') {
            prev.endIdx = cur.endIdx;
            rawGroups.splice(g, 1);
            merged = true;
            break;
          }
          if (next && next.type === 'HOLD') {
            next.startIdx = cur.startIdx;
            rawGroups.splice(g, 1);
            merged = true;
            break;
          }
        }
      }
    }

    const phases = rawGroups.map(g => this._buildPhase(displayPoints, g.startIdx, g.endIdx, g.type));

    // 3. Deterministic Reason Engine (looks ahead across fullPoints 48h!)
    const fullTypes = fullPoints.map(p => this._classifySlot(p));
    const fullPriceStats = this.classifyPriceZones(fullPoints, options.tariffMode);

    for (const ph of phases) {
      if (ph.type === 'CHARGE') {
        const isGridCharge = ph.chargeSource === 'grid' || ph.chargeSource === 'mixed';
        if (!isGridCharge && ph.chargeSource === 'pv') {
          ph.reasonCode = 'CHARGE_FROM_PV';
          ph.reasonMeta = { socEnd: ph.socEnd };
        } else if (isGridCharge) {
          // Check 1: Power limit reached (only relevant when stopping below 95%)
          const powerLimited = ph.socEnd < 95.0 && maxChargeW !== null && ph.avgPowerW >= 0.88 * maxChargeW;

          // Look ahead in fullPoints across the current cheap window through the next non-cheap/peak zone
          let maxFuturePvSoc = ph.socEnd;
          let minFutureSocBeforeCheap = ph.socEnd;
          let futureDeficit = false;
          let nextCheapStart = null;
          let hitNextCheap = false;
          let seenNonCheap = false;
          let seenNextGridCharge = false;
          let nextPeakStart = null;
          let nextPeakPrice = null;

          for (let j = ph.endIdx + 1; j < fullPoints.length; j++) {
            const fp = fullPoints[j];
            const ft = fullTypes[j];
            if (fp.priceZone !== 'cheap') {
              seenNonCheap = true;
              if (fp.priceZone === 'peak' && !nextPeakStart) {
                nextPeakStart = fp.time;
                nextPeakPrice = fp.buy_price;
              }
            } else if (seenNonCheap) {
              if (!seenNextGridCharge && !hitNextCheap) {
                hitNextCheap = true;
                nextCheapStart = fp.time;
              }
              break;
            }
            if (ft === 'CHARGE' && fp.grid_import > 80) {
              seenNextGridCharge = true;
              if (seenNonCheap) break;
              continue;
            }
            if (!seenNextGridCharge) {
              if ((fp.pv || 0) > 100 && fp.soc_end > maxFuturePvSoc) {
                maxFuturePvSoc = fp.soc_end;
              }
              if (fp.soc_end < minFutureSocBeforeCheap) {
                minFutureSocBeforeCheap = fp.soc_end;
              }
              if (ft === 'DEFICIT') futureDeficit = true;
            }
          }

          if (ph.socEnd >= 95.0) {
            if (nextPeakStart) {
              ph.reasonCode = 'CHARGE_FULL_FOR_PEAK';
              ph.reasonMeta = {
                socEnd: ph.socEnd,
                peakTime: this.fmtHHMM(nextPeakStart),
                peakDate: nextPeakStart,
                peakPrice: nextPeakPrice,
              };
            } else {
              ph.reasonCode = 'CHARGE_STANDARD';
              ph.reasonMeta = { socEnd: ph.socEnd };
            }
          } else if (powerLimited) {
            ph.reasonCode = 'CHARGE_POWER_LIMIT';
            ph.reasonMeta = { maxChargeW, socEnd: ph.socEnd };
          } else if (maxFuturePvSoc >= 95.0 && maxFuturePvSoc - ph.socEnd >= 8.0) {
            ph.reasonCode = 'CHARGE_FOR_PV';
            ph.reasonMeta = {
              socEnd: ph.socEnd,
              pvTargetSoc: maxFuturePvSoc,
              pvSpacePct: Math.max(0, Math.round(maxFuturePvSoc - ph.socEnd)),
            };
          } else if (hitNextCheap && !futureDeficit && minFutureSocBeforeCheap <= ph.minSoc + 3.5) {
            ph.reasonCode = 'CHARGE_EXACT_FIT';
            ph.reasonMeta = {
              socEnd: ph.socEnd,
              untilTime: this.fmtHHMM(nextCheapStart),
              untilDate: nextCheapStart,
              landingSoc: minFutureSocBeforeCheap,
            };
          } else if (nextPeakStart) {
            ph.reasonCode = 'CHARGE_FOR_PEAK';
            ph.reasonMeta = {
              socEnd: ph.socEnd,
              peakTime: this.fmtHHMM(nextPeakStart),
              peakDate: nextPeakStart,
              peakPrice: nextPeakPrice,
            };
          } else {
            ph.reasonCode = 'CHARGE_STANDARD';
            ph.reasonMeta = { socEnd: ph.socEnd };
          }
        } else {
          ph.reasonCode = 'CHARGE_STANDARD';
          ph.reasonMeta = { socEnd: ph.socEnd };
        }
      } else if (ph.type === 'HOLD') {
        // Look ahead in fullPoints for a higher price peak (scanning past intermediate cheap-zone charges)
        // and check for higher-load discharge within the same peak
        let bestFuturePrice = -1;
        let bestFutureTime = null;
        let inSamePeak = ph.isPeakZone;
        let maxFuturePeakDischargeW = 0;

        for (let j = ph.endIdx + 1; j < fullPoints.length; j++) {
          const fp = fullPoints[j];
          const ft = fullTypes[j];
          if (inSamePeak) {
            if (fp.priceZone !== 'peak' || (ft === 'CHARGE' && fp.grid_import > 80)) {
              inSamePeak = false;
            } else if (ft === 'DISCHARGE') {
              const disW = Math.max(0, Number(fp.p_batt) || 0);
              if (disW > maxFuturePeakDischargeW) maxFuturePeakDischargeW = disW;
            }
          }
          if (ft === 'CHARGE' && fp.grid_import > 80) {
            if (fp.priceZone !== 'cheap' || (ph.avgBuyPrice !== null && bestFuturePrice > ph.avgBuyPrice / rte)) {
              break;
            }
            continue;
          }
          if (fp.buy_price !== null && fp.buy_price !== undefined && !isNaN(fp.buy_price)) {
            if (fp.buy_price > bestFuturePrice) {
              bestFuturePrice = fp.buy_price;
              bestFutureTime = fp.time;
            }
          }
        }
        if (ph.avgBuyPrice !== null && bestFuturePrice > ph.avgBuyPrice / rte) {
          ph.reasonCode = 'HOLD_FOR_PEAK';
          ph.reasonMeta = {
            nowPrice: ph.avgBuyPrice,
            peakPrice: bestFuturePrice,
            peakTime: this.fmtHHMM(bestFutureTime),
            peakDate: bestFutureTime,
            deltaPrice: bestFuturePrice - ph.avgBuyPrice,
          };
        } else if (
          ph.isPeakZone
          && ph.socEnd > ph.minSoc + 3.5
          && maxFuturePeakDischargeW > Math.max(ph.avgGridImportW * 1.15, ph.avgGridImportW + 150)
        ) {
          ph.reasonCode = 'HOLD_PEAK_LOW_LOAD';
          ph.reasonMeta = {
            avgImportW: Math.round(ph.avgGridImportW),
            peakDischargeW: Math.round(maxFuturePeakDischargeW),
            soc: ph.socEnd,
          };
        } else {
          ph.reasonCode = 'HOLD_RESERVE';
          ph.reasonMeta = { soc: ph.socEnd };
        }
      } else if (ph.type === 'DISCHARGE') {
        const minP = fullPriceStats.minPrice;
        const isExpensive = ph.avgBuyPrice !== null && minP !== null && ph.avgBuyPrice > minP + 0.05;
        if (isExpensive) {
          const estSaved = ph.energyKwh * (ph.avgBuyPrice - minP);
          ph.reasonCode = 'DISCHARGE_AVOID_COST';
          ph.reasonMeta = {
            buyPrice: ph.avgBuyPrice,
            estSaved,
          };
        } else {
          // Check if discharging in a cheap/flat zone to make room for upcoming PV surplus
          let maxFuturePvSoc = ph.socEnd;
          const maxLookahead = Math.min(fullPoints.length, ph.endIdx + 25);
          for (let j = ph.endIdx + 1; j < maxLookahead; j++) {
            const fp = fullPoints[j];
            const ft = fullTypes[j];
            if (ft === 'CHARGE' && fp.grid_import > 80) break;
            if ((fp.pv || 0) > 100 && fp.soc_end > maxFuturePvSoc) {
              maxFuturePvSoc = fp.soc_end;
            }
          }
          if (maxFuturePvSoc >= 95.0 && maxFuturePvSoc > ph.socEnd + 5.0) {
            ph.reasonCode = 'DISCHARGE_FOR_PV';
            ph.reasonMeta = {
              buyPrice: ph.avgBuyPrice,
              energyKwh: ph.energyKwh,
              pvTargetSoc: maxFuturePvSoc,
            };
          } else {
            ph.reasonCode = 'DISCHARGE_SELF_USE';
            ph.reasonMeta = {
              buyPrice: ph.avgBuyPrice,
              energyKwh: ph.energyKwh,
            };
          }
        }
      } else if (ph.type === 'EXPORT') {
        ph.reasonCode = 'EXPORT_PROFIT';
        ph.reasonMeta = {
          sellPrice: ph.avgSellPrice,
          basePrice: fullPriceStats.minPrice,
        };
      } else if (ph.type === 'DEFICIT') {
        ph.reasonCode = 'DEFICIT_GRID';
        ph.reasonMeta = {
          deficitKwh: ph.gridImportKwh,
          buyPrice: ph.avgBuyPrice,
        };
      } else {
        ph.reasonCode = 'IDLE';
        ph.reasonMeta = {};
      }
    }

    // 4. Build slotPhaseMap
    const slotPhaseMap = new Array(displayPoints.length).fill(null);
    for (const ph of phases) {
      for (let i = ph.startIdx; i <= ph.endIdx; i++) {
        slotPhaseMap[i] = ph;
      }
    }

    // 5. Select up to 3 high-signal Callout Pins on the SoC curve
    const callouts = [];
    // Pin 1: Exact landing near minSoc right before a cheap zone
    if (minSocIdx >= 0 && displayPoints[minSocIdx]) {
      const pMin = displayPoints[minSocIdx];
      const nextPt = fullPoints[minSocIdx + 1];
      if (pMin.soc_end <= pMin.min_soc + 3.5 && nextPt && nextPt.priceZone === 'cheap') {
        callouts.push({
          type: 'LANDING',
          label: `${pMin.soc_end.toFixed(0)}%`,
          accent: '#f43f5e',
          edgeIdx: minSocIdx + 1,
          soc: pMin.soc_end,
          timeStr: this.fmtHHMM(pMin.endTime),
          phase: slotPhaseMap[minSocIdx],
        });
      }
    }
    // Pin 2: Charge capped for PV
    const pvCapPhase = phases.find(ph => ph.reasonCode === 'CHARGE_FOR_PV');
    if (pvCapPhase) {
      callouts.push({
        type: 'PV_CAP',
        label: 'PV',
        accent: '#facc15',
        edgeIdx: pvCapPhase.endIdx + 1,
        soc: pvCapPhase.socEnd,
        timeStr: this.fmtHHMM(pvCapPhase.endTime),
        phase: pvCapPhase,
      });
    }
    // Pin 3: Longest HOLD_FOR_PEAK phase
    const holdPhases = phases.filter(ph => ph.reasonCode === 'HOLD_FOR_PEAK');
    if (holdPhases.length > 0) {
      holdPhases.sort((a, b) => b.slotCount - a.slotCount);
      const topHold = holdPhases[0];
      const midEdge = Math.round((topHold.startIdx + topHold.endIdx + 1) / 2);
      callouts.push({
        type: 'HOLD_PEAK',
        label: 'HOLD',
        accent: '#a855f7',
        edgeIdx: midEdge,
        soc: topHold.socEnd,
        timeStr: topHold.reasonMeta.peakTime,
        phase: topHold,
      });
    }

    return {
      kpis: {
        tariffType: priceStats.tariffType,
        expensiveImportKwh,
        expensiveWindowStart,
        expensiveWindowEnd,
        totalGridImportKwh,
        minSoc,
        minSocTime,
        minSocIdx,
        totalPvKwh,
        pvExportKwh,
      },
      phases,
      callouts: callouts.slice(0, 3),
      slotPhaseMap,
    };
  },
};

const _BaseHTMLElement = (typeof HTMLElement !== 'undefined') ? HTMLElement : class {};

class SmartStorageChartCard extends _BaseHTMLElement {
  _lang() {
    const raw = (this._hass?.locale?.language || this._hass?.language || 'en').toLowerCase();
    return raw.startsWith('pl') ? 'pl' : 'en';
  }

  _t() {
    return CHART_I18N[this._lang()];
  }

  _currency() {
    return this._hass?.config?.currency || (this._lang() === 'pl' ? 'zł' : 'PLN');
  }

  set hass(hass) {
    this._hass = hass;
    const t = this._t();
    if (!this.content) {
      this.style.overflowAnchor = 'none';
      this._card = document.createElement('ha-card');
      this._card.style.background = 'linear-gradient(160deg, #0b1222 0%, #111c33 55%, #0f172a 100%)';
      this._card.style.border = '1px solid rgba(56, 189, 248, 0.24)';
      this._card.style.borderRadius = '18px';
      this._card.style.color = '#f1f5f9';
      this._card.style.boxShadow = '0 10px 32px rgba(2, 6, 23, 0.55), inset 0 1px 0 rgba(56, 189, 248, 0.12)';
      this._card.style.overflow = 'hidden';
      this._card.style.overflowAnchor = 'none';
      this.content = document.createElement('div');
      this.content.style.padding = '16px';
      this.content.style.position = 'relative';
      this.content.style.overflowAnchor = 'none';
      this._card.appendChild(this.content);
      this.appendChild(this._card);
      this._lastRenderedLang = this._lang();
      this._initCanvas();
      this.render(true);
      return;
    } else if (this._lastRenderedLang !== this._lang()) {
      this._lastRenderedLang = this._lang();
      this._initCanvas();
      this.render(true);
      return;
    }
    this.render(false);
  }

  _resolveStatusEntity() {
    if (this.config && this.config.status) {
      return this.config.status;
    }
    const s = this._hass?.states;
    if (!s) return null;
    if (s['sensor.smart_storage_ems_status']) {
      return 'sensor.smart_storage_ems_status';
    }
    for (const [id, st] of Object.entries(s)) {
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

  _resolveSiblingSensor(statusId, configKey, slugs) {
    if (this.config && this.config[configKey]) {
      return this.config[configKey];
    }
    const s = this._hass?.states;
    if (!s) return null;
    const candidates = [];
    const match = typeof statusId === 'string'
      ? statusId.match(/^sensor\.(.+)_status(_\d+)?$/)
      : null;
    if (match) {
      const prefix = match[1];
      const numSuffix = match[2] || '';
      if (numSuffix) {
        for (const slug of slugs) candidates.push(`sensor.${prefix}_${slug}${numSuffix}`);
      }
      for (const slug of slugs) candidates.push(`sensor.${prefix}_${slug}`);
    }
    for (const slug of slugs) candidates.push(`sensor.smart_storage_ems_${slug}`);
    for (const id of [...new Set(candidates)]) {
      if (s[id]) return id;
    }
    return null;
  }

  _computeDataSignature() {
    if (!this._hass) return '';
    const s = this._hass.states;
    const statusId = this._resolveStatusEntity();
    const minSocId = this._resolveSiblingSensor(statusId, 'dynamic_min_soc', ['dynamiczny_min_soc', 'dynamic_min_soc']);
    const keys = [
      'sensor.p_batt_forecast',
      'sensor.soc_batt_forecast',
      'sensor.p_pv_forecast',
      'sensor.p_load_forecast',
      'sensor.p_grid_forecast',
      minSocId,
      statusId,
    ].filter(Boolean);
    let sig = `${this._zoomToday ? 1 : 0}|${this._viewTab || ''}|`;
    for (let i = 0; i < keys.length; i++) {
      const ent = s[keys[i]];
      if (ent) sig += `${i}:${ent.last_updated || ent.state}|`;
    }
    const statusEnt = statusId ? s[statusId] : null;
    const socEntityId = statusEnt?.attributes?.configured_entities?.battery_soc || statusEnt?.attributes?.sensors?.battery_soc;
    if (socEntityId && s[socEntityId]) {
      const roundedSoc = Math.round(parseFloat(s[socEntityId].state) || 0);
      sig += `soc:${roundedSoc}|`;
    }
    if (this._canvas) {
      sig += `w:${Math.round(this._canvas.getBoundingClientRect().width)}`;
    }
    return sig;
  }

  setConfig(config) {
    this.config = config || {};
    this._horizonHours = this.config.horizon_hours || 48;
    this._viewTab = this.config.default_view || 'all'; // 'battery', 'solar', 'prices', 'all'
    this._zoomToday = false; // default false (full 48h horizon)
    this._syncTooltip = this.config.sync_tooltip !== false;
    this._applyTabVisibility(this._viewTab);
  }

  _applyTabVisibility(tab) {
    this._viewTab = tab;
    const allowZones = this.config?.show_tariff_zones !== false;
    const allowExpensive = this.config?.show_expensive_import !== false;
    if (tab === 'battery') {
      this._visibleSeries = {
        charging: true,
        self_use: true,
        export: false,
        grid_import: false,
        pv: false,
        load: false,
        soc: true,
        min_soc: true,
        tariff: false,
        rce: false,
        tariff_zones: allowZones,
        expensive_import: allowExpensive,
      };
    } else if (tab === 'solar') {
      this._visibleSeries = {
        charging: false,
        self_use: false,
        export: true,
        grid_import: true,
        pv: true,
        load: true,
        soc: false,
        min_soc: false,
        tariff: false,
        rce: false,
        tariff_zones: false,
        expensive_import: false,
      };
    } else if (tab === 'prices') {
      this._visibleSeries = {
        charging: true,
        self_use: false,
        export: false,
        grid_import: false,
        pv: false,
        load: false,
        soc: true,
        min_soc: false,
        tariff: true,
        rce: true,
        tariff_zones: allowZones,
        expensive_import: allowExpensive,
      };
    } else {
      // 'all'
      this._visibleSeries = {
        charging: true,
        self_use: true,
        export: true,
        grid_import: true,
        pv: true,
        load: true,
        soc: true,
        min_soc: true,
        tariff: true,
        rce: true,
        tariff_zones: allowZones,
        expensive_import: allowExpensive,
      };
    }
    if (Array.isArray(this.config?.hidden_series)) {
      this.config.hidden_series.forEach((k) => {
        if (k in this._visibleSeries) this._visibleSeries[k] = false;
      });
    }
  }

  getCardSize() {
    return 6;
  }

  getGridOptions() {
    return {
      columns: 'full',
    };
  }

  _initCanvas() {
    const t = this._t();
    const curr = this._currency();
    this.content.innerHTML = `
      <style>
        .chart-wrapper {
          display: flex;
          flex-direction: column;
          gap: 12px;
          font-family: inherit;
          color: #f1f5f9;
          user-select: none;
          container-type: inline-size;
          overflow-anchor: none;
        }
        /* Visual 24h Timeline Bar */
        .timeline-section {
          background: rgba(30, 41, 59, 0.55);
          border: 1px solid rgba(148, 163, 184, 0.14);
          border-radius: 12px;
          padding: 10px 12px;
        }
        .timeline-header {
          display: flex;
          justify-content: space-between;
          align-items: center;
          font-size: 0.76rem;
          font-weight: 600;
          color: #94a3b8;
          margin-bottom: 6px;
        }
        .timeline-bar {
          display: flex;
          height: 28px;
          border-radius: 8px;
          overflow: hidden;
          background: #1e293b;
          width: 100%;
          border: 1px solid rgba(148, 163, 184, 0.16);
          gap: 1px;
        }
        .timeline-phase {
          height: 100%;
          display: flex;
          align-items: center;
          justify-content: center;
          font-size: 0.68rem;
          font-weight: 700;
          color: rgba(255, 255, 255, 0.94);
          text-shadow: 0 1px 2px rgba(0, 0, 0, 0.45);
          overflow: hidden;
          white-space: nowrap;
          padding: 0 4px;
          box-sizing: border-box;
          transition: filter 0.15s ease, box-shadow 0.15s ease;
          cursor: pointer;
          position: relative;
        }
        .timeline-phase:hover {
          filter: brightness(1.18);
        }
        .timeline-phase.selected {
          box-shadow: inset 0 0 0 2px #f8fafc;
          filter: brightness(1.15);
        }
        .phase-reason-drawer {
          margin-top: 8px;
          padding: 8px 10px;
          border-radius: 8px;
          background: rgba(15, 23, 42, 0.65);
          border: 1px solid rgba(148, 163, 184, 0.16);
          font-size: 0.74rem;
          color: #e2e8f0;
          display: flex;
          flex-direction: column;
          gap: 6px;
        }
        .reason-top {
          display: flex;
          justify-content: space-between;
          align-items: center;
          gap: 8px;
          flex-wrap: wrap;
        }
        .reason-title {
          font-weight: 700;
          color: #f8fafc;
          display: flex;
          align-items: center;
          gap: 6px;
          flex-wrap: wrap;
        }
        .reason-badge {
          font-size: 0.68rem;
          font-weight: 600;
          padding: 3px 8px;
          border-radius: 10px;
          background: rgba(56, 189, 248, 0.16);
          color: #7dd3fc;
          white-space: normal;
          line-height: 1.35;
          max-width: 100%;
          box-sizing: border-box;
          overflow-wrap: anywhere;
        }
        .reason-badge.good { background: rgba(34, 197, 94, 0.16); color: #86efac; }
        .reason-badge.warn { background: rgba(244, 63, 94, 0.20); color: #fda4af; }
        .reason-badge.amber { background: rgba(245, 158, 11, 0.18); color: #fcd34d; }
        /* Battery capacity split bar for CHARGE reasons */
        .cap-bar {
          display: flex;
          height: 14px;
          border-radius: 6px;
          overflow: hidden;
          background: rgba(51, 65, 85, 0.7);
          border: 1px solid rgba(148, 163, 184, 0.18);
          width: 100%;
        }
        .cap-seg {
          height: 100%;
          display: flex;
          align-items: center;
          justify-content: center;
          font-size: 0.62rem;
          font-weight: 700;
          color: #fff;
          overflow: hidden;
          white-space: nowrap;
        }
        .cap-legend {
          display: flex;
          gap: 10px;
          flex-wrap: wrap;
          font-size: 0.66rem;
          color: #94a3b8;
        }
        /* Compact price comparison strip for HOLD_FOR_PEAK */
        .price-cmp {
          display: flex;
          align-items: center;
          justify-content: space-between;
          flex-wrap: wrap;
          gap: 6px 14px;
          padding-top: 6px;
          border-top: 1px solid rgba(148, 163, 184, 0.12);
          font-size: 0.72rem;
          font-variant-numeric: tabular-nums;
        }
        .price-cmp-flow {
          display: inline-flex;
          align-items: center;
          flex-wrap: wrap;
          gap: 6px;
        }
        .price-cmp-lbl { color: #94a3b8; }
        .price-cmp-val { font-weight: 600; color: #e2e8f0; }
        .price-cmp-arrow { color: #64748b; }
        .price-cmp-peak { font-weight: 700; color: #fda4af; }
        .price-cmp-save { font-weight: 600; color: #86efac; white-space: nowrap; }
        .chart-wrapper.is-light .price-cmp-lbl { color: #64748b; }
        .chart-wrapper.is-light .price-cmp-val { color: #0f172a; }
        .chart-wrapper.is-light .price-cmp-peak { color: #dc2626; }
        .chart-wrapper.is-light .price-cmp-save { color: #16a34a; }
        /* Health Pills Row above Chart */
        .health-pills-row {
          display: flex;
          gap: 6px;
          flex-wrap: wrap;
          align-items: center;
        }
        .health-pill {
          display: inline-flex;
          align-items: center;
          gap: 6px;
          font-size: 0.71rem;
          font-weight: 600;
          padding: 4px 10px;
          border-radius: 999px;
          border: 1px solid rgba(148, 163, 184, 0.2);
          background: rgba(30, 41, 59, 0.7);
          color: #e2e8f0;
          font-variant-numeric: tabular-nums;
        }
        .pill-dot {
          width: 6px;
          height: 6px;
          border-radius: 50%;
          background: currentColor;
          flex-shrink: 0;
        }
        .health-pill.ok {
          border-color: rgba(34, 197, 94, 0.38);
          background: rgba(34, 197, 94, 0.12);
          color: #86efac;
        }
        .health-pill.warn {
          border-color: rgba(244, 63, 94, 0.48);
          background: rgba(244, 63, 94, 0.16);
          color: #fda4af;
        }
        .health-pill.info {
          border-color: rgba(56, 189, 248, 0.35);
          background: rgba(56, 189, 248, 0.11);
          color: #bae6fd;
        }
        .health-pill.solar {
          border-color: rgba(250, 204, 21, 0.35);
          background: rgba(250, 204, 21, 0.11);
          color: #fef08a;
        }
        .timeline-ticks {
          display: flex;
          justify-content: space-between;
          font-size: 0.65rem;
          color: var(--secondary-text-color, #888);
          margin-top: 4px;
          padding: 0 2px;
        }
        .timeline-legend {
          display: flex;
          gap: 6px 12px;
          justify-content: center;
          font-size: 0.69rem;
          color: #94a3b8;
          margin-top: 6px;
          flex-wrap: wrap;
        }
        .timeline-badge {
          display: flex;
          align-items: center;
          gap: 4px;
        }
        .dot {
          width: 8px;
          height: 8px;
          border-radius: 50%;
          display: inline-block;
        }

        /* KPI Cards */
        .kpi-row {
          display: grid;
          grid-template-columns: repeat(4, minmax(0, 1fr));
          gap: 8px;
        }
        @container (max-width: 440px) {
          .kpi-row {
            grid-template-columns: repeat(2, minmax(0, 1fr));
          }
        }
        .kpi-card {
          background: rgba(30, 41, 59, 0.55);
          border: 1px solid rgba(148, 163, 184, 0.14);
          border-radius: 12px;
          padding: 9px 6px;
          text-align: center;
          min-width: 0;
          box-sizing: border-box;
          cursor: pointer;
          transition: background 0.15s ease, border-color 0.15s ease;
        }
        .kpi-card:hover {
          background: rgba(30, 41, 59, 0.8);
          border-color: rgba(56, 189, 248, 0.45);
        }
        .kpi-label {
          font-size: 0.68rem;
          color: #94a3b8;
          font-weight: 500;
          margin-bottom: 3px;
          white-space: nowrap;
          overflow: hidden;
          text-overflow: ellipsis;
        }
        .kpi-val {
          font-size: 1.05rem;
          font-weight: 700;
          color: #f8fafc;
          font-variant-numeric: tabular-nums;
          white-space: nowrap;
          overflow: hidden;
          text-overflow: ellipsis;
        }

        /* View Tabs & Zoom */
        .tabs-row {
          display: flex;
          justify-content: space-between;
          align-items: center;
          border-bottom: 1px solid rgba(148, 163, 184, 0.14);
          padding-bottom: 8px;
          gap: 8px;
          flex-wrap: wrap;
        }
        .tab-pills {
          display: flex;
          gap: 6px;
          flex-wrap: wrap;
        }
        .right-controls {
          display: flex;
          align-items: center;
          flex-wrap: wrap;
          gap: 8px;
        }
        .zoom-btn {
          background: rgba(30, 41, 59, 0.7);
          border: 1px solid rgba(148, 163, 184, 0.22);
          border-radius: 999px;
          padding: 5px 11px;
          min-height: 30px;
          font-size: 0.72rem;
          font-weight: 700;
          cursor: pointer;
          color: #e2e8f0;
          transition: all 0.2s ease;
        }
        .zoom-btn:hover {
          border-color: rgba(56, 189, 248, 0.5);
        }
        .zoom-btn.active {
          background: linear-gradient(135deg, #38bdf8 0%, #0ea5e9 100%);
          color: #0b1120;
          border-color: #38bdf8;
        }
        .tab-btn {
          background: rgba(30, 41, 59, 0.7);
          border: 1px solid rgba(148, 163, 184, 0.2);
          border-radius: 999px;
          padding: 5px 11px;
          min-height: 30px;
          font-size: 0.72rem;
          font-weight: 600;
          cursor: pointer;
          color: #cbd5e1;
          transition: all 0.2s ease;
        }
        .tab-btn:hover {
          border-color: rgba(56, 189, 248, 0.45);
          background: rgba(30, 41, 59, 0.95);
        }
        .tab-btn.active {
          background: linear-gradient(135deg, #38bdf8 0%, #0ea5e9 100%);
          color: #0b1120;
          border-color: #38bdf8;
          box-shadow: 0 0 14px rgba(56, 189, 248, 0.35);
        }
        .sub-info {
          font-size: 0.72rem;
          font-weight: 600;
          color: #94a3b8;
        }

        /* Canvas Box */
        .canvas-container {
          position: relative;
          width: 100%;
          height: 320px;
          background: rgba(11, 18, 34, 0.72);
          border-radius: 14px;
          border: 1px solid rgba(148, 163, 184, 0.16);
          overflow: hidden;
        }
        canvas {
          width: 100%;
          height: 100%;
          display: block;
        }
        .chart-legend {
          display: flex;
          flex-wrap: wrap;
          gap: 10px;
          font-size: 0.72rem;
          justify-content: center;
          color: var(--secondary-text-color, #666);
          margin-top: 2px;
        }
        .legend-item {
          display: flex;
          align-items: center;
          gap: 5px;
          cursor: pointer;
          padding: 2px 7px;
          border-radius: 10px;
          border: 1px solid transparent;
          transition: opacity 0.15s ease, background-color 0.15s ease;
        }
        .legend-item:hover {
          background: rgba(128, 128, 128, 0.1);
        }
        .legend-item.disabled {
          opacity: 0.35;
          text-decoration: line-through;
        }
        .legend-box {
          width: 10px;
          height: 10px;
          border-radius: 2px;
          display: inline-block;
        }
        .legend-line {
          width: 14px;
          height: 2.5px;
          border-radius: 1px;
          display: inline-block;
        }
        .legend-dash {
          width: 14px;
          height: 0;
          border-top: 2px dashed #888;
          display: inline-block;
        }
        .tooltip-box {
          position: absolute;
          display: none;
          pointer-events: none;
          background: rgba(15, 23, 42, 0.94);
          color: #f1f5f9;
          padding: 8px 10px;
          border-radius: 10px;
          font-size: 0.70rem;
          line-height: 1.35;
          z-index: 10;
          box-shadow: 0 6px 18px rgba(0, 0, 0, 0.45);
          border: 1px solid rgba(148, 163, 184, 0.25);
          backdrop-filter: blur(6px);
          box-sizing: border-box;
          font-variant-numeric: tabular-nums;
        }
        .tt-head {
          display: flex;
          justify-content: space-between;
          align-items: baseline;
          gap: 10px;
          font-weight: 700;
          border-bottom: 1px solid rgba(148, 163, 184, 0.2);
          padding-bottom: 4px;
          margin-bottom: 5px;
          white-space: nowrap;
        }
        .tt-soc {
          color: #38bdf8;
          font-weight: 700;
        }
        .tt-grid {
          display: grid;
          grid-template-columns: repeat(2, minmax(0, 1fr));
          gap: 3px 10px;
        }
        .tt-row {
          display: flex;
          justify-content: space-between;
          gap: 6px;
          white-space: nowrap;
          overflow: hidden;
          text-overflow: ellipsis;
        }
        .tt-k {
          color: #94a3b8;
        }
        .tt-v {
          color: #f8fafc;
          font-weight: 600;
        }
        .tt-reason {
          margin-top: 5px;
          padding-top: 4px;
          border-top: 1px solid rgba(148, 163, 184, 0.16);
          color: #7dd3fc;
          font-size: 0.67rem;
          white-space: normal;
        }
        /* === CHART TOP BAR (consistent across all 4 cards) === */
        .chart-top-bar {
          display: flex; align-items: center; justify-content: space-between; gap: 10px;
          margin-bottom: 12px;
        }
        .chart-brand { display: flex; align-items: center; gap: 10px; min-width: 0; }
        .chart-logo {
          width: 32px; height: 32px; border-radius: 10px; flex-shrink: 0;
          display: flex; align-items: center; justify-content: center;
          background: linear-gradient(135deg, #0ea5e9 0%, #22c55e 100%);
          box-shadow: 0 4px 12px rgba(14, 165, 233, 0.3);
        }
        .chart-title {
          font-size: 1.04rem; font-weight: 700; letter-spacing: -0.01em;
          line-height: 1.2; color: inherit;
        }
      </style>

      <div class="chart-wrapper">
        <div class="chart-top-bar">
          <div class="chart-brand">
            <div class="chart-logo">
              <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="#ffffff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
                <polyline points="3 17 9 11 13 15 21 7"/>
                <polyline points="14 7 21 7 21 14"/>
              </svg>
            </div>
            <span class="chart-title">${escapeHtml(this.config?.title || t.defaultTitle)}</span>
          </div>
        </div>
        <!-- 4 KPI Metrics -->
        <div class="kpi-row">
          <div class="kpi-card">
            <div class="kpi-label">${t.kpiCharge}</div>
            <div class="kpi-val" id="kpiCharge" style="color: #22c55e;">-- kWh</div>
          </div>
          <div class="kpi-card">
            <div class="kpi-label">${t.kpiDischarge}</div>
            <div class="kpi-val" id="kpiDischarge" style="color: #38bdf8;">-- kWh</div>
          </div>
          <div class="kpi-card">
            <div class="kpi-label">${t.kpiSolar}</div>
            <div class="kpi-val" id="kpiSolar" style="color: #f57f17;">-- kWh</div>
          </div>
          <div class="kpi-card">
            <div class="kpi-label">${t.kpiMinSoc}</div>
            <div class="kpi-val" id="kpiMinSoc" style="color: #d32f2f;">-- %</div>
          </div>
        </div>

        <!-- Tab Selection (Clean Views) & Zoom 24h -->
        <div class="tabs-row">
          <div class="tab-pills">
            <button class="tab-btn${this._viewTab === 'battery' ? ' active' : ''}" data-tab="battery">${t.tabBattery}</button>
            <button class="tab-btn${this._viewTab === 'solar' ? ' active' : ''}" data-tab="solar">${t.tabSolar}</button>
            <button class="tab-btn${this._viewTab === 'prices' ? ' active' : ''}" data-tab="prices">${t.tabPrices}</button>
            <button class="tab-btn${this._viewTab === 'all' ? ' active' : ''}" data-tab="all">${t.tabAll}</button>
          </div>
          <div class="right-controls">
            <button class="zoom-btn${this._syncTooltip ? ' active' : ''}" id="tooltipSyncBtn" title="${escapeHtml(t.ttSyncTitle)}">${this._syncTooltip ? t.ttSyncVisible : t.ttSyncAll}</button>
            <button class="zoom-btn" id="zoomToggleBtn" title="Przełącz widok 24h / 48h">${this._zoomToday ? t.zoomToday : t.zoom48}</button>
            <div class="sub-info" id="chartHeaderSubtitle">
              ${t.horizonPrefix}
            </div>
          </div>
        </div>

        <!-- Health Pills (At-a-Glance Plan Verification) -->
        <div class="health-pills-row" id="healthPillsRow"></div>

        <!-- Canvas -->
        <div class="canvas-container" id="canvasBox">
          <canvas id="emsChartCanvas"></canvas>
          <div id="chartCrosshair" style="display: none; position: absolute; width: 1px; background: rgba(226, 232, 240, 0.55); pointer-events: none; z-index: 5;"></div>
          <div class="tooltip-box" id="chartTooltip"></div>
        </div>

        <!-- Storyboard Timeline directly docked under Chart X-axis -->
        <div class="timeline-section" id="timelineBox" style="margin-top: -4px;">
          <div class="timeline-header">
            <span id="timelineTitle">${t.timelineTitle}</span>
            <span id="timelineNow" style="font-size: 0.72rem; color: #94a3b8;"></span>
          </div>
          <div class="timeline-bar" id="timelineBar"></div>
          <div class="timeline-ticks" id="timelineTicks"></div>
          <div class="phase-reason-drawer" id="phaseReasonDrawer" style="display: none;"></div>
          <div class="timeline-legend">
            <span class="timeline-badge"><span class="dot" style="background: #22c55e;"></span> ${t.tlCharge}</span>
            <span class="timeline-badge"><span class="dot" style="background: #38bdf8;"></span> ${t.tlSelfUse}</span>
            <span class="timeline-badge"><span class="dot" style="background: #ff9800;"></span> ${t.tlExport}</span>
            <span class="timeline-badge"><span class="dot" style="background: #a855f7;"></span> ${t.phaseHold}</span>
            <span class="timeline-badge"><span class="dot" style="background: #f43f5e;"></span> ${t.phaseDeficit}</span>
          </div>
        </div>

        <!-- Interactive Legend -->
        <div class="chart-legend" id="chartLegendContainer">
          <div class="legend-item" data-series="charging"><div class="legend-box" style="background: #22c55e;"></div> ${t.legCharging}</div>
          <div class="legend-item" data-series="self_use"><div class="legend-box" style="background: #38bdf8;"></div> ${t.legSelfUse}</div>
          <div class="legend-item" data-series="export"><div class="legend-box" style="background: #ff9800;"></div> ${t.legExport}</div>
          <div class="legend-item" data-series="grid_import"><div class="legend-line" style="background: #ff5722;"></div> ${t.legImport}</div>
          <div class="legend-item" data-series="pv"><div class="legend-line" style="background: #fbc02d;"></div> ${t.legPv}</div>
          <div class="legend-item" data-series="load"><div class="legend-dash" style="border-top-color: #90a4ae;"></div> ${t.legLoad}</div>
          <div class="legend-item" data-series="soc"><div class="legend-line" style="background: #38bdf8;"></div> ${t.legSoc}</div>
          <div class="legend-item" data-series="min_soc"><div class="legend-dash" style="border-top-color: #d32f2f;"></div> ${t.legMinSoc}</div>
          <div class="legend-item" data-series="tariff"><div class="legend-line" style="background: #ab47bc;"></div> ${escapeHtml(t.legTariff)} (${escapeHtml(curr)}/kWh)</div>
          <div class="legend-item" data-series="rce"><div class="legend-line" style="background: #00bcd4;"></div> ${t.legRce} (${curr}/kWh)</div>
          <div class="legend-item" data-series="tariff_zones"><div class="legend-box" style="background: rgba(34, 197, 94, 0.35); border: 1px solid rgba(34, 197, 94, 0.7);"></div> ${escapeHtml(t.legTariffZones)}</div>
          <div class="legend-item" data-series="expensive_import"><div class="legend-box" style="background: #f43f5e;"></div> ${escapeHtml(t.legExpensiveImport)}</div>
        </div>
        <div id="emsVersionFooter" style="text-align: right; font-size: 0.68rem; color: rgba(148, 163, 184, 0.48); margin-top: 6px; letter-spacing: 0.02em;"></div>
      </div>
    `;

    this._canvas = this.content.querySelector('#emsChartCanvas');
    this._tooltip = this.content.querySelector('#chartTooltip');
    this._crosshair = this.content.querySelector('#chartCrosshair');
    this._canvasBox = this.content.querySelector('#canvasBox');

    const syncLegendUI = () => {
      this.content.querySelectorAll('.legend-item').forEach(item => {
        const key = item.getAttribute('data-series');
        if (key) {
          const isVisible = !!this._visibleSeries[key];
          item.classList.toggle('disabled', !isVisible);
          // Always display all legend items so the user can easily toggle/add any curve to any view
          item.style.display = 'flex';
        }
      });
    };

    // Tab buttons handler
    this.content.querySelectorAll('.tab-btn').forEach(btn => {
      btn.onclick = (e) => {
        this.content.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
        e.target.classList.add('active');
        const tab = e.target.getAttribute('data-tab');
        this._applyTabVisibility(tab);
        syncLegendUI();
        this.render(true);
      };
    });

    // Zoom button handler
    const zoomBtn = this.content.querySelector('#zoomToggleBtn');
    if (zoomBtn) {
      zoomBtn.onclick = () => {
        this._zoomToday = !this._zoomToday;
        zoomBtn.textContent = this._zoomToday ? t.zoomToday : t.zoom48;
        this.render(true);
      };
    }

    // Tooltip correlation toggle handler
    const ttSyncBtn = this.content.querySelector('#tooltipSyncBtn');
    if (ttSyncBtn) {
      ttSyncBtn.onclick = () => {
        this._syncTooltip = !this._syncTooltip;
        ttSyncBtn.classList.toggle('active', this._syncTooltip);
        ttSyncBtn.textContent = this._syncTooltip ? t.ttSyncVisible : t.ttSyncAll;
      };
    }

    // Individual legend toggle handler
    this.content.querySelectorAll('.legend-item').forEach(item => {
      item.onclick = () => {
        const key = item.getAttribute('data-series');
        if (!key) return;
        this._visibleSeries[key] = !this._visibleSeries[key];
        syncLegendUI();
        this.render(true);
      };
    });

    // Pointer interactions
    const hidePointer = () => {
      this._tooltip.style.display = 'none';
      if (this._crosshair) this._crosshair.style.display = 'none';
    };
    const handleTouch = (e) => {
      if (!e.touches || !e.touches[0]) return;
      const rect = this._canvas.getBoundingClientRect();
      const touch = e.touches[0];
      this._handlePointer(touch.clientX - rect.left, touch.clientY - rect.top);
    };
    this._canvas.onmousemove = (e) => this._handlePointer(e.offsetX, e.offsetY);
    this._canvas.onmouseleave = hidePointer;
    this._canvas.ontouchstart = handleTouch;
    this._canvas.ontouchmove = handleTouch;
    this._canvas.ontouchend = hidePointer;
    this._canvas.ontouchcancel = hidePointer;

    const bindKpiClick = (valId, candidates) => {
      const cardEl = this.content.querySelector(`#${valId}`)?.closest('.kpi-card');
      if (!cardEl) return;
      cardEl.onclick = () => {
        const states = this._hass?.states || {};
        const target = candidates.find((id) => id && states[id]);
        if (target) this._fireMoreInfo(target);
      };
    };
    bindKpiClick('kpiCharge', ['sensor.p_batt_forecast_next', 'sensor.p_batt_forecast']);
    bindKpiClick('kpiDischarge', ['sensor.soc_batt_forecast_next', 'sensor.soc_batt_forecast']);
    bindKpiClick('kpiSolar', ['sensor.p_pv_forecast_next', 'sensor.smart_storage_ems_solarsonar_48h_prognoza_pv', 'sensor.p_pv_forecast']);
    bindKpiClick('kpiMinSoc', [
      'sensor.smart_storage_ems_dynamiczny_min_soc_2',
      'sensor.smart_storage_ems_next_dynamiczny_min_soc',
      'sensor.smart_storage_ems_dynamiczny_min_soc',
    ]);

    syncLegendUI();
  }

  _fireMoreInfo(entityId) {
    if (!entityId) return;
    this.dispatchEvent(new CustomEvent('hass-more-info', {
      bubbles: true,
      composed: true,
      detail: { entityId },
    }));
  }

  _extractData() {
    const battForecastEntity = this._hass.states['sensor.p_batt_forecast'];
    const socForecastEntity = this._hass.states['sensor.soc_batt_forecast'];
    const pvForecastEntity = this._hass.states['sensor.p_pv_forecast'];
    const loadForecastEntity = this._hass.states['sensor.p_load_forecast'];
    const gridForecastEntity = this._hass.states['sensor.p_grid_forecast'];
    const statusId = this._resolveStatusEntity();
    const minSocId = this._resolveSiblingSensor(statusId, 'dynamic_min_soc', ['dynamiczny_min_soc', 'dynamic_min_soc']);
    const minSocEntity = minSocId ? this._hass.states[minSocId] : null;
    const statusEntity = statusId ? this._hass.states[statusId] : null;

    const battList = battForecastEntity?.attributes?.forecasts || battForecastEntity?.attributes?.battery_scheduled_power || [];
    const socList = socForecastEntity?.attributes?.forecasts || socForecastEntity?.attributes?.battery_scheduled_soc || [];
    const pvList = pvForecastEntity?.attributes?.forecasts || [];
    const loadList = loadForecastEntity?.attributes?.forecasts || [];
    const gridList = gridForecastEntity?.attributes?.forecasts || [];

    const buyPrices = statusEntity?.attributes?.buy_prices || [];
    const sellPrices = statusEntity?.attributes?.sell_prices || [];
    const currentSellPrice = statusEntity?.attributes?.current_sell_price;
    const sellPriceMode = statusEntity?.attributes?.sell_price_mode || 'pse_rce';
    const tariffMode = (statusEntity?.attributes?.tariff_mode || 'g13').toUpperCase();
    const pricesStartIso = statusEntity?.attributes?.buy_prices_start_time;
    const sellPricesStartIso = statusEntity?.attributes?.sell_prices_start_time || pricesStartIso;

    const dynamicMinSoc = minSocEntity ? parseFloat(minSocEntity.state) || 15 : 15;

    const hasData = (battList.length > 0 || socList.length > 0);
    const stepsCount = hasData ? Math.max(battList.length, socList.length) : 0;
    const dataPoints = [];

    const now = new Date();
    const startMinutes = now.getMinutes() >= 30 ? 30 : 0;
    const baseTime = new Date(now.getFullYear(), now.getMonth(), now.getDate(), now.getHours(), startMinutes);
    const pricesBaseMs = pricesStartIso ? new Date(pricesStartIso).getTime() : baseTime.getTime();
    const sellPricesBaseMs = sellPricesStartIso ? new Date(sellPricesStartIso).getTime() : baseTime.getTime();

    for (let i = 0; i < stepsCount; i++) {
      const bItem = battList[i] || {};
      const sItem = socList[i] || {};
      const pItem = pvList[i] || {};
      const lItem = loadList[i] || {};
      const gItem = gridList[i] || {};

      let pointTime;
      const rawDate = bItem.date || sItem.date || pItem.date;
      if (rawDate) {
        pointTime = new Date(rawDate);
      } else {
        pointTime = new Date(baseTime.getTime() + i * 30 * 60000);
      }

      // Align tariff price by timestamp offset
      let buyPrice = null;
      if (buyPrices.length > 0) {
        const priceIdx = Math.round((pointTime.getTime() - pricesBaseMs) / (30 * 60000));
        if (priceIdx >= 0 && priceIdx < buyPrices.length) {
          buyPrice = parseFloat(buyPrices[priceIdx]);
        } else if (i < buyPrices.length) {
          buyPrice = parseFloat(buyPrices[i]);
        }
      }

      // Align RCE sell price by timestamp offset
      let sellPrice = null;
      if (sellPrices.length > 0) {
        const priceIdx = Math.round((pointTime.getTime() - sellPricesBaseMs) / (30 * 60000));
        if (priceIdx >= 0 && priceIdx < sellPrices.length) {
          sellPrice = parseFloat(sellPrices[priceIdx]);
        } else if (i < sellPrices.length) {
          sellPrice = parseFloat(sellPrices[i]);
        }
      }

      const rawBatt = typeof bItem === 'number' ? bItem : (bItem.p_batt_forecast ?? bItem.P_batt ?? bItem.p_batt ?? bItem.battery_power ?? 0);
      const rawSoc = typeof sItem === 'number' ? sItem : (sItem.soc ?? bItem.soc ?? sItem.soc_batt_forecast ?? sItem.battery_scheduled_soc ?? sItem.SOC_opt ?? sItem.soc_batt ?? 0);
      const rawPv = typeof pItem === 'number' ? pItem : (pItem.p_pv_forecast ?? pItem.P_PV ?? pItem.p_pv ?? pItem.pv_power ?? 0);
      const rawLoad = typeof lItem === 'number' ? lItem : (lItem.p_load_forecast ?? lItem.P_Load ?? lItem.p_load ?? lItem.load_power ?? 0);
      const rawGrid = typeof gItem === 'number' ? gItem : (gItem.p_grid_forecast ?? gItem.P_grid ?? gItem.p_grid ?? gItem.grid_power ?? 0);

      let socVal = parseFloat(rawSoc) || 0;
      if (socVal > 0 && socVal <= 1.0) {
        socVal = socVal * 100.0;
      }

      const gridVal = parseFloat(rawGrid) || 0;

      dataPoints.push({
        time: pointTime,
        p_batt: parseFloat(rawBatt) || 0,
        soc: socVal,
        pv: parseFloat(rawPv) || 0,
        load: parseFloat(rawLoad) || 0,
        grid: gridVal,
        grid_import: Math.max(0, gridVal),
        grid_export: Math.max(0, -gridVal),
        min_soc: dynamicMinSoc,
        buy_price: buyPrice,
        sell_price: sellPrice,
      });
    }

    // Read live SoC & optional physics hints for exact slot-0 start & reason accuracy
    let liveSocPct = null;
    const socEntityId = statusEntity?.attributes?.configured_entities?.battery_soc || statusEntity?.attributes?.sensors?.battery_soc;
    if (socEntityId && this._hass.states[socEntityId]) {
      const parsedLive = parseFloat(this._hass.states[socEntityId].state);
      if (!isNaN(parsedLive) && parsedLive >= 0 && parsedLive <= 100) {
        liveSocPct = parsedLive;
      }
    }
    const rteAttr = parseFloat(statusEntity?.attributes?.round_trip_efficiency);
    const rte = (!isNaN(rteAttr) && rteAttr > 0.5 && rteAttr <= 1.0) ? rteAttr : 0.88;
    const maxChgAttr = parseFloat(statusEntity?.attributes?.max_charge_power_w);
    const maxChargePowerW = (!isNaN(maxChgAttr) && maxChgAttr > 200) ? maxChgAttr : null;

    const enriched = SmartStoragePlanAnalyzer.enrichPoints(dataPoints, { liveSocPct, tariffMode });

    return {
      dataPoints: enriched.points,
      dtHours: enriched.dtHours,
      dynamicMinSoc,
      hasData,
      tariffMode,
      currentSellPrice,
      sellPriceMode,
      rte,
      maxChargePowerW,
    };
  }

  _phaseColor(type) {
    switch (type) {
      case 'CHARGE': return '#22c55e';
      case 'DISCHARGE': return '#38bdf8';
      case 'EXPORT': return '#ff9800';
      case 'HOLD': return '#a855f7';
      case 'DEFICIT': return '#f43f5e';
      default: return 'rgba(128, 128, 128, 0.35)';
    }
  }

  _phaseLabel(type) {
    const t = this._t();
    switch (type) {
      case 'CHARGE': return t.phaseCharge;
      case 'DISCHARGE': return t.phaseDischarge;
      case 'EXPORT': return t.phaseExport;
      case 'HOLD': return t.phaseHold;
      case 'DEFICIT': return t.phaseDeficit;
      default: return t.phaseIdle;
    }
  }

  _formatPhasePower(ph) {
    if (!ph || !['CHARGE', 'DISCHARGE', 'EXPORT'].includes(ph.type)) return '';
    const avgW = ph.avgPowerW || 0;
    if (avgW < 50) return '';
    return avgW >= 1000 ? `${(avgW / 1000).toFixed(1)} kW` : `${Math.round(avgW)} W`;
  }

  _formatReasonSummary(ph) {
    const t = this._t();
    const lang = this._lang();
    const curr = this._currency();
    const m = ph.reasonMeta || {};
    const fmtRel = (dt, fallback) => dt
      ? SmartStoragePlanAnalyzer.fmtDayTime(dt, new Date(), lang)
      : (fallback || '--:--');
    switch (ph.reasonCode) {
      case 'CHARGE_FOR_PV':
        return { text: `${t.reasonChargePv} (+${m.pvSpacePct || 0}%)`, tone: 'amber' };
      case 'CHARGE_EXACT_FIT':
        return { text: `${t.reasonChargeExact} ${fmtRel(m.untilDate, m.untilTime)}`, tone: 'good' };
      case 'CHARGE_FOR_PEAK': {
        const pkLabel = fmtRel(m.peakDate, m.peakTime);
        const pricePart = (m.peakPrice !== null && m.peakPrice !== undefined)
          ? `, ${Number(m.peakPrice).toFixed(2)} ${curr}`
          : '';
        return { text: `${t.reasonChargeForPeak} ${pkLabel} (${ph.energyKwh.toFixed(1)} kWh${pricePart})`, tone: 'good' };
      }
      case 'CHARGE_FULL_FOR_PEAK': {
        const pkLabel = fmtRel(m.peakDate, m.peakTime);
        const pricePart = (m.peakPrice !== null && m.peakPrice !== undefined)
          ? `, ${Number(m.peakPrice).toFixed(2)} ${curr}`
          : '';
        return { text: `${t.reasonChargeFullForPeak} ${pkLabel} (${ph.energyKwh.toFixed(1)} kWh${pricePart})`, tone: 'good' };
      }
      case 'CHARGE_FROM_PV':
        return { text: `${t.reasonChargeFromPv} (${ph.energyKwh.toFixed(1)} kWh)`, tone: 'good' };
      case 'CHARGE_POWER_LIMIT':
        return { text: t.reasonChargePowerLimit, tone: 'info' };
      case 'CHARGE_STANDARD':
        return { text: `${t.reasonChargeStandard} (${ph.energyKwh.toFixed(1)} kWh)`, tone: 'good' };
      case 'HOLD_FOR_PEAK':
        return { text: `${t.reasonHoldPeak} (${fmtRel(m.peakDate, m.peakTime)}, ${(m.peakPrice || 0).toFixed(2)} ${curr})`, tone: 'amber' };
      case 'HOLD_PEAK_LOW_LOAD':
        return { text: t.reasonHoldPeakLowLoad, tone: 'amber' };
      case 'HOLD_RESERVE':
        return { text: `${t.reasonHoldReserve} (${ph.socEnd.toFixed(0)}%)`, tone: 'info' };
      case 'DISCHARGE_AVOID_COST':
        return {
          text: m.estSaved !== null && m.estSaved !== undefined
            ? `${t.reasonDischargeAvoid} (${lang === 'en' ? 'saves' : 'oszczędność'} ~${m.estSaved.toFixed(2)} ${curr})`
            : t.reasonDischargeAvoid,
          tone: 'info',
        };
      case 'DISCHARGE_FOR_PV':
        return { text: `${t.reasonDischargeForPv} (${ph.energyKwh.toFixed(1)} kWh)`, tone: 'amber' };
      case 'DISCHARGE_SELF_USE':
        return {
          text: m.buyPrice !== null && m.buyPrice !== undefined
            ? `${t.reasonDischargeSelfUse} (${m.buyPrice.toFixed(2)} ${curr}/kWh)`
            : t.reasonDischargeSelfUse,
          tone: 'info',
        };
      case 'EXPORT_PROFIT':
        return { text: t.reasonExportProfit, tone: 'good' };
      case 'DEFICIT_GRID':
        return { text: `${t.reasonDeficit} (${(m.deficitKwh || 0).toFixed(1)} kWh)`, tone: 'warn' };
      default:
        return { text: t.reasonIdle, tone: 'info' };
    }
  }

  _renderHealthPills(kpis, hasData) {
    const row = this.content.querySelector('#healthPillsRow');
    if (!row) return;
    if (!hasData || !kpis) {
      row.innerHTML = '';
      return;
    }

    const t = this._t();
    const fmt = SmartStoragePlanAnalyzer.fmtHHMM;
    const pills = [];

    // Pill 1: Expensive peak import check
    if (kpis.tariffType === 'flat') {
      pills.push(`<span class="health-pill info"><span class="pill-dot"></span>${escapeHtml(t.pillGridImport)}: ${kpis.totalGridImportKwh.toFixed(1)} kWh</span>`);
    } else if (kpis.expensiveImportKwh < 0.05) {
      pills.push(`<span class="health-pill ok"><span class="pill-dot"></span>${escapeHtml(t.pillNoExpensive)}</span>`);
    } else {
      const winStr = (kpis.expensiveWindowStart && kpis.expensiveWindowEnd)
        ? ` (${fmt(kpis.expensiveWindowStart)}–${fmt(kpis.expensiveWindowEnd)})`
        : '';
      pills.push(`<span class="health-pill warn"><span class="pill-dot"></span>${kpis.expensiveImportKwh.toFixed(1)} kWh ${escapeHtml(t.pillExpensive)}${escapeHtml(winStr)}</span>`);
    }

    // Pill 2: Exact minimum SoC & exact landing hour
    if (kpis.minSocTime) {
      pills.push(`<span class="health-pill info"><span class="pill-dot"></span>${escapeHtml(t.pillMinSoc)}: ${kpis.minSoc.toFixed(0)}% ${escapeHtml(t.pillAt)} ${escapeHtml(fmt(kpis.minSocTime))}</span>`);
    }

    // Pill 3: Solar utilization (only when solar forecast >= 0.5 kWh)
    if (kpis.totalPvKwh >= 0.5) {
      if (kpis.pvExportKwh < 0.1) {
        pills.push(`<span class="health-pill solar"><span class="pill-dot"></span>${escapeHtml(t.pillPvAllUsed)}</span>`);
      } else {
        pills.push(`<span class="health-pill solar"><span class="pill-dot"></span>${kpis.pvExportKwh.toFixed(1)} kWh ${escapeHtml(t.pillPvExport)}</span>`);
      }
    }

    const nextHtml = pills.join('');
    if (row._lastHtml !== nextHtml) {
      row._lastHtml = nextHtml;
      row.innerHTML = nextHtml;
    }
  }

  _renderPhaseDetailRow(ph) {
    const isEn = this._lang() === 'en';
    const curr = this._currency();
    const fmtW = (w) => (w >= 1000 ? `${(w / 1000).toFixed(1)} kW` : `${Math.round(w)} W`);
    const mins = (ph.startTime && ph.endTime)
      ? Math.max(0, Math.round((ph.endTime.getTime() - ph.startTime.getTime()) / 60000))
      : Math.round((ph.slotCount || 1) * 30);
    const h = Math.floor(mins / 60);
    const m = mins % 60;
    const durStr = (h > 0 && m > 0) ? `${h}h ${m}m` : (h > 0 ? `${h}h` : `${m}m`);

    const sep = '<span class="price-cmp-arrow">·</span>';
    const item = (lbl, val, cls = 'price-cmp-val') =>
      `<span class="price-cmp-lbl">${escapeHtml(lbl)}</span> <span class="${cls}">${escapeHtml(val)}</span>`;

    const parts = [item(isEn ? 'Duration' : 'Czas', durStr)];
    let rightHtml = '';

    if (ph.type === 'CHARGE') {
      parts.push(item(isEn ? 'Energy' : 'Energia', `${(ph.energyKwh || 0).toFixed(1)} kWh`));
      if ((ph.peakPowerW || 0) >= 50) {
        parts.push(item(isEn ? 'Peak' : 'Moc maks.', fmtW(ph.peakPowerW)));
      }
      const srcMap = isEn
        ? { grid: 'Grid', pv: 'PV', mixed: 'Grid + PV' }
        : { grid: 'Sieć', pv: 'PV', mixed: 'Sieć + PV' };
      if (ph.chargeSource && srcMap[ph.chargeSource]) {
        parts.push(item(isEn ? 'Source' : 'Źródło', srcMap[ph.chargeSource]));
      }
      if (ph.reasonCode === 'CHARGE_FOR_PV' && ph.reasonMeta?.pvSpacePct) {
        rightHtml = `<span class="price-cmp-save">${escapeHtml(isEn ? 'PV headroom' : 'Miejsce na PV')}: +${ph.reasonMeta.pvSpacePct}%</span>`;
      } else if (ph.chargeSource === 'pv' && (ph.pvKwh || 0) > 0.05) {
        rightHtml = `<span class="price-cmp-save">${escapeHtml(isEn ? 'PV yield' : 'Produkcja PV')}: ${ph.pvKwh.toFixed(1)} kWh</span>`;
      } else if (ph.avgBuyPrice !== null && ph.avgBuyPrice !== undefined) {
        rightHtml = `<span class="price-cmp-lbl">${escapeHtml(isEn ? 'Tariff' : 'Taryfa')}: <span class="price-cmp-val">${ph.avgBuyPrice.toFixed(2)} ${escapeHtml(curr)}/kWh</span></span>`;
      }
    } else if (ph.type === 'DISCHARGE') {
      parts.push(item(isEn ? 'Energy' : 'Energia', `${(ph.energyKwh || 0).toFixed(1)} kWh`));
      if ((ph.peakPowerW || 0) >= 50) {
        parts.push(item(isEn ? 'Peak' : 'Moc maks.', fmtW(ph.peakPowerW)));
      }
      if (ph.avgBuyPrice !== null && ph.avgBuyPrice !== undefined) {
        rightHtml = `<span class="price-cmp-lbl">${escapeHtml(isEn ? 'Window tariff' : 'Taryfa w oknie')}: <span class="price-cmp-val">${ph.avgBuyPrice.toFixed(2)} ${escapeHtml(curr)}/kWh</span></span>`;
      }
    } else if (ph.type === 'EXPORT') {
      parts.push(item(isEn ? 'Energy' : 'Energia', `${(ph.energyKwh || 0).toFixed(1)} kWh`));
      if ((ph.peakPowerW || 0) >= 50) {
        parts.push(item(isEn ? 'Peak' : 'Moc maks.', fmtW(ph.peakPowerW)));
      }
      if (ph.avgSellPrice !== null && ph.avgSellPrice !== undefined) {
        rightHtml = `<span class="price-cmp-save">${escapeHtml(isEn ? 'Sell price' : 'Cena sprzedaży')}: ${ph.avgSellPrice.toFixed(2)} ${escapeHtml(curr)}/kWh</span>`;
      }
    } else if (ph.type === 'DEFICIT') {
      parts.push(item(isEn ? 'Grid import' : 'Pobór z sieci', `${(ph.gridImportKwh || 0).toFixed(1)} kWh`));
      if ((ph.avgGridImportW || 0) >= 50) {
        parts.push(item(isEn ? 'Avg power' : 'Moc śr.', fmtW(ph.avgGridImportW)));
      }
      if (ph.avgBuyPrice !== null && ph.avgBuyPrice !== undefined) {
        rightHtml = `<span class="price-cmp-peak">${escapeHtml(isEn ? 'Tariff' : 'Taryfa')}: ${ph.avgBuyPrice.toFixed(2)} ${escapeHtml(curr)}/kWh</span>`;
      }
    } else {
      // HOLD (all variants) & IDLE: show what happens in this window
      if ((ph.gridImportKwh || 0) >= 0.1) {
        parts.push(item(isEn ? 'From grid' : 'Z sieci', `${ph.gridImportKwh.toFixed(1)} kWh`));
      }
      if ((ph.avgGridImportW || 0) >= 50) {
        parts.push(item(isEn ? 'Avg power' : 'Moc śr.', fmtW(ph.avgGridImportW)));
      } else if ((ph.pvKwh || 0) >= 0.2) {
        parts.push(item('PV', `${ph.pvKwh.toFixed(1)} kWh`));
      } else {
        parts.push(item(isEn ? 'Min reserve' : 'Rezerwa min.', `${Math.round(ph.minSoc || 0)}%`));
      }
      if (ph.avgBuyPrice !== null && ph.avgBuyPrice !== undefined) {
        rightHtml = `<span class="price-cmp-lbl">${escapeHtml(isEn ? 'Tariff' : 'Taryfa')}: <span class="price-cmp-val">${ph.avgBuyPrice.toFixed(2)} ${escapeHtml(curr)}/kWh</span></span>`;
      }
    }

    return `
      <div class="price-cmp">
        <span class="price-cmp-flow">${parts.join(` ${sep} `)}</span>
        ${rightHtml}
      </div>
    `;
  }

  _renderPhaseDrawer(phases) {
    const drawer = this.content.querySelector('#phaseReasonDrawer');
    if (!drawer) return;
    if (!phases || phases.length === 0) {
      drawer.style.display = 'none';
      return;
    }

    const t = this._t();
    const curr = this._currency();
    const fmt = SmartStoragePlanAnalyzer.fmtHHMM;

    // Pick explicitly selected phase, hovered phase, or auto-pick the highest-signal decision phase
    let ph = null;
    if (this._selectedPhaseIdx !== null && this._selectedPhaseIdx !== undefined && phases[this._selectedPhaseIdx]) {
      ph = phases[this._selectedPhaseIdx];
    } else if (this._hoveredPhaseIdx !== null && this._hoveredPhaseIdx !== undefined && phases[this._hoveredPhaseIdx]) {
      ph = phases[this._hoveredPhaseIdx];
    } else {
      const priority = ['DEFICIT_GRID', 'HOLD_FOR_PEAK', 'HOLD_PEAK_LOW_LOAD', 'CHARGE_FOR_PV', 'CHARGE_EXACT_FIT', 'CHARGE_FULL_FOR_PEAK', 'CHARGE_FOR_PEAK', 'EXPORT_PROFIT', 'CHARGE_POWER_LIMIT', 'DISCHARGE_AVOID_COST', 'DISCHARGE_FOR_PV', 'CHARGE_FROM_PV', 'CHARGE_STANDARD'];
      for (const code of priority) {
        const found = phases.find(p => p.reasonCode === code);
        if (found) {
          ph = found;
          break;
        }
      }
      if (!ph) ph = phases[0];
    }

    const summary = this._formatReasonSummary(ph);
    const timeRange = `${fmt(ph.startTime)}–${fmt(ph.endTime)}`;
    const powerRate = this._formatPhasePower(ph);
    const socFlow = powerRate
      ? `${ph.socStart.toFixed(0)}% → ${ph.socEnd.toFixed(0)}%, ${powerRate}`
      : `${ph.socStart.toFixed(0)}% → ${ph.socEnd.toFixed(0)}%`;

    const visualHtml = this._renderPhaseDetailRow(ph);

    const nextDrawerHtml = `
      <div class="reason-top">
        <span class="reason-title"><span class="dot" style="background: ${this._phaseColor(ph.type)}; flex-shrink: 0;"></span>${escapeHtml(timeRange)} · ${escapeHtml(this._phaseLabel(ph.type))} (${escapeHtml(socFlow)})</span>
        <span class="reason-badge ${summary.tone}">${escapeHtml(summary.text)}</span>
      </div>
      ${visualHtml}
    `;
    drawer.style.display = 'flex';
    if (drawer._lastHtml !== nextDrawerHtml) {
      drawer._lastHtml = nextDrawerHtml;
      drawer.innerHTML = nextDrawerHtml;
    }
  }

  _renderTimeline(points, analysis) {
    const bar = this.content.querySelector('#timelineBar');
    const ticksEl = this.content.querySelector('#timelineTicks');
    const titleEl = this.content.querySelector('#timelineTitle');
    const rangeEl = this.content.querySelector('#timelineNow');
    if (!bar) return;

    const isEn = this._lang() === 'en';
    const t = this._t();
    const horizonH = this._zoomToday ? 24 : 48;
    if (titleEl) {
      titleEl.textContent = isEn
        ? `Plan Timeline (${horizonH}h)`
        : `Plan Dnia (${horizonH}h)`;
    }

    const phases = analysis?.phases || [];
    if (!points || points.length === 0 || phases.length === 0) {
      bar.innerHTML = `<div style="width: 100%; text-align: center; font-size: 0.70rem; color: #888; line-height: 28px;">${isEn ? 'No schedule data' : 'Brak danych harmonogramu'}</div>`;
      if (ticksEl) ticksEl.innerHTML = '';
      if (rangeEl) rangeEl.textContent = '';
      this._renderPhaseDrawer([]);
      return;
    }

    const fmt = SmartStoragePlanAnalyzer.fmtHHMM;
    const totalSlots = points.length;

    let html = '';
    phases.forEach((ph, idx) => {
      const color = this._phaseColor(ph.type);
      const pctWidth = (ph.slotCount / totalSlots) * 100;
      const innerLabel = pctWidth >= 11 ? `${ph.socEnd.toFixed(0)}%` : '';
      const summary = this._formatReasonSummary(ph);
      const powerRate = this._formatPhasePower(ph);
      const socPart = powerRate
        ? `${ph.socStart.toFixed(0)}% → ${ph.socEnd.toFixed(0)}%, ${powerRate}`
        : `${ph.socStart.toFixed(0)}% → ${ph.socEnd.toFixed(0)}%`;
      const titleAttr = `${fmt(ph.startTime)}–${fmt(ph.endTime)} · ${this._phaseLabel(ph.type)} (${socPart}) — ${summary.text}`;
      const selClass = (this._selectedPhaseIdx === idx) ? ' selected' : '';
      html += `<div class="timeline-phase${selClass}" data-phase-idx="${idx}" style="flex: ${ph.slotCount}; background: ${color};" title="${escapeHtml(titleAttr)}">${escapeHtml(innerLabel)}</div>`;
    });

    if (bar._lastHtml !== html) {
      bar._lastHtml = html;
      bar.innerHTML = html;

      // Bind interactive hover & click on Storyboard phases
      bar.querySelectorAll('.timeline-phase').forEach(el => {
        const pIdx = parseInt(el.getAttribute('data-phase-idx'), 10);
        el.onmouseenter = () => {
          this._hoveredPhaseIdx = pIdx;
          if (this._selectedPhaseIdx === null || this._selectedPhaseIdx === undefined) {
            this._highlightedPhase = (this._planAnalysis?.phases || [])[pIdx] || null;
            this._renderPhaseDrawer(this._planAnalysis?.phases || []);
            this._drawChart(this._displayPoints, this._lastDynamicMinSoc, true);
          }
        };
        el.onmouseleave = () => {
          this._hoveredPhaseIdx = null;
          if (this._selectedPhaseIdx === null || this._selectedPhaseIdx === undefined) {
            this._highlightedPhase = null;
            this._drawChart(this._displayPoints, this._lastDynamicMinSoc, true);
          }
        };
        el.onclick = () => {
          const curPhases = this._planAnalysis?.phases || [];
          if (this._selectedPhaseIdx === pIdx) {
            this._selectedPhaseIdx = null;
            this._highlightedPhase = null;
          } else {
            this._selectedPhaseIdx = pIdx;
            this._highlightedPhase = curPhases[pIdx] || null;
          }
          bar.querySelectorAll('.timeline-phase').forEach((n, i) => {
            n.classList.toggle('selected', this._selectedPhaseIdx === i);
          });
          this._renderPhaseDrawer(curPhases);
          this._drawChart(this._displayPoints, this._lastDynamicMinSoc, true);
        };
      });
    }

    if (rangeEl && totalSlots > 0) {
      rangeEl.textContent = `${fmt(points[0].time)} → ${fmt(points[totalSlots - 1].endTime)}`;
    }

    if (ticksEl && totalSlots > 1) {
      const numTicks = 7;
      let ticksHtml = '';
      for (let k = 0; k < numTicks; k++) {
        if (k === 0) {
          ticksHtml += `<span style="color: #22c55e; font-weight: 700;">${escapeHtml(t.nowMarker)}</span>`;
        } else if (k === numTicks - 1) {
          ticksHtml += `<span>${fmt(points[totalSlots - 1].endTime)}</span>`;
        } else {
          const idx = Math.round((k * totalSlots) / (numTicks - 1));
          const safeIdx = Math.min(totalSlots - 1, Math.max(0, idx));
          ticksHtml += `<span>${fmt(points[safeIdx].time)}</span>`;
        }
      }
      if (ticksEl._lastHtml !== ticksHtml) {
        ticksEl._lastHtml = ticksHtml;
        ticksEl.innerHTML = ticksHtml;
      }
    }

    this._renderPhaseDrawer(phases);
  }

  render(force = false) {
    if (!this._canvas || !this._hass) return;

    const sig = this._computeDataSignature();
    if (!force && this._lastDataSignature === sig) {
      return;
    }
    this._lastDataSignature = sig;

    const { dataPoints, dtHours, dynamicMinSoc, hasData, tariffMode, currentSellPrice, rte, maxChargePowerW } = this._extractData();
    this._dataPoints = dataPoints;
    this._tariffMode = tariffMode;
    this._lastDynamicMinSoc = dynamicMinSoc;

    let displayPoints = dataPoints;
    if (this._zoomToday && dataPoints.length > 0) {
      const slotsPer24h = Math.max(1, Math.round(24 / (dtHours || 0.5)));
      displayPoints = dataPoints.slice(0, slotsPer24h);
    }
    this._displayPoints = displayPoints;

    const analysis = SmartStoragePlanAnalyzer.analyzePlan(dataPoints, displayPoints.length, {
      rte,
      maxChargePowerW,
      tariffMode,
    });
    this._planAnalysis = analysis;

    // Keep selected phase highlight in sync across hass updates
    if (this._selectedPhaseIdx !== null && this._selectedPhaseIdx !== undefined) {
      if (analysis.phases[this._selectedPhaseIdx]) {
        this._highlightedPhase = analysis.phases[this._selectedPhaseIdx];
      } else {
        this._selectedPhaseIdx = null;
        this._highlightedPhase = null;
      }
    }

    const t = this._t();
    const curr = this._currency();
    const subtitle = this.content.querySelector('#chartHeaderSubtitle');
    if (subtitle) {
      let subText = this._zoomToday ? t.horizonPrefix24 : t.horizonPrefix;
      if (currentSellPrice !== undefined && currentSellPrice !== null) {
        subText += ` | ${t.sellNow}: ${parseFloat(currentSellPrice).toFixed(2)} ${curr}`;
      }
      subtitle.textContent = subText;
    }

    const versionFooter = this.content.querySelector('#emsVersionFooter');
    if (versionFooter) {
      const statusId = this._resolveStatusEntity();
      const diagId = this._resolveSiblingSensor(statusId, 'diagnostic_sensor', ['diagnostyka', 'diagnostics']);
      const emsVer = (statusId ? this._hass.states[statusId]?.attributes?.version : null)
        || (diagId ? this._hass.states[diagId]?.attributes?.version : null)
        || '';
      versionFooter.textContent = emsVer ? `v${emsVer}` : '';
    }

    const kpiCharge = this.content.querySelector('#kpiCharge');
    const kpiDischarge = this.content.querySelector('#kpiDischarge');
    const kpiSolar = this.content.querySelector('#kpiSolar');
    const kpiMinSoc = this.content.querySelector('#kpiMinSoc');

    if (kpiMinSoc) kpiMinSoc.textContent = `${dynamicMinSoc.toFixed(0)} %`;

    if (hasData) {
      let totalChargeKwh = 0;
      let totalDischargeKwh = 0;
      let totalSolarKwh = 0;

      displayPoints.forEach(p => {
        const dt = p.dtHours || 0.5;
        if (p.p_batt < 0) totalChargeKwh += Math.abs(p.p_batt) * dt / 1000.0;
        if (p.p_batt > 0) totalDischargeKwh += p.p_batt * dt / 1000.0;
        totalSolarKwh += p.pv * dt / 1000.0;
      });

      if (kpiCharge) kpiCharge.textContent = `${totalChargeKwh.toFixed(1)} kWh`;
      if (kpiDischarge) kpiDischarge.textContent = `${totalDischargeKwh.toFixed(1)} kWh`;
      if (kpiSolar) kpiSolar.textContent = `${totalSolarKwh.toFixed(1)} kWh`;
    } else {
      if (kpiCharge) kpiCharge.textContent = `-- kWh`;
      if (kpiDischarge) kpiDischarge.textContent = `-- kWh`;
      if (kpiSolar) kpiSolar.textContent = `-- kWh`;
    }

    // Render Health Pills
    this._renderHealthPills(analysis.kpis, hasData);

    // Render Storyboard Timeline + Reason Drawer synchronized with chart X-axis (24h / 48h)
    this._renderTimeline(displayPoints, analysis);

    // Render Canvas
    this._drawChart(displayPoints, dynamicMinSoc, hasData);
  }

  _drawChart(points, dynamicMinSoc, hasData = true) {
    const canvas = this._canvas;
    const rect = canvas.getBoundingClientRect();
    if (!rect.width || !rect.height) return;
    const dpr = window.devicePixelRatio || 1;
    const targetW = Math.round(rect.width * dpr);
    const targetH = Math.round(rect.height * dpr);

    if (canvas.width !== targetW || canvas.height !== targetH) {
      canvas.width = targetW;
      canvas.height = targetH;
    }

    const ctx = canvas.getContext('2d');
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

    const w = rect.width;
    const h = rect.height;
    ctx.clearRect(0, 0, w, h);

    const t = this._t();
    if (!hasData || points.length === 0) {
      ctx.fillStyle = 'rgba(128, 128, 128, 0.7)';
      ctx.font = 'bold 13px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif';
      ctx.textAlign = 'center';
      ctx.fillText(t.waitTitle, w / 2, h / 2 - 12);
      ctx.font = '11px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif';
      ctx.fillStyle = 'rgba(128, 128, 128, 0.5)';
      ctx.fillText(t.waitSub1, w / 2, h / 2 + 10);
      ctx.fillText(t.waitSub2, w / 2, h / 2 + 28);
      return;
    }

    const padLeft = 46;
    const padRight = 42;
    const padTop = 22;
    const padBottom = 28;
    const plotW = w - padLeft - padRight;
    const plotH = h - padTop - padBottom;

    // Power Bounds (Watts)
    let maxPower = 4000;
    let minPower = -4000;
    points.forEach(p => {
      if (p.p_batt > maxPower) maxPower = p.p_batt;
      if (p.p_batt < minPower) minPower = p.p_batt;
      if (p.pv > maxPower) maxPower = p.pv;
      if (p.load > maxPower) maxPower = p.load;
      if (p.grid > maxPower) maxPower = p.grid;
      if (p.grid < minPower) minPower = p.grid;
    });
    maxPower = Math.ceil(maxPower / 1000) * 1000;
    minPower = Math.floor(minPower / 1000) * 1000;
    if (minPower > -2000) minPower = -2000;
    if (maxPower < 3000) maxPower = 3000;

    const powerRange = maxPower - minPower;
    const getYPower = (watts) => padTop + plotH - ((watts - minPower) / powerRange) * plotH;
    const getYSoc = (socPct) => padTop + plotH - (socPct / 100.0) * plotH;
    // Edge-based X geometry: N slots span [xEdge(0)..xEdge(N)], slot i spans [xEdge(i)..xEdge(i+1)]
    const getXEdge = (edgeIdx) => padLeft + (edgeIdx / points.length) * plotW;
    const getXCenter = (idx) => padLeft + ((idx + 0.5) / points.length) * plotW;

    this._plotParams = { padLeft, padRight, padTop, padBottom, plotW, plotH, minPower, maxPower, powerRange };

    // 0. Tariff Background Bands (cheap zone + boundary + "Tania" label, toggleable via tariff_zones)
    const hasCheapBands = points.some(p => p.priceZone === 'cheap');
    if (this._visibleSeries.tariff_zones && hasCheapBands) {
      let bandStart = -1;
      for (let i = 0; i <= points.length; i++) {
        const isCheap = i < points.length && points[i].priceZone === 'cheap';
        if (isCheap && bandStart === -1) {
          bandStart = i;
        } else if (!isCheap && bandStart !== -1) {
          const xL = getXEdge(bandStart);
          const xR = getXEdge(i);
          const bW = xR - xL;
          ctx.fillStyle = 'rgba(34, 197, 94, 0.085)';
          ctx.fillRect(xL, padTop, bW, plotH);
          // Subtle left boundary line so landing at exact cheap-zone start is crystal clear
          ctx.strokeStyle = 'rgba(34, 197, 94, 0.22)';
          ctx.lineWidth = 1;
          ctx.beginPath();
          ctx.moveTo(xL, padTop);
          ctx.lineTo(xL, padTop + plotH);
          ctx.stroke();
          if (bW >= 40) {
            ctx.fillStyle = 'rgba(134, 239, 172, 0.55)';
            ctx.font = 'bold 9px -apple-system, sans-serif';
            ctx.textAlign = 'center';
            ctx.fillText(t.zoneCheap, xL + bW / 2, padTop + 11);
          }
          bandStart = -1;
        }
      }
    }

    // 0B. Highlighted Storyboard Phase Overlay
    if (this._highlightedPhase) {
      const hp = this._highlightedPhase;
      const xL = getXEdge(Math.max(0, hp.startIdx));
      const xR = getXEdge(Math.min(points.length, hp.endIdx + 1));
      ctx.save();
      ctx.fillStyle = 'rgba(248, 250, 252, 0.09)';
      ctx.fillRect(xL, padTop, xR - xL, plotH);
      ctx.strokeStyle = 'rgba(248, 250, 252, 0.35)';
      ctx.lineWidth = 1.2;
      ctx.strokeRect(xL, padTop, xR - xL, plotH);
      ctx.restore();
    }

    // 1. Draw Grid Lines
    ctx.strokeStyle = 'rgba(128, 128, 128, 0.12)';
    ctx.lineWidth = 1;

    // Zero Line
    const yZero = getYPower(0);
    ctx.beginPath();
    ctx.strokeStyle = 'rgba(128, 128, 128, 0.35)';
    ctx.moveTo(padLeft, yZero);
    ctx.lineTo(padLeft + plotW, yZero);
    ctx.stroke();

    // Horizontal power grid steps
    const stepCount = 4;
    ctx.fillStyle = 'rgba(128, 128, 128, 0.75)';
    ctx.font = '10px -apple-system, sans-serif';
    ctx.textAlign = 'right';

    for (let i = 0; i <= stepCount; i++) {
      const pVal = minPower + (i / stepCount) * powerRange;
      const yVal = getYPower(pVal);
      ctx.beginPath();
      ctx.strokeStyle = 'rgba(128, 128, 128, 0.08)';
      ctx.moveTo(padLeft, yVal);
      ctx.lineTo(padLeft + plotW, yVal);
      ctx.stroke();
      ctx.fillText(`${Math.round(pVal)}W`, padLeft - 6, yVal + 3);
    }

    // Right SoC Axis Labels
    if (this._visibleSeries.soc) {
      ctx.textAlign = 'left';
      [0, 25, 50, 75, 100].forEach(soc => {
        const ySoc = getYSoc(soc);
        ctx.fillText(`${soc}%`, padLeft + plotW + 6, ySoc + 3);
      });
    }

    const vis = this._visibleSeries;

    // 1B. Draw Tariff / Prices if active
    const validBuyPrices = vis.tariff ? points.map(p => p.buy_price).filter(v => v !== null && !isNaN(v)) : [];
    const validSellPrices = vis.rce ? points.map(p => p.sell_price).filter(v => v !== null && !isNaN(v)) : [];
    const allValidPrices = [...validBuyPrices, ...validSellPrices];

    if (allValidPrices.length > 0) {
      const minPrice = Math.min(0, ...allValidPrices);
      const maxPrice = Math.max(1.2, ...allValidPrices);
      const priceCeil = Math.max(maxPrice * 1.15, 0.5);
      const getYPrice = (price) => padTop + plotH - ((price - minPrice) / (priceCeil - minPrice)) * (plotH * 0.42);

      // Subtle purple background column for peak/higher-cost buy zones when tariff & tariff_zones are active
      if (vis.tariff_zones && vis.tariff && validBuyPrices.length > 0) {
        const minBuy = Math.min(...validBuyPrices);
        const maxBuy = Math.max(...validBuyPrices);
        if (maxBuy > minBuy) {
          points.forEach((p, idx) => {
            if (p.buy_price !== null && p.buy_price > minBuy * 1.10) {
              const xLeft = getXEdge(idx);
              const xRight = getXEdge(idx + 1);
              const intensity = Math.min(0.12, 0.04 + ((p.buy_price - minBuy) / (maxBuy - minBuy)) * 0.08);
              ctx.fillStyle = `rgba(171, 71, 188, ${intensity.toFixed(3)})`;
              ctx.fillRect(xLeft, padTop, xRight - xLeft, plotH);
            }
          });
        }
      }

      // Stepped tariff buy line aligned to slot edges
      if (vis.tariff && validBuyPrices.length > 0) {
        ctx.strokeStyle = 'rgba(171, 71, 188, 0.85)';
        ctx.lineWidth = 1.8;
        ctx.beginPath();
        let started = false;
        points.forEach((p, idx) => {
          if (p.buy_price === null || isNaN(p.buy_price)) return;
          const xL = getXEdge(idx);
          const xR = getXEdge(idx + 1);
          const y = getYPrice(p.buy_price);
          if (!started) {
            ctx.moveTo(xL, y);
            ctx.lineTo(xR, y);
            started = true;
          } else {
            ctx.lineTo(xL, y);
            ctx.lineTo(xR, y);
          }
        });
        ctx.stroke();
      }

      // Stepped RCE sell price line aligned to slot edges
      if (vis.rce && validSellPrices.length > 0) {
        ctx.strokeStyle = '#00bcd4';
        ctx.lineWidth = 2.0;
        ctx.beginPath();
        let started = false;
        points.forEach((p, idx) => {
          if (p.sell_price === null || isNaN(p.sell_price)) return;
          const xL = getXEdge(idx);
          const xR = getXEdge(idx + 1);
          const y = getYPrice(p.sell_price);
          if (!started) {
            ctx.moveTo(xL, y);
            ctx.lineTo(xR, y);
            started = true;
          } else {
            ctx.lineTo(xL, y);
            ctx.lineTo(xR, y);
          }
        });
        ctx.stroke();
      }
    }

    // 2. Draw Battery Power Areas (aligned to exact slot intervals [xEdge(i), xEdge(i+1)])
    if (vis.charging || vis.self_use || vis.export) {
      points.forEach((p, idx) => {
        const pVal = p.p_batt;
        const xLeft = getXEdge(idx);
        const xRight = getXEdge(idx + 1);
        const wSeg = Math.max(1, xRight - xLeft);

        if (Math.abs(pVal) > 20) {
          if (pVal < -20 && vis.charging) {
            ctx.fillStyle = 'rgba(76, 175, 80, 0.40)';
            const yTop = yZero;
            const yBottom = getYPower(pVal);
            ctx.fillRect(xLeft, yTop, wSeg, yBottom - yTop);
          } else if (p.grid < -50 && pVal > 50 && vis.export) {
            ctx.fillStyle = 'rgba(255, 152, 0, 0.45)';
            const yTop = getYPower(pVal);
            ctx.fillRect(xLeft, yTop, wSeg, yZero - yTop);
          } else if (pVal > 20 && !(p.grid < -50 && pVal > 50) && vis.self_use) {
            ctx.fillStyle = 'rgba(33, 150, 243, 0.40)';
            const yTop = getYPower(pVal);
            ctx.fillRect(xLeft, yTop, wSeg, yZero - yTop);
          }
        }
      });
    }

    // 2A. Expensive Peak Grid Import Warning Bars (toggleable via expensive_import)
    if (vis.expensive_import) {
      points.forEach((p, idx) => {
        if (p.expensive_import) {
          const xLeft = getXEdge(idx);
          const xRight = getXEdge(idx + 1);
          const wSeg = Math.max(1, xRight - xLeft);
          const yTop = getYPower(p.grid_import);
          ctx.fillStyle = 'rgba(244, 63, 94, 0.45)';
          ctx.fillRect(xLeft, yTop, wSeg, yZero - yTop);
          ctx.fillStyle = '#f43f5e';
          ctx.fillRect(xLeft, yTop, wSeg, 2);
        }
      });
    }

    // 2B. Grid Import Curve
    if (vis.grid_import) {
      ctx.strokeStyle = '#ff5722';
      ctx.lineWidth = 2;
      ctx.beginPath();
      points.forEach((p, idx) => {
        const x = getXCenter(idx);
        const y = getYPower(p.grid_import);
        if (idx === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
      });
      ctx.stroke();
    }

    // 3. Solar & Load Curves
    if (vis.pv) {
      ctx.strokeStyle = '#fbc02d';
      ctx.lineWidth = 2.2;
      ctx.beginPath();
      points.forEach((p, idx) => {
        const x = getXCenter(idx);
        const y = getYPower(p.pv);
        if (idx === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
      });
      ctx.stroke();
    }

    if (vis.load) {
      ctx.strokeStyle = '#90a4ae';
      ctx.lineWidth = 1.6;
      ctx.setLineDash([4, 4]);
      ctx.beginPath();
      points.forEach((p, idx) => {
        const x = getXCenter(idx);
        const y = getYPower(p.load);
        if (idx === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
      });
      ctx.stroke();
      ctx.setLineDash([]);
    }

    // 4. Dynamic Min SoC Reference Line
    if (vis.min_soc) {
      const yMinSoc = getYSoc(dynamicMinSoc);
      ctx.strokeStyle = 'rgba(244, 63, 94, 0.85)';
      ctx.lineWidth = 1.5;
      ctx.setLineDash([6, 4]);
      ctx.beginPath();
      ctx.moveTo(padLeft, yMinSoc);
      ctx.lineTo(padLeft + plotW, yMinSoc);
      ctx.stroke();
      ctx.setLineDash([]);
    }

    // 5. SoC Trajectory Line (N+1 exact edge vertices: start of slot 0 -> end of each slot i)
    if (vis.soc) {
      const socGrad = ctx.createLinearGradient(padLeft, 0, padLeft + plotW, 0);
      socGrad.addColorStop(0, '#22c55e');
      socGrad.addColorStop(0.5, '#38bdf8');
      socGrad.addColorStop(1, '#2dd4bf');

      ctx.save();
      ctx.strokeStyle = socGrad;
      ctx.lineWidth = 3;
      ctx.lineJoin = 'round';
      ctx.lineCap = 'round';
      ctx.shadowColor = 'rgba(56, 189, 248, 0.7)';
      ctx.shadowBlur = 10;
      ctx.beginPath();
      ctx.moveTo(getXEdge(0), getYSoc(points[0].soc_start));
      points.forEach((p, idx) => {
        ctx.lineTo(getXEdge(idx + 1), getYSoc(p.soc_end));
      });
      ctx.stroke();
      ctx.restore();
    }

    // 6. Time Labels on X axis (aligned to exact slot start edges + final end edge)
    ctx.fillStyle = '#94a3b8';
    ctx.font = '10px -apple-system, sans-serif';
    ctx.textAlign = 'center';

    const labelInterval = Math.max(4, Math.floor(points.length / 8));
    points.forEach((p, idx) => {
      if (idx % labelInterval === 0) {
        const x = getXEdge(idx);
        ctx.fillText(SmartStoragePlanAnalyzer.fmtHHMM(p.time), x, padTop + plotH + 18);
      }
    });
    // Final right-edge time label
    if (points.length > 0) {
      ctx.fillText(SmartStoragePlanAnalyzer.fmtHHMM(points[points.length - 1].endTime), getXEdge(points.length), padTop + plotH + 18);
    }

    // 7. Subtle Current Time Marker Line (no overlapping text)
    ctx.save();
    ctx.strokeStyle = 'rgba(34, 197, 94, 0.45)';
    ctx.lineWidth = 1;
    ctx.setLineDash([3, 3]);
    ctx.beginPath();
    ctx.moveTo(padLeft, padTop);
    ctx.lineTo(padLeft, padTop + plotH);
    ctx.stroke();
    ctx.restore();
  }

  _handlePointer(mouseX, mouseY) {
    const pts = this._displayPoints || this._dataPoints;
    if (!pts || !pts.length || !this._plotParams) return;
    const { padLeft, plotW, plotH, padTop } = this._plotParams;
    const t = this._t();
    const curr = this._currency();
    const fmt = SmartStoragePlanAnalyzer.fmtHHMM;

    if (mouseX < padLeft || mouseX > padLeft + plotW) {
      this._tooltip.style.display = 'none';
      if (this._crosshair) this._crosshair.style.display = 'none';
      return;
    }

    const relX = (mouseX - padLeft) / plotW;
    const idx = Math.min(pts.length - 1, Math.max(0, Math.floor(relX * pts.length)));
    const point = pts[idx];
    if (!point) return;

    if (this._crosshair) {
      const snapX = padLeft + ((idx + 0.5) / pts.length) * plotW;
      this._crosshair.style.left = `${snapX}px`;
      this._crosshair.style.top = `${padTop}px`;
      this._crosshair.style.height = `${plotH}px`;
      this._crosshair.style.display = 'block';
    }

    const datePart = point.time.toLocaleDateString(t.locale, { weekday: 'short', day: 'numeric', month: 'numeric' });
    const timeRangeStr = `${datePart} · ${fmt(point.time)}–${fmt(point.endTime)}`;

    const vis = this._visibleSeries || {};
    const sync = !!this._syncTooltip;
    const showSoc = !sync || vis.soc || vis.min_soc;
    const showBatt = !sync || vis.charging || vis.self_use;
    const showGrid = !sync || vis.grid_import || vis.export || vis.expensive_import;
    const showPv = !sync || vis.pv;
    const showLoad = !sync || vis.load;
    const showTariff = !sync || vis.tariff || vis.tariff_zones;
    const showZoneTag = !sync || vis.tariff_zones;
    const showPeakTag = !sync || vis.expensive_import || vis.tariff_zones;
    const showRce = !sync || vis.rce;
    const showReason = !sync || vis.charging || vis.self_use || vis.soc;

    let battVal = '0 W';
    let battColor = '#94a3b8';
    if (point.p_batt < -20) {
      battVal = `+${Math.abs(Math.round(point.p_batt))} W`;
      battColor = '#86efac';
    } else if (point.p_batt > 20) {
      battVal = `-${Math.round(point.p_batt)} W`;
      battColor = '#7dd3fc';
    }

    let gridValHtml = '0 W';
    let gridColor = '#94a3b8';
    if (point.grid > 20) {
      const peakTag = (point.expensive_import && showPeakTag) ? ` <span style="color:#fda4af;">(${escapeHtml(t.zonePeak)})</span>` : '';
      gridValHtml = `+${Math.round(point.grid)} W${peakTag}`;
      gridColor = (point.expensive_import && showPeakTag) ? '#fda4af' : '#fdba74';
    } else if (point.grid < -20) {
      gridValHtml = `-${Math.round(Math.abs(point.grid))} W`;
      gridColor = '#fcd34d';
    }

    const zoneColorMap = { cheap: '#86efac', mid: '#cbd5e1', peak: '#fda4af', flat: '#cbd5e1' };
    const zoneTextMap = { cheap: t.zoneCheap, mid: t.zoneMid, peak: t.zonePeak, flat: '' };
    const zText = showZoneTag ? (zoneTextMap[point.priceZone] || '') : '';
    const zColor = showZoneTag ? (zoneColorMap[point.priceZone] || '#cbd5e1') : '#cbd5e1';

    const battCell = showBatt
      ? `<div class="tt-row"><span class="tt-k">${escapeHtml(t.ttBattPlan)}</span><span class="tt-v" style="color:${battColor};">${escapeHtml(battVal)}</span></div>`
      : '';

    const gridCell = showGrid
      ? `<div class="tt-row"><span class="tt-k">${escapeHtml(t.ttGrid)}</span><span class="tt-v" style="color:${gridColor};">${gridValHtml}</span></div>`
      : '';

    const pvCell = showPv
      ? `<div class="tt-row"><span class="tt-k">${escapeHtml(t.ttPv)}</span><span class="tt-v">${Math.round(point.pv)} W</span></div>`
      : '';

    const loadCell = showLoad
      ? `<div class="tt-row"><span class="tt-k">${escapeHtml(t.ttLoad)}</span><span class="tt-v">${Math.round(point.load)} W</span></div>`
      : '';

    const tariffCell = (showTariff && point.buy_price !== null && !isNaN(point.buy_price))
      ? `<div class="tt-row"><span class="tt-k">${escapeHtml(t.ttBuy)}</span><span class="tt-v" style="color:${zColor};">${point.buy_price.toFixed(2)} ${escapeHtml(curr)}${zText ? ` · ${escapeHtml(zText)}` : ''}</span></div>`
      : '';

    const rceCell = (showRce && point.sell_price !== null && !isNaN(point.sell_price))
      ? `<div class="tt-row"><span class="tt-k">${escapeHtml(t.ttSell)}</span><span class="tt-v">${point.sell_price.toFixed(3)} ${escapeHtml(curr)}</span></div>`
      : '';

    const phase = this._planAnalysis?.slotPhaseMap?.[idx] || null;
    let reasonLine = '';
    if (showReason && phase && phase.reasonCode && phase.reasonCode !== 'IDLE') {
      const summary = this._formatReasonSummary(phase);
      reasonLine = `<div class="tt-reason">${escapeHtml(summary.text)}</div>`;
    }

    const socText = `${point.soc_start.toFixed(0)}% → ${point.soc_end.toFixed(0)}%`;
    const socBadge = showSoc ? `<span class="tt-soc">SoC ${escapeHtml(socText)}</span>` : '';
    const rowsHtml = `${battCell}${gridCell}${pvCell}${loadCell}${tariffCell}${rceCell}`;

    this._tooltip.innerHTML = `
      <div class="tt-head">
        <span>${escapeHtml(timeRangeStr)}</span>
        ${socBadge}
      </div>
      ${rowsHtml ? `<div class="tt-grid">${rowsHtml}</div>` : ''}
      ${reasonLine}
    `;

    this._tooltip.style.display = 'block';
    const boxW = this._canvasBox.offsetWidth || 320;
    const boxH = this._canvasBox.offsetHeight || 320;

    if (boxW < 480) {
      // Mobile / narrow: dock as full-width HUD inside canvas box (zero edge clipping, zero layout shift)
      this._tooltip.style.left = '8px';
      this._tooltip.style.right = '8px';
      this._tooltip.style.width = 'auto';
      this._tooltip.style.maxWidth = 'none';
      const tipH = this._tooltip.offsetHeight || 96;
      const topPos = mouseY > boxH * 0.48 ? 8 : Math.max(8, boxH - tipH - 26);
      this._tooltip.style.top = `${Math.max(6, Math.min(boxH - tipH - 6, topPos))}px`;
    } else {
      // Desktop: compact floating tooltip strictly clamped inside canvas box
      this._tooltip.style.right = 'auto';
      this._tooltip.style.width = 'auto';
      this._tooltip.style.maxWidth = '290px';
      const tipW = this._tooltip.offsetWidth || 240;
      const tipH = this._tooltip.offsetHeight || 96;
      let posX = mouseX + 14;
      if (posX + tipW > boxW - 8) {
        posX = mouseX - tipW - 14;
      }
      posX = Math.max(8, Math.min(boxW - tipW - 8, posX));
      const posY = Math.max(8, Math.min(boxH - tipH - 8, mouseY - 24));
      this._tooltip.style.left = `${posX}px`;
      this._tooltip.style.top = `${posY}px`;
    }
  }
}

if (typeof customElements !== 'undefined') {
  if (!customElements.get('smart-storage-chart-card')) {
    customElements.define('smart-storage-chart-card', SmartStorageChartCard);
  }
  if (!customElements.get('smart-storage-chart-card-next')) {
    class SmartStorageChartCardNext extends SmartStorageChartCard {}
    customElements.define('smart-storage-chart-card-next', SmartStorageChartCardNext);
  }
}

if (typeof window !== 'undefined') {
  window.customCards = window.customCards || [];
  window.customCards.push({
    type: 'smart-storage-chart-card',
    name: 'Smart Storage EMS: 48h MPC Chart',
    description: 'Clean high-performance chart with a 24h visual timeline and dedicated views for battery, solar, and prices.'
  });
}

if (typeof module !== 'undefined' && module.exports) {
  module.exports = { SmartStoragePlanAnalyzer, CHART_I18N };
}
