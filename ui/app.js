/**
 * UniSol QA Workbench — Main Application Logic
 * Pair programmed for industrial appliance product data enrichment auditing.
 */

(function () {
  'use strict';

  // Application State
  const state = {
    dataset: null,
    filteredRows: [],
    selectedRowId: null,
    activeFilter: 'all', // 'all' | 'High' | 'Medium' | 'Low'
    activeCategory: 'all',
    activeStatus: 'all',
    searchQuery: '',
    schemaFilter: 'all', // 'all' | 'filled' | 'blank'
    schemaSearchQuery: '',
  };

  // DOM Cache
  const dom = {
    statTotalRows: document.getElementById('statTotalRows'),
    statHighCount: document.getElementById('statHighCount'),
    statMedCount: document.getElementById('statMedCount'),
    statLowCount: document.getElementById('statLowCount'),
    searchInput: document.getElementById('searchInput'),
    searchClear: document.getElementById('searchClear'),
    confidenceFilters: document.getElementById('confidenceFilters'),
    categoryFilter: document.getElementById('categoryFilter'),
    statusFilter: document.getElementById('statusFilter'),
    filteredCountText: document.getElementById('filteredCountText'),
    rowList: document.getElementById('rowList'),
    btnExportCSV: document.getElementById('btnExportCSV'),
    btnShortcuts: document.getElementById('btnShortcuts'),
    modalShortcuts: document.getElementById('modalShortcuts'),
    modalClose: document.getElementById('modalClose'),
    toast: document.getElementById('toast'),

    // Hero elements
    heroMPN: document.getElementById('heroMPN'),
    heroBrand: document.getElementById('heroBrand'),
    heroSubcat: document.getElementById('heroSubcat'),
    heroRawDesc: document.getElementById('heroRawDesc'),
    heroConfBadge: document.getElementById('heroConfBadge'),
    heroConfTier: document.getElementById('heroConfTier'),
    heroConfSub: document.getElementById('heroConfSub'),
    heroTaxoInternal: document.getElementById('heroTaxoInternal'),
    heroTaxoClasspath: document.getElementById('heroTaxoClasspath'),

    // Section 1: Resolver
    resolverBrandSource: document.getElementById('resolverBrandSource'),
    rawTokenFlow: document.getElementById('rawTokenFlow'),
    mappedTokenTags: document.getElementById('mappedTokenTags'),
    ledgerE1: document.getElementById('ledgerE1'),
    ledgerUnilog: document.getElementById('ledgerUnilog'),
    ledgerDIB: document.getElementById('ledgerDIB'),
    ledgerManuf: document.getElementById('ledgerManuf'),

    // Section 2: Specs
    attrSchemaConfidenceBadge: document.getElementById('attrSchemaConfidenceBadge'),
    sourceLinkWrap: document.getElementById('sourceLinkWrap'),
    sourceLinkAnchor: document.getElementById('sourceLinkAnchor'),
    attrCountBadge: document.getElementById('attrCountBadge'),
    attrTableBody: document.getElementById('attrTableBody'),

    // Section 3: Descriptions
    descCardsContainer: document.getElementById('descCardsContainer'),

    // Section 4: Review
    reviewCountTag: document.getElementById('reviewCountTag'),
    reviewBox: document.getElementById('reviewBox'),

    // Section 5: Raw columns
    rawColumnsFillTag: document.getElementById('rawColumnsFillTag'),
    schemaColumnSearch: document.getElementById('schemaColumnSearch'),
    rawSchemaTableBody: document.getElementById('rawSchemaTableBody'),
  };

  // Initialization
  async function init() {
    if (window.UNISOL_DATA && window.UNISOL_DATA.rows) {
      state.dataset = window.UNISOL_DATA;
      setupApp();
    } else {
      try {
        const res = await fetch('data.json');
        if (!res.ok) throw new Error('HTTP ' + res.status);
        state.dataset = await res.json();
        setupApp();
      } catch (err) {
        console.error('Failed to load dataset bundle:', err);
        dom.rowList.innerHTML = `
          <div style="padding: 20px; color: var(--accent-coral);">
            <strong>Error loading dataset:</strong> ${err.message}<br>
            Please ensure ui/data.js or ui/data.json is present.
          </div>`;
      }
    }
  }

  function setupApp() {
    renderGlobalStats();
    populateDropdowns();
    setupEventListeners();
    applyFilters();

    // Select the first row by default (PDSH4816AF or PDT715SYVFS)
    if (state.filteredRows.length > 0) {
      selectRow(state.filteredRows[0].id);
    }
  }

  // Render Telemetry Header
  function renderGlobalStats() {
    const s = state.dataset.summary;
    dom.statTotalRows.textContent = s.total_rows;
    dom.statHighCount.textContent = s.confidence_counts.High || 0;
    dom.statMedCount.textContent = s.confidence_counts.Medium || 0;
    dom.statLowCount.textContent = s.confidence_counts.Low || 0;

    document.getElementById('countAll').textContent = s.total_rows;
    document.getElementById('countHigh').textContent = s.confidence_counts.High || 0;
    document.getElementById('countMed').textContent = s.confidence_counts.Medium || 0;
    document.getElementById('countLow').textContent = s.confidence_counts.Low || 0;
  }

  // Populate Dropdown Filters
  function populateDropdowns() {
    const cats = state.dataset.summary.sub_categories;
    dom.categoryFilter.innerHTML = `<option value="all">All Sub-Categories (${cats.length})</option>`;
    cats.forEach(c => {
      const opt = document.createElement('option');
      opt.value = c;
      opt.textContent = c;
      dom.categoryFilter.appendChild(opt);
    });
  }

  // Filter & Search Engine
  function applyFilters() {
    const q = state.searchQuery.trim().toLowerCase();
    const confFilter = state.activeFilter;
    const catFilter = state.activeCategory;
    const statFilter = state.activeStatus;

    state.filteredRows = state.dataset.rows.filter(r => {
      // Confidence tier
      if (confFilter !== 'all' && r.confidence_level !== confFilter) return false;

      // Sub-category
      if (catFilter !== 'all' && r.sub_category !== catFilter) return false;

      // Status
      if (statFilter !== 'all') {
        if (statFilter === 'FLAGGED') {
          if (!r.data_quality_flag) return false;
        } else if (r.enrichment_status !== statFilter) {
          return false;
        }
      }

      // Text search
      if (q) {
        const matchMPN = r.mpn.toLowerCase().includes(q);
        const matchDesc = r.part_desc.toLowerCase().includes(q);
        const matchBrand = (r.resolved_brand || '').toLowerCase().includes(q);
        const matchCat = (r.sub_category || '').toLowerCase().includes(q);
        if (!matchMPN && !matchDesc && !matchBrand && !matchCat) return false;
      }

      return true;
    });

    renderDirectoryList();
  }

  // Render Directory List
  function renderDirectoryList() {
    dom.filteredCountText.textContent = `Showing ${state.filteredRows.length} of ${state.dataset.rows.length} rows`;
    dom.rowList.innerHTML = '';

    if (state.filteredRows.length === 0) {
      dom.rowList.innerHTML = `
        <div style="padding: 24px; text-align: center; color: var(--text-muted);">
          No matching catalogue rows found.
        </div>`;
      return;
    }

    state.filteredRows.forEach(row => {
      const el = document.createElement('div');
      el.className = `row-item ${row.id === state.selectedRowId ? 'active' : ''}`;
      el.dataset.id = row.id;

      // Dot color
      let dotClass = 'dot-low';
      if (row.confidence_level === 'High') dotClass = 'dot-high';
      else if (row.confidence_level === 'Medium') dotClass = 'dot-med';

      // Flags chips
      let chipHTML = '';
      if (row.data_quality_flag) {
        chipHTML += `<span class="row-flag-chip chip-coral" title="${escapeHTML(row.data_quality_flag)}">DQ FLAG</span>`;
      } else if (row.enrichment_status === 'SKIPPED_UNRESOLVED_BRAND') {
        chipHTML += `<span class="row-flag-chip chip-coral">UNRESOLVED</span>`;
      } else if (row.enrichment_status === 'MANUALLY_RETROFIT_FOR_VALIDATION') {
        chipHTML += `<span class="row-flag-chip chip-teal">RETROFIT</span>`;
      } else if (row.part_desc.includes('Display Only')) {
        chipHTML += `<span class="row-flag-chip">DISPLAY</span>`;
      }

      const brandDisp = (row.resolved_brand && row.resolved_brand !== 'UNRESOLVED') 
        ? row.resolved_brand 
        : 'Unresolved';

      el.innerHTML = `
        <div class="row-item-indicator">
          <span class="row-status-dot ${dotClass}"></span>
        </div>
        <div class="row-item-main">
          <div class="row-item-top">
            <span class="row-mpn">${escapeHTML(row.mpn)}</span>
            <span class="row-brand-badge">${escapeHTML(brandDisp)}</span>
          </div>
          <div class="row-item-sub">
            <span class="row-subcat">${escapeHTML(row.sub_category || 'Appliance')}</span>
            ${chipHTML}
          </div>
        </div>
      `;

      el.addEventListener('click', () => selectRow(row.id));
      dom.rowList.appendChild(el);
    });

    // If current selected row is not in filtered list, pick the first
    if (!state.filteredRows.some(r => r.id === state.selectedRowId) && state.filteredRows.length > 0) {
      selectRow(state.filteredRows[0].id);
    }
  }

  // Select and Render Detailed Audit Workbench for a Row
  function selectRow(rowId) {
    state.selectedRowId = rowId;
    const row = state.dataset.rows.find(r => r.id === rowId);
    if (!row) return;

    // Highlight row item in list
    document.querySelectorAll('.row-item').forEach(el => {
      el.classList.toggle('active', parseInt(el.dataset.id, 10) === rowId);
    });

    // Scroll selected row into view if needed
    const activeEl = document.querySelector(`.row-item[data-id="${rowId}"]`);
    if (activeEl) {
      activeEl.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
    }

    renderAuditHero(row);
    renderResolver(row);
    renderSpecSheet(row);
    renderDescriptions(row);
    renderReviewBox(row);
    renderRawSchemaTable(row);
  }

  // 1. Audit Hero
  function renderAuditHero(row) {
    dom.heroMPN.textContent = row.mpn;
    dom.heroBrand.textContent = row.brand_name_output || (row.resolved_brand && row.resolved_brand !== 'UNRESOLVED' ? row.resolved_brand + '®' : 'Brand Unresolved');
    dom.heroSubcat.textContent = row.sub_category || 'Appliance';
    dom.heroRawDesc.textContent = row.part_desc;

    // Confidence Badge
    dom.heroConfBadge.className = 'confidence-badge';
    if (row.confidence_level === 'High') {
      dom.heroConfBadge.classList.add('badge-high');
      dom.heroConfTier.textContent = 'HIGH CONFIDENCE';
      dom.heroConfSub.textContent = 'Verified Dishwasher Schema & Explicit Brand';
    } else if (row.confidence_level === 'Medium') {
      dom.heroConfBadge.classList.add('badge-med');
      dom.heroConfTier.textContent = 'MEDIUM CONFIDENCE';
      dom.heroConfSub.textContent = 'Real Sourced Data • Inferred Category Schema';
    } else {
      dom.heroConfBadge.classList.add('badge-low');
      dom.heroConfTier.textContent = 'LOW CONFIDENCE — REVIEW REQUIRED';
      dom.heroConfSub.textContent = row.enrichment_status === 'SKIPPED_UNRESOLVED_BRAND' 
        ? 'Unresolved Brand (Enrichment Skipped)' 
        : 'Quality Flag / Incomplete Data';
    }

    // Taxonomy 1: Internal Dept > Class > Fine
    dom.heroTaxoInternal.innerHTML = `
      <span class="taxo-node">${escapeHTML(row.dept || 'Appliances')}</span>
      <span class="taxo-sep">&gt;</span>
      <span class="taxo-node">${escapeHTML(row.class || 'Large Appliances')}</span>
      <span class="taxo-sep">&gt;</span>
      <span class="taxo-node highlight">${escapeHTML(row.fine || row.sub_category || 'Appliance')}</span>
    `;

    // Taxonomy 2: Unilog Classpath
    const cpParts = (row.classpath || '').split('>');
    if (cpParts.length > 1) {
      dom.heroTaxoClasspath.innerHTML = cpParts.map((p, idx) => {
        const isLast = idx === cpParts.length - 1;
        return `<span class="taxo-node ${isLast ? 'highlight' : ''}">${escapeHTML(p.trim())}</span>${isLast ? '' : '<span class="taxo-sep">&gt;</span>'}`;
      }).join('');
    } else {
      dom.heroTaxoClasspath.innerHTML = `<span class="taxo-node highlight">${escapeHTML(row.classpath || 'Appliances & Consumer Electronics')}</span>`;
    }
  }

  // 2. The Transformation Resolver (Signature Element)
  function renderResolver(row) {
    dom.resolverBrandSource.textContent = row.brand_source || 'UNRESOLVED';
    if (row.brand_source === 'explicit_text') {
      dom.resolverBrandSource.className = 'meta-val font-mono color-teal';
    } else if (row.brand_source === 'inferred_from_prefix_sibling') {
      dom.resolverBrandSource.className = 'meta-val font-mono color-amber';
    } else if (row.brand_source === 'MANUALLY_RETROFIT_FOR_VALIDATION') {
      dom.resolverBrandSource.className = 'meta-val font-mono color-teal';
    } else {
      dom.resolverBrandSource.className = 'meta-val font-mono color-coral';
    }

    // Tokenize raw part_desc
    const tokens = tokenizeDesc(row.part_desc, row);
    dom.rawTokenFlow.innerHTML = tokens.map(t => `
      <div class="token-pill ${t.kindClass}">
        <span class="t-kind">${t.label}</span>
        <span class="t-val">${escapeHTML(t.text)}</span>
      </div>
    `).join('');

    // Mapped Structured Tags
    const mapped = [
      { label: 'Brand', val: row.brand_name_output || (row.resolved_brand && row.resolved_brand !== 'UNRESOLVED' ? row.resolved_brand + '\u00AE' : 'UNRESOLVED'), kindClass: row.resolved_brand !== 'UNRESOLVED' ? 'kind-brand' : 'kind-flag' },
      { label: 'Product Name', val: row.product_name || row.sub_category || 'Appliance', kindClass: 'kind-cat' },
      { label: 'Category', val: row.sub_category || 'Appliances', kindClass: 'kind-cat' },
      { label: 'Sourcing Status', val: row.enrichment_status, kindClass: row.enrichment_status === 'FOUND' ? 'kind-brand' : 'kind-flag' }
    ];

    dom.mappedTokenTags.innerHTML = mapped.map(m => `
      <div class="token-pill ${m.kindClass}">
        <span class="t-kind">${m.label}</span>
        <span class="t-val">${escapeHTML(m.val)}</span>
      </div>
    `).join('');

    // Raw Ledger
    dom.ledgerE1.textContent = row.e1_brand || '-- Unbranded --';
    dom.ledgerUnilog.textContent = row.unilog_brand || '-- No Unilog Brand --';
    dom.ledgerDIB.textContent = row.dib_brand || '-- No DIB Brand --';
    dom.ledgerManuf.textContent = row.part_manuf || 'Appliance Dealers Cooperative (APPDE)';
  }

  function tokenizeDesc(desc, row) {
    const tokens = [];
    const words = desc.split(' ');
    
    // 1. MPN Token (always the first word)
    const mpnToken = words[0];
    tokens.push({ label: 'MPN Token', text: mpnToken, kindClass: 'kind-mpn' });

    // Rest of string
    const remainder = words.slice(1).join(' ');

    // 2. Brand detection
    if (row.resolved_brand && row.resolved_brand !== 'UNRESOLVED') {
      tokens.push({ label: 'Brand Match', text: row.resolved_brand, kindClass: 'kind-brand' });
    } else {
      tokens.push({ label: 'Brand Status', text: 'No Brand Token', kindClass: 'kind-flag' });
    }

    // 3. Category detection
    if (row.sub_category) {
      tokens.push({ label: 'Category Match', text: row.sub_category, kindClass: 'kind-cat' });
    }

    // 4. Finish / Finish abbreviation
    const finishes = ['SS', 'SST', 'Stainless', 'Bk', 'Black', 'Wh', 'White', 'DG', 'Diamond Gray', 'MB', 'Matte Black', 'MW', 'Matte White', 'BO', 'Black Ore', 'BSS', 'Black Stainless'];
    for (const f of finishes) {
      if (remainder.toLowerCase().includes(f.toLowerCase())) {
        tokens.push({ label: 'Finish', text: f, kindClass: 'kind-finish' });
        break;
      }
    }

    // 5. Special modifier (e.g. Display Only)
    if (desc.includes('Display Only') || desc.includes('Display')) {
      tokens.push({ label: 'SKU Tag', text: 'Display Only', kindClass: 'kind-flag' });
    }

    return tokens;
  }

  // 3. Spec Sheet & Attribute Table
  function renderSpecSheet(row) {
    if (row.sub_category === 'Dishwasher') {
      dom.attrSchemaConfidenceBadge.textContent = 'Verified 15-Slot Dishwasher Schema';
      dom.attrSchemaConfidenceBadge.className = 'section-tag color-teal';
    } else {
      dom.attrSchemaConfidenceBadge.textContent = `Inferred ${row.attributes.length}-Slot Schema`;
      dom.attrSchemaConfidenceBadge.className = 'section-tag color-amber';
    }

    // Source link
    if (row.mfr_url && row.mfr_url.startsWith('http')) {
      dom.sourceLinkWrap.classList.remove('hidden');
      dom.sourceLinkAnchor.href = row.mfr_url;
      try {
        const urlObj = new URL(row.mfr_url);
        dom.sourceLinkAnchor.textContent = `${urlObj.hostname} (Official)`;
      } catch {
        dom.sourceLinkAnchor.textContent = row.mfr_url.substring(0, 30) + '...';
      }
    } else {
      dom.sourceLinkWrap.classList.add('hidden');
    }

    // Populated counts
    dom.attrCountBadge.textContent = `${row.filled_attr_count} of ${row.attributes.length} Populated`;

    // Render table rows
    dom.attrTableBody.innerHTML = '';
    if (row.attributes.length === 0) {
      dom.attrTableBody.innerHTML = `<tr><td colspan="5" class="empty-cell-text" style="text-align:center; padding: 20px;">No attribute slots defined for this sub-category.</td></tr>`;
      return;
    }

    row.attributes.forEach(attr => {
      const tr = document.createElement('tr');
      const hasVal = Boolean(attr.value && attr.value.trim());

      let valDisplay = `<span class="empty-cell-text">— Not available from manufacturer source —</span>`;
      if (hasVal) {
        valDisplay = `<span class="col-val">${escapeHTML(attr.value)}</span>`;
      }

      let uomDisplay = `<span class="empty-cell-text">—</span>`;
      if (attr.uom) {
        uomDisplay = `<span class="col-uom">${escapeHTML(attr.uom)}</span>`;
      }

      let provenanceDisplay = `<span class="empty-cell-text">—</span>`;
      if (attr.source) {
        provenanceDisplay = `<span class="provenance-pill" title="${escapeHTML(attr.source)}">${escapeHTML(attr.source)}</span>`;
      } else if (hasVal && row.mfr_url) {
        provenanceDisplay = `<span class="provenance-pill" title="${escapeHTML(row.mfr_url)}">Sourced: ${escapeHTML(row.mfr_url)}</span>`;
      }

      tr.innerHTML = `
        <td class="col-slot">Slot ${attr.slot}</td>
        <td class="col-label">${escapeHTML(attr.label)}</td>
        <td>${valDisplay}</td>
        <td>${uomDisplay}</td>
        <td class="col-provenance">${provenanceDisplay}</td>
      `;
      dom.attrTableBody.appendChild(tr);
    });
  }

  // 4. Generated 5 Descriptions Audit
  function renderDescriptions(row) {
    dom.descCardsContainer.innerHTML = '';
    const descKeys = [
      { key: 'INVOICE_DESC', name: 'INVOICE_DESC (Short Terse Format)' },
      { key: 'MOBILE_DESC', name: 'MOBILE_DESC (Mobile Commerce View)' },
      { key: 'SHORT_DESC', name: 'SHORT_DESC (Standard E-Commerce Listing)' },
      { key: 'LONG_DESC1', name: 'LONG_DESC1 (Comprehensive Specification Prose)' },
      { key: 'RETAIL_DESC', name: 'RETAIL_DESC (Storefront Display Format)' }
    ];

    descKeys.forEach(dk => {
      const d = row.descriptions[dk.key];
      const card = document.createElement('div');
      card.className = 'desc-card';

      // Compliance badge
      let complianceClass = 'compliant';
      let complianceText = `${d.char_count} chars • Compliant`;
      if (d.char_count === 0) {
        complianceClass = 'warning';
        complianceText = 'Empty';
      } else if (d.char_count < d.ref_min * 0.5) {
        complianceClass = 'warning';
        complianceText = `${d.char_count} chars • Sparse (GT Ref: ${d.ref_desc})`;
      } else {
        complianceText = `${d.char_count} chars • GT Range: ${d.ref_desc}`;
      }

      const textDisplay = d.text ? escapeHTML(d.text) : `<span class="empty-cell-text" style="color: var(--text-muted); font-style: italic;">[No description generated — insufficient attribute data]</span>`;

      card.innerHTML = `
        <div class="desc-card-top">
          <span class="desc-card-title">${dk.name}</span>
          <div class="desc-card-metrics">
            <span class="char-badge ${complianceClass}">${complianceText}</span>
            <button class="btn-copy" data-copy="${escapeHTML(d.text)}" title="Copy text">Copy</button>
          </div>
        </div>
        <div class="desc-card-text">${textDisplay}</div>
      `;

      dom.descCardsContainer.appendChild(card);
    });

    // Bind copy buttons
    dom.descCardsContainer.querySelectorAll('.btn-copy').forEach(btn => {
      btn.addEventListener('click', (e) => {
        const text = e.currentTarget.dataset.copy;
        if (text) {
          navigator.clipboard.writeText(text).then(() => showToast('Copied description to clipboard!'));
        }
      });
    });
  }

  // 5. Review Worklist & Telemetry Box
  function renderReviewBox(row) {
    dom.reviewBox.innerHTML = '';
    const reasons = row.review_reasons || [];
    dom.reviewCountTag.textContent = `${reasons.length} Signal${reasons.length === 1 ? '' : 's'} Logged`;

    let tierClass = 'tier-low';
    if (row.confidence_level === 'High') tierClass = 'tier-high';
    else if (row.confidence_level === 'Medium') tierClass = 'tier-med';

    // 1. Data Quality Flag Alert (if present)
    if (row.data_quality_flag) {
      const dqEl = document.createElement('div');
      dqEl.className = 'review-item tier-low';
      dqEl.innerHTML = `
        <span class="review-icon">⚠️</span>
        <div class="review-content">
          <span class="review-title">DATA QUALITY FLAG DETECTED</span>
          <span class="review-desc">${escapeHTML(row.data_quality_flag)}</span>
        </div>
      `;
      dom.reviewBox.appendChild(dqEl);
    }

    // 2. High Confidence Verified Notice
    if (row.confidence_level === 'High') {
      const highEl = document.createElement('div');
      highEl.className = 'review-item tier-high';
      highEl.innerHTML = `
        <span class="review-icon">✅</span>
        <div class="review-content">
          <span class="review-title">VERIFIED GROUND TRUTH CALIBRATION</span>
          <span class="review-desc">Explicit brand matched, official manufacturer product page sourced, and dishwasher attribute schema verified against ground-truth calibration set.</span>
        </div>
      `;
      dom.reviewBox.appendChild(highEl);
    }

    // 3. Render all specific review reasons
    if (reasons.length === 0 && !row.data_quality_flag) {
      const emptyEl = document.createElement('div');
      emptyEl.className = 'review-item tier-high';
      emptyEl.innerHTML = `
        <span class="review-icon">✓</span>
        <div class="review-content">
          <span class="review-title">ZERO DEFECTS FLAGGED</span>
          <span class="review-desc">Row meets all data completeness and schema requirements.</span>
        </div>
      `;
      dom.reviewBox.appendChild(emptyEl);
      return;
    }

    reasons.forEach((reasonText, idx) => {
      const rEl = document.createElement('div');
      rEl.className = `review-item ${tierClass}`;
      
      let icon = 'ℹ️';
      let title = `SIGNAL ${idx + 1}`;
      if (reasonText.toLowerCase().includes('brand could not be resolved') || reasonText.toLowerCase().includes('skipped_unresolved')) {
        icon = '🔴';
        title = 'UNRESOLVED BRAND SOURCING GAP';
      } else if (reasonText.toLowerCase().includes('manufacturer_name')) {
        icon = '🏢';
        title = 'MANUFACTURER_NAME STRUCTURAL GAP';
      } else if (reasonText.toLowerCase().includes('inferred')) {
        icon = '🟡';
        title = 'INFERRED SCHEMA CALIBRATION';
      }

      rEl.innerHTML = `
        <span class="review-icon">${icon}</span>
        <div class="review-content">
          <span class="review-title">${title}</span>
          <span class="review-desc">${escapeHTML(reasonText)}</span>
        </div>
      `;
      dom.reviewBox.appendChild(rEl);
    });
  }

  // 6. Raw Delivery Schema Inspector (252 Columns)
  function renderRawSchemaTable(row) {
    const rawCols = row.all_columns || {};
    const colNames = Object.keys(rawCols);
    const filter = state.schemaFilter;
    const q = state.schemaSearchQuery.trim().toLowerCase();

    dom.rawColumnsFillTag.textContent = `${row.filled_columns_count} Filled / ${row.total_columns_count - row.filled_columns_count} Blank`;
    dom.rawSchemaTableBody.innerHTML = '';

    colNames.forEach((cName, idx) => {
      const val = rawCols[cName] || '';
      const isFilled = Boolean(val && val.trim());

      // Filter by filled/blank
      if (filter === 'filled' && !isFilled) return;
      if (filter === 'blank' && isFilled) return;

      // Filter by search query
      if (q) {
        const matchCol = cName.toLowerCase().includes(q);
        const matchVal = val.toLowerCase().includes(q);
        if (!matchCol && !matchVal) return;
      }

      const tr = document.createElement('tr');
      const statusBadge = isFilled 
        ? `<span class="cell-filled-tag">FILLED</span>` 
        : `<span class="cell-blank-tag">BLANK</span>`;

      const valDisplay = isFilled 
        ? escapeHTML(val) 
        : `<span class="empty-cell-text" style="color: var(--text-muted); font-style: italic;">[Blank]</span>`;

      tr.innerHTML = `
        <td style="color: var(--text-muted);">${idx + 1}</td>
        <td style="color: var(--text-bright); font-weight: 600;">${escapeHTML(cName)}</td>
        <td>${valDisplay}</td>
        <td>${statusBadge}</td>
      `;
      dom.rawSchemaTableBody.appendChild(tr);
    });
  }

  // Event Listeners
  function setupEventListeners() {
    // Search input
    dom.searchInput.addEventListener('input', (e) => {
      state.searchQuery = e.target.value;
      dom.searchClear.classList.toggle('hidden', !state.searchQuery);
      applyFilters();
    });

    dom.searchClear.addEventListener('click', () => {
      dom.searchInput.value = '';
      state.searchQuery = '';
      dom.searchClear.classList.add('hidden');
      applyFilters();
      dom.searchInput.focus();
    });

    // Confidence filter pills
    dom.confidenceFilters.addEventListener('click', (e) => {
      const btn = e.target.closest('.pill');
      if (!btn) return;
      dom.confidenceFilters.querySelectorAll('.pill').forEach(p => p.classList.remove('active'));
      btn.classList.add('active');
      state.activeFilter = btn.dataset.filter;
      applyFilters();
    });

    // Category dropdown
    dom.categoryFilter.addEventListener('change', (e) => {
      state.activeCategory = e.target.value;
      applyFilters();
    });

    // Status dropdown
    dom.statusFilter.addEventListener('change', (e) => {
      state.activeStatus = e.target.value;
      applyFilters();
    });

    // Schema table search & buttons
    dom.schemaColumnSearch.addEventListener('input', (e) => {
      state.schemaSearchQuery = e.target.value;
      const row = state.dataset.rows.find(r => r.id === state.selectedRowId);
      if (row) renderRawSchemaTable(row);
    });

    document.querySelectorAll('.btn-group-sm .btn-sm').forEach(btn => {
      btn.addEventListener('click', (e) => {
        document.querySelectorAll('.btn-group-sm .btn-sm').forEach(b => b.classList.remove('active'));
        e.target.classList.add('active');
        state.schemaFilter = e.target.dataset.schemaval;
        const row = state.dataset.rows.find(r => r.id === state.selectedRowId);
        if (row) renderRawSchemaTable(row);
      });
    });

    // Shortcuts Modal
    dom.btnShortcuts.addEventListener('click', () => dom.modalShortcuts.classList.remove('hidden'));
    dom.modalClose.addEventListener('click', () => dom.modalShortcuts.classList.add('hidden'));
    dom.modalShortcuts.addEventListener('click', (e) => {
      if (e.target === dom.modalShortcuts) dom.modalShortcuts.classList.add('hidden');
    });

    // Export CSV button
    dom.btnExportCSV.addEventListener('click', exportFinalCSV);

    // Global Keyboard Navigation
    window.addEventListener('keydown', handleGlobalKeydown);
  }

  function handleGlobalKeydown(e) {
    // If typing in search box, only handle Escape
    if (document.activeElement === dom.searchInput || document.activeElement === dom.schemaColumnSearch) {
      if (e.key === 'Escape') {
        document.activeElement.blur();
        if (state.searchQuery) {
          dom.searchInput.value = '';
          state.searchQuery = '';
          dom.searchClear.classList.add('hidden');
          applyFilters();
        }
      }
      return;
    }

    if (e.key === '?' || (e.shiftKey && e.key === '/')) {
      e.preventDefault();
      dom.modalShortcuts.classList.toggle('hidden');
      return;
    }

    if (e.key === 'Escape') {
      dom.modalShortcuts.classList.add('hidden');
      return;
    }

    if (e.key === '/') {
      e.preventDefault();
      dom.searchInput.focus();
      dom.searchInput.select();
      return;
    }

    // Row navigation with j/k or ArrowUp/ArrowDown
    if (e.key === 'ArrowDown' || e.key === 'j') {
      e.preventDefault();
      navigateRow(1);
    } else if (e.key === 'ArrowUp' || e.key === 'k') {
      e.preventDefault();
      navigateRow(-1);
    }

    // Number keys for filters: 1=All, 2=High, 3=Med, 4=Low
    if (['1', '2', '3', '4'].includes(e.key)) {
      const filterMap = { '1': 'all', '2': 'High', '3': 'Medium', '4': 'Low' };
      const filterVal = filterMap[e.key];
      const targetPill = dom.confidenceFilters.querySelector(`[data-filter="${filterVal}"]`);
      if (targetPill) targetPill.click();
    }
  }

  function navigateRow(direction) {
    if (state.filteredRows.length === 0) return;
    const currentIndex = state.filteredRows.findIndex(r => r.id === state.selectedRowId);
    let nextIndex = currentIndex + direction;
    if (nextIndex < 0) nextIndex = 0;
    if (nextIndex >= state.filteredRows.length) nextIndex = state.filteredRows.length - 1;
    selectRow(state.filteredRows[nextIndex].id);
  }

  // Export Deliverable CSV
  function exportFinalCSV() {
    if (!state.dataset || !state.dataset.rows) return;
    const schemaCols = state.dataset.summary.schema_columns;
    const rows = state.dataset.rows;

    let csvContent = schemaCols.map(c => `"${c.replace(/"/g, '""')}"`).join(',') + '\n';

    rows.forEach(r => {
      const line = schemaCols.map(colName => {
        const val = r.all_columns[colName] || '';
        return `"${val.replace(/"/g, '""')}"`;
      }).join(',');
      csvContent += line + '\n';
    });

    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.setAttribute('href', url);
    link.setAttribute('download', 'UniSol_final_output_84rows.csv');
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    showToast('Exported UniSol_final_output_84rows.csv');
  }

  // Toast Notification
  function showToast(msg) {
    dom.toast.textContent = msg;
    dom.toast.classList.add('show');
    setTimeout(() => dom.toast.classList.remove('show'), 2200);
  }

  // String escaping
  function escapeHTML(str) {
    if (str === null || str === undefined) return '';
    return String(str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#039;');
  }

  // Start
  document.addEventListener('DOMContentLoaded', init);
})();
