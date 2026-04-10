import csv
import json

# --- Load schedule ---
schedule = []
with open("schedule.csv", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        schedule.append(row)

# --- Load prices ---
prices = {}
with open("LA28 Ticket Prices - Ticket Prices.csv", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    cats = [c for c in reader.fieldnames if c.strip() and c != "Session Code"]
    for row in reader:
        code = row["Session Code"].strip()
        tier_prices = {}
        for cat in cats:
            val = row.get(cat, "-").strip()
            if val and val != "-":
                num = val.replace("$", "").replace(",", "").strip()
                try:
                    tier_prices[cat.strip()] = float(num)
                except ValueError:
                    pass
        prices[code] = tier_prices

# --- Merge ---
merged = []
for row in schedule:
    code = row["Session_Code"].strip()
    tier_data = prices.get(code, {})
    min_price = min(tier_data.values()) if tier_data else None
    max_price = max(tier_data.values()) if tier_data else None
    tiers_list = [{"cat": k, "price": v} for k, v in sorted(tier_data.items())]
    merged.append({
        "sport": row["Sport"].strip(),
        "venue": row["Venue"].strip(),
        "zone": row["Zone"].strip(),
        "code": code,
        "date": row["Date"].strip(),
        "games_day": row["Games_Day"].strip(),
        "session_type": row["Session_Type"].strip(),
        "description": row["Session_Description"].strip(),
        "start": row["Start_Time"].strip(),
        "end": row["End_Time"].strip(),
        "min_price": min_price,
        "max_price": max_price,
        "tiers": tiers_list,
    })

with open("merged_schedule.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["Sport","Venue","Zone","Session_Code","Date","Games_Day","Session_Type","Session_Description","Start_Time","End_Time","Min_Price","Max_Price"])
    for r in merged:
        writer.writerow([r["sport"],r["venue"],r["zone"],r["code"],r["date"],r["games_day"],r["session_type"],r["description"],r["start"],r["end"],r["min_price"] or "",r["max_price"] or ""])

print(f"Merged {len(merged)} rows -> merged_schedule.csv")

sports = sorted(set(r["sport"] for r in merged if r["sport"]))
venues = sorted(set(r["venue"] for r in merged if r["venue"]))
zones  = sorted(set(r["zone"]  for r in merged if r["zone"]))
dates  = sorted(set(r["date"]  for r in merged if r["date"]))

data_json = json.dumps(merged, ensure_ascii=False)

sport_opts  = "".join(f"<option>{s}</option>" for s in sports)
venue_opts  = "".join(f"<option>{v}</option>" for v in venues)
zone_opts   = "".join(f"<option>{z}</option>" for z in zones)
date_opts   = "".join(f"<option>{d}</option>" for d in dates)

html_parts = []

html_parts.append("""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>LA28 Olympics Ticket Planner</title>
<style>
*,*::before,*::after{box-sizing:border-box;margin:0;padding:0}
body{font-family:system-ui,sans-serif;background:#0a0a1a;color:#e0e0f0;min-height:100vh}
header{background:linear-gradient(135deg,#1a1a3e,#0d2b6b);padding:20px 32px;border-bottom:2px solid #c9a227;display:flex;align-items:center;justify-content:space-between;gap:16px;flex-wrap:wrap}
header h1{font-size:1.6rem;color:#c9a227;letter-spacing:1px}
header p{color:#aab;font-size:0.82rem;margin-top:3px}
#plan-toggle-btn{background:#c9a227;color:#0a0a1a;border:none;border-radius:8px;padding:10px 20px;font-weight:700;font-size:0.9rem;cursor:pointer;white-space:nowrap;position:relative}
#plan-toggle-btn:hover{background:#e0b830}
#plan-badge{display:none;position:absolute;top:-6px;right:-6px;background:#ef5350;color:#fff;border-radius:50%;width:20px;height:20px;font-size:0.7rem;font-weight:700;align-items:center;justify-content:center}
.tabs{display:flex;background:#0d0d22;border-bottom:1px solid #222244}
.tab{padding:12px 28px;font-size:0.88rem;font-weight:600;color:#8888aa;cursor:pointer;border-bottom:3px solid transparent;transition:all 0.15s}
.tab.active{color:#c9a227;border-bottom-color:#c9a227}
.tab:hover:not(.active){color:#e0e0f0}
.filters{display:flex;flex-wrap:wrap;gap:12px;padding:16px 32px;background:#111128;border-bottom:1px solid #222244}
.filter-group{display:flex;flex-direction:column;gap:4px;min-width:150px;flex:1}
.filter-group label{font-size:0.72rem;color:#8888aa;text-transform:uppercase;letter-spacing:0.5px}
select,input{background:#1a1a3a;border:1px solid #333366;color:#e0e0f0;padding:7px 10px;border-radius:6px;font-size:0.88rem;width:100%}
select:focus,input:focus{outline:none;border-color:#c9a227}
.filter-actions{display:flex;align-items:flex-end;gap:8px}
button{padding:8px 16px;border-radius:6px;border:none;cursor:pointer;font-size:0.88rem;font-weight:600}
.btn-primary{background:#c9a227;color:#0a0a1a}
.btn-primary:hover{background:#e0b830}
.btn-secondary{background:#333355;color:#aab}
.btn-secondary:hover{background:#444466}
.results-bar{padding:10px 32px;font-size:0.82rem;color:#8888aa;background:#0d0d22}
.table-wrap{overflow-x:auto;padding:0 32px 32px}
table{width:100%;border-collapse:collapse;font-size:0.83rem;margin-top:12px}
thead th{background:#1a1a3e;color:#c9a227;padding:9px 10px;text-align:left;white-space:nowrap;border-bottom:2px solid #c9a227;position:sticky;top:0;z-index:1}
tbody tr{border-bottom:1px solid #1a1a2e;transition:background 0.12s}
tbody tr:hover{background:#151530}
td{padding:8px 10px;vertical-align:top}
.code{font-family:monospace;color:#7eb8f7;font-weight:600}
.price-min{color:#4caf50;font-weight:600}
.price-max{color:#ef5350;font-weight:600}
.no-price{color:#555577}
.tiers-toggle{cursor:pointer;color:#7eb8f7;font-size:0.76rem;text-decoration:underline;white-space:nowrap}
.tiers-detail{display:none;margin-top:5px}
.tiers-detail.open{display:block}
.tier-row{display:flex;justify-content:space-between;gap:10px;font-size:0.76rem;color:#aab;padding:2px 0}
.tier-row span:last-child{color:#c9a227}
.badge{display:inline-block;padding:2px 7px;border-radius:10px;font-size:0.7rem;font-weight:600}
.badge-prelim{background:#1a3a5c;color:#7eb8f7}
.badge-final{background:#3a1a1a;color:#ef9a9a}
.badge-semi{background:#2a2a1a;color:#fff176}
.badge-other{background:#1a2a1a;color:#a5d6a7}
.btn-add{background:#1a3a1a;color:#4caf50;border:1px solid #2a5a2a;padding:4px 10px;border-radius:5px;font-size:0.76rem;font-weight:600;cursor:pointer;white-space:nowrap}
.btn-add:hover{background:#2a5a2a}
.btn-add.added{background:#1a1a3a;color:#7eb8f7;border-color:#333366;cursor:default}
#no-results{display:none;text-align:center;padding:48px;color:#555577}
#view-planner{display:none;padding:24px 32px}
.planner-header{display:flex;justify-content:space-between;align-items:center;margin-bottom:20px;flex-wrap:wrap;gap:12px}
.planner-header h2{color:#c9a227;font-size:1.2rem}
.planner-summary{font-size:0.82rem;color:#8888aa}
.planner-summary span{color:#4caf50;font-weight:600}
.btn-clear{background:#3a1a1a;color:#ef9a9a;border:1px solid #5a2a2a}
.btn-clear:hover{background:#5a2a2a}
.day-block{margin-bottom:28px}
.day-heading{font-size:1rem;font-weight:700;color:#e0e0f0;padding:10px 16px;background:#111128;border-left:3px solid #c9a227;border-radius:0 6px 6px 0;margin-bottom:12px;display:flex;justify-content:space-between;align-items:center;gap:12px}
.day-meta{font-size:0.78rem;color:#8888aa;font-weight:400}
.btn-map{background:#0d2b1a;color:#4caf50;border:1px solid #1a5a2a;padding:4px 10px;border-radius:5px;font-size:0.76rem;font-weight:600;cursor:pointer;text-decoration:none;white-space:nowrap}
.location-block{margin-left:16px;margin-bottom:14px}
.location-heading{font-size:0.8rem;color:#7eb8f7;font-weight:600;text-transform:uppercase;letter-spacing:0.5px;margin-bottom:8px}
.location-heading::before{content:'📍';margin-right:6px}
.plan-item{display:flex;align-items:flex-start;gap:12px;padding:10px 14px;background:#111128;border:1px solid #1e1e3e;border-radius:8px;margin-bottom:8px}
.plan-time{font-size:0.8rem;color:#c9a227;font-weight:700;white-space:nowrap;min-width:90px;padding-top:2px}
.plan-info{flex:1}
.plan-sport{font-weight:600;font-size:0.88rem;color:#e0e0f0}
.plan-desc{font-size:0.78rem;color:#8888aa;margin-top:2px;line-height:1.4}
.plan-actions{display:flex;flex-direction:column;align-items:flex-end;gap:6px;min-width:70px}
.plan-remove{background:none;border:none;color:#555577;font-size:1rem;cursor:pointer;padding:2px 6px;border-radius:4px}
.plan-remove:hover{color:#ef5350;background:#1a0a0a}
.plan-price-tag{color:#4caf50;font-weight:700;font-size:0.9rem;white-space:nowrap}
.tier-select{background:#1a1a3a;border:1px solid #333366;color:#e0e0f0;padding:4px 8px;border-radius:5px;font-size:0.78rem;margin-top:6px;width:100%;max-width:280px}
.conflict-warn{font-size:0.74rem;color:#ff9800;background:#1a1200;border:1px solid #3a2a00;border-radius:4px;padding:3px 8px;margin-top:4px;display:inline-block}
.empty-planner{text-align:center;padding:64px 32px;color:#555577}
.empty-planner .icon{font-size:3rem;margin-bottom:12px}
</style>
</head>
<body>
<header>
  <div>
    <h1>🏅 LA28 Olympics — Ticket Planner</h1>
    <p>Search sessions, build your itinerary, and plan by day &amp; location.</p>
  </div>
  <button id="plan-toggle-btn" onclick="switchTab('planner')">
    📋 My Itinerary
    <span id="plan-badge">0</span>
  </button>
</header>
<div class="tabs">
  <div class="tab active" id="tab-search" onclick="switchTab('search')">🔍 Search Sessions</div>
  <div class="tab" id="tab-planner" onclick="switchTab('planner')">📋 My Itinerary</div>
</div>
""")

html_parts.append(f"""
<div id="view-search">
  <div class="filters">
    <div class="filter-group">
      <label for="f-sport">Sport</label>
      <select id="f-sport"><option value="">All Sports</option>{sport_opts}</select>
    </div>
    <div class="filter-group">
      <label for="f-venue">Venue</label>
      <select id="f-venue"><option value="">All Venues</option>{venue_opts}</select>
    </div>
    <div class="filter-group">
      <label for="f-zone">Zone</label>
      <select id="f-zone"><option value="">All Zones</option>{zone_opts}</select>
    </div>
    <div class="filter-group">
      <label for="f-date">Date</label>
      <select id="f-date"><option value="">All Dates</option>{date_opts}</select>
    </div>
    <div class="filter-group">
      <label for="f-maxprice">Max Price ($)</label>
      <input type="number" id="f-maxprice" placeholder="e.g. 150" min="0" step="1">
    </div>
    <div class="filter-group">
      <label for="f-search">Keyword</label>
      <input type="text" id="f-search" placeholder="e.g. Women's Final">
    </div>
    <div class="filter-actions">
      <button class="btn-primary" onclick="applyFilters()">Search</button>
      <button class="btn-secondary" onclick="resetFilters()">Reset</button>
    </div>
  </div>
  <div class="results-bar" id="results-bar">Loading...</div>
  <div class="table-wrap">
    <table>
      <thead>
        <tr>
          <th></th><th>Code</th><th>Sport</th><th>Date</th><th>Start</th><th>End</th>
          <th>Venue</th><th>Zone</th><th>Type</th><th>Description</th><th>Min $</th><th>Max $</th><th>Tiers</th>
        </tr>
      </thead>
      <tbody id="table-body"></tbody>
    </table>
    <div id="no-results">No sessions match your filters.</div>
  </div>
</div>

<div id="view-planner">
  <div class="planner-header">
    <div>
      <h2>My Itinerary</h2>
      <div class="planner-summary" id="planner-summary"></div>
    </div>
    <div style="display:flex;align-items:center;gap:16px;flex-wrap:wrap">
      <label style="display:flex;align-items:center;gap:8px;font-size:0.85rem;color:#8888aa">
        👥 People:
        <input type="number" id="multiplier" value="1" min="1" max="20" step="1"
          oninput="refreshSummary()"
          style="width:60px;padding:6px 8px;font-size:0.9rem;text-align:center">
      </label>
      <button class="btn-secondary btn-clear" onclick="clearItinerary()">Clear All</button>
    </div>
  </div>
  <div id="planner-content"></div>
</div>
""")

html_parts.append(f"""
<script>
const DATA = {data_json};
const LS_KEY = 'la28_itinerary';
const LS_TIERS = 'la28_tiers';

function loadPlan()  {{ try {{ return JSON.parse(localStorage.getItem(LS_KEY)   || '[]');   }} catch(e) {{ return [];   }} }}
function loadTiers() {{ try {{ return JSON.parse(localStorage.getItem(LS_TIERS) || '{{}}'); }} catch(e) {{ return {{}}; }} }}
function savePlan(p)  {{ localStorage.setItem(LS_KEY,   JSON.stringify(p)); updateBadge(); }}
function saveTiers(t) {{ localStorage.setItem(LS_TIERS, JSON.stringify(t)); }}

function inPlan(code) {{ return loadPlan().includes(code); }}
function addToPlan(code) {{ const p = loadPlan(); if (!p.includes(code)) {{ p.push(code); savePlan(p); }} }}
function removeFromPlan(code) {{
  savePlan(loadPlan().filter(c => c !== code));
  const t = loadTiers(); delete t[code]; saveTiers(t);
}}
function clearItinerary() {{
  if (confirm('Clear your entire itinerary?')) {{ savePlan([]); saveTiers({{}}); renderPlanner(); renderTable(); }}
}}
function selectTier(code, price) {{
  const t = loadTiers(); t[code] = price; saveTiers(t);
  const el = document.getElementById('tier-price-' + code);
  if (el) el.textContent = '$' + price.toFixed(2);
  refreshSummary();
}}

function updateBadge() {{
  const n = loadPlan().length;
  const b = document.getElementById('plan-badge');
  b.textContent = n; b.style.display = n > 0 ? 'flex' : 'none';
}}

function switchTab(tab) {{
  document.getElementById('view-search').style.display  = tab === 'search'  ? 'block' : 'none';
  document.getElementById('view-planner').style.display = tab === 'planner' ? 'block' : 'none';
  document.getElementById('tab-search').classList.toggle('active',  tab === 'search');
  document.getElementById('tab-planner').classList.toggle('active', tab === 'planner');
  if (tab === 'planner') renderPlanner();
}}

function badgeClass(type) {{
  const t = (type||'').toLowerCase();
  if (t.includes('final'))  return 'badge-final';
  if (t.includes('semi'))   return 'badge-semi';
  if (t.includes('prelim')) return 'badge-prelim';
  return 'badge-other';
}}
function fmtP(p) {{ return p != null ? '$' + p.toFixed(2) : '<span class=\\"no-price\\">—</span>'; }}

function renderRow(r, idx) {{
  const planned = inPlan(r.code);
  const addBtn = planned
    ? '<button class=\\"btn-add added\\" disabled>✓ Added</button>'
    : '<button class=\\"btn-add\\" onclick=\\"planAdd(\\'' + r.code + '\\', ' + idx + ')\\">+ Plan</button>';
  const tiersHtml = r.tiers.length
    ? '<span class=\\"tiers-toggle\\" onclick=\\"toggleTiers(' + idx + ')\\">show</span>'
      + '<div class=\\"tiers-detail\\" id=\\"tiers-' + idx + '\\">'
      + r.tiers.map(t => '<div class=\\"tier-row\\"><span>' + t.cat + '</span><span>$' + t.price.toFixed(2) + '</span></div>').join('')
      + '</div>'
    : '<span class=\\"no-price\\">—</span>';
  return '<tr id=\\"row-' + r.code + '\\">'
    + '<td>' + addBtn + '</td>'
    + '<td class=\\"code\\">' + r.code + '</td>'
    + '<td>' + r.sport + '</td>'
    + '<td style=\\"white-space:nowrap\\">' + r.date + '</td>'
    + '<td>' + r.start + '</td>'
    + '<td>' + r.end + '</td>'
    + '<td>' + r.venue + '</td>'
    + '<td>' + r.zone + '</td>'
    + '<td><span class=\\"badge ' + badgeClass(r.session_type) + '\\">' + r.session_type + '</span></td>'
    + '<td>' + r.description + '</td>'
    + '<td class=\\"price-min\\">' + fmtP(r.min_price) + '</td>'
    + '<td class=\\"price-max\\">' + fmtP(r.max_price) + '</td>'
    + '<td>' + tiersHtml + '</td>'
    + '</tr>';
}}

function planAdd(code, idx) {{
  addToPlan(code);
  const row = document.getElementById('row-' + code);
  if (row) {{ const btn = row.querySelector('.btn-add'); if (btn) btn.outerHTML = '<button class=\\"btn-add added\\" disabled>✓ Added</button>'; }}
}}
function toggleTiers(idx) {{ document.getElementById('tiers-' + idx).classList.toggle('open'); }}

let currentData = DATA;
function applyFilters() {{
  const sport = document.getElementById('f-sport').value;
  const venue = document.getElementById('f-venue').value;
  const zone  = document.getElementById('f-zone').value;
  const date  = document.getElementById('f-date').value;
  const maxP  = parseFloat(document.getElementById('f-maxprice').value);
  const kw    = document.getElementById('f-search').value.toLowerCase();
  currentData = DATA.filter(r => {{
    if (sport && r.sport !== sport) return false;
    if (venue && r.venue !== venue) return false;
    if (zone  && r.zone  !== zone)  return false;
    if (date  && r.date  !== date)  return false;
    if (!isNaN(maxP) && maxP > 0 && (r.min_price == null || r.min_price > maxP)) return false;
    if (kw && !(r.sport+r.description+r.code+r.venue+r.session_type).toLowerCase().includes(kw)) return false;
    return true;
  }});
  renderTable();
}}
function resetFilters() {{
  ['f-sport','f-venue','f-zone','f-date'].forEach(id => document.getElementById(id).value = '');
  document.getElementById('f-maxprice').value = '';
  document.getElementById('f-search').value = '';
  currentData = DATA; renderTable();
}}
function renderTable() {{
  const tbody = document.getElementById('table-body');
  const noRes = document.getElementById('no-results');
  const bar   = document.getElementById('results-bar');
  if (!currentData.length) {{ tbody.innerHTML = ''; noRes.style.display = 'block'; bar.textContent = '0 sessions found'; return; }}
  noRes.style.display = 'none';
  tbody.innerHTML = currentData.map((r,i) => renderRow(r,i)).join('');
  bar.textContent = 'Showing ' + currentData.length + ' of ' + DATA.length + ' sessions';
}}

function timeToMins(t) {{
  if (!t || t === 'TBD') return 0;
  const p = t.replace(/[^0-9:]/g,'').split(':');
  return parseInt(p[0]||0)*60 + parseInt(p[1]||0);
}}
function detectConflict(item, others) {{
  const s1 = timeToMins(item.start), e1 = timeToMins(item.end);
  if (!s1 && !e1) return false;
  return others.some(o => o.code !== item.code && s1 < timeToMins(o.end) && e1 > timeToMins(o.start));
}}

function refreshSummary() {{
  const codes = loadPlan();
  const tiers = loadTiers();
  const mult  = parseInt(document.getElementById('multiplier')?.value || '1') || 1;
  const codeMap = {{}};
  DATA.forEach(r => codeMap[r.code] = r);
  const items = codes.map(c => codeMap[c]).filter(Boolean);
  const selected = items.reduce((s,r) => s + (tiers[r.code] != null ? tiers[r.code] : (r.min_price||0)), 0);
  const trueMin  = items.reduce((s,r) => s + (r.min_price||0), 0);
  const trueMax  = items.reduce((s,r) => s + (r.max_price||0), 0);
  document.getElementById('planner-summary').innerHTML =
    '<span>' + items.length + '</span> sessions'
    + ' &nbsp;·&nbsp; selected <span>$' + (selected * mult).toFixed(2) + '</span>'
    + (mult > 1 ? ' <span style=\\"color:#8888aa;font-size:0.78rem\\">(×' + mult + ')</span>' : '')
    + ' &nbsp;·&nbsp; <span style=\\"color:#8888aa\\">min $' + (trueMin * mult).toFixed(2) + '</span>'
    + ' &nbsp;·&nbsp; <span style=\\"color:#ef5350\\">max $' + (trueMax * mult).toFixed(2) + '</span>';
}}

function renderPlanner() {{
  const codes = loadPlan();
  const tiers = loadTiers();
  const content = document.getElementById('planner-content');

  if (!codes.length) {{
    content.innerHTML = '<div class=\\"empty-planner\\"><div class=\\"icon\\">📋</div><p>No sessions added yet. Search for events and click <strong>+ Plan</strong> to add them here.</p></div>';
    document.getElementById('planner-summary').innerHTML = '';
    return;
  }}

  const codeMap = {{}};
  DATA.forEach(r => codeMap[r.code] = r);
  const items = codes.map(c => codeMap[c]).filter(Boolean);

  const byDate = {{}};
  items.forEach(r => {{ if (!byDate[r.date]) byDate[r.date] = []; byDate[r.date].push(r); }});
  const sortedDates = Object.keys(byDate).sort((a,b) => parseInt(byDate[a][0].games_day) - parseInt(byDate[b][0].games_day));

  refreshSummary();

  let html = '';
  sortedDates.forEach(date => {{
    const dayItems = byDate[date].sort((a,b) => timeToMins(a.start) - timeToMins(b.start));
    const dayMin = dayItems.reduce((s,r) => s + (r.min_price||0), 0);

    const byVenue = {{}};
    dayItems.forEach(r => {{ const k = r.venue||r.zone||'Unknown'; if (!byVenue[k]) byVenue[k]=[]; byVenue[k].push(r); }});

    const venueList = [...new Set(dayItems.map(r => r.venue).filter(v => v && v !== 'N/A' && v !== 'TBD'))];
    const mapLink = venueList.length > 1
      ? '<a class=\\"btn-map\\" href=\\"https://www.google.com/maps/dir/' + venueList.map(v => encodeURIComponent(v + ', Los Angeles, CA')).join('/') + '\\" target=\\"_blank\\" rel=\\"noopener\\">🗺 Directions</a>'
      : '';

    html += '<div class=\\"day-block\\">'
      + '<div class=\\"day-heading\\">'
      + '<span>' + date + '</span>'
      + '<span class=\\"day-meta\\">' + dayItems.length + ' session' + (dayItems.length > 1 ? 's' : '') + ' &nbsp;·&nbsp; from $' + dayMin.toFixed(2) + '</span>'
      + mapLink
      + '</div>';

    Object.entries(byVenue).forEach(([venue, vItems]) => {{
      html += '<div class=\\"location-block\\"><div class=\\"location-heading\\">' + venue + '</div>';

      vItems.forEach(r => {{
        const conflict = detectConflict(r, dayItems);
        const selectedPrice = tiers[r.code] != null ? tiers[r.code] : null;
        // if nothing saved yet, default to first tier (what the dropdown shows) and persist it
        const defaultPrice  = r.tiers.length ? r.tiers[0].price : r.min_price;
        if (selectedPrice === null && r.tiers.length) {{ tiers[r.code] = defaultPrice; saveTiers(tiers); }}
        const resolvedPrice = selectedPrice !== null ? selectedPrice : defaultPrice;
        const displayPrice  = resolvedPrice;

        let tierControl = '<div style=\\"font-size:0.78rem;color:#8888aa;margin-top:4px\\">No pricing data</div>';
        if (r.tiers.length) {{
          const opts = r.tiers.map(t =>
            '<option value=\\"' + t.price + '\\"' + (resolvedPrice === t.price ? ' selected' : '') + '>'
            + t.cat + ' — $' + t.price.toFixed(2) + '</option>'
          ).join('');
          tierControl = '<select class=\\"tier-select\\" onchange=\\"selectTier(\\'' + r.code + '\\', parseFloat(this.value))\\">' + opts + '</select>';
        }}

        const priceTag = displayPrice != null
          ? '<span class=\\"plan-price-tag\\" id=\\"tier-price-' + r.code + '\\">$' + displayPrice.toFixed(2) + '</span>'
            + (r.min_price != null ? '<span style=\\"font-size:0.72rem;color:#8888aa\\">min $' + r.min_price.toFixed(2) + '</span>' : '')
            + (r.max_price != null ? '<span style=\\"font-size:0.72rem;color:#ef5350\\">max $' + r.max_price.toFixed(2) + '</span>' : '')
          : '';

        html += '<div class=\\"plan-item\\">'
          + '<div class=\\"plan-time\\">' + r.start + '<br><span style=\\"color:#555577;font-size:0.72rem\\">→ ' + r.end + '</span></div>'
          + '<div class=\\"plan-info\\">'
          + '<div class=\\"plan-sport\\"><span style=\\"font-family:monospace;color:#7eb8f7;margin-right:8px\\">' + r.code + '</span>'
          + r.sport + ' <span class=\\"badge ' + badgeClass(r.session_type) + '\\" style=\\"margin-left:6px\\">' + r.session_type + '</span></div>'
          + '<div class=\\"plan-desc\\">' + r.description + '</div>'
          + tierControl
          + (conflict ? '<span class=\\"conflict-warn\\">⚠ Time overlap with another session this day</span>' : '')
          + '</div>'
          + '<div class=\\"plan-actions\\">'
          + '<button class=\\"plan-remove\\" onclick=\\"removePlanItem(\\'' + r.code + '\\')\\">✕</button>'
          + priceTag
          + '</div>'
          + '</div>';
      }});

      html += '</div>';
    }});

    html += '</div>';
  }});

  content.innerHTML = html;
}}

function removePlanItem(code) {{ removeFromPlan(code); renderPlanner(); renderTable(); }}

// init
updateBadge();
renderTable();
['f-sport','f-venue','f-zone','f-date'].forEach(id => document.getElementById(id).addEventListener('change', applyFilters));
['f-maxprice','f-search'].forEach(id => document.getElementById(id).addEventListener('input', applyFilters));
</script>
</body>
</html>
""")

with open("index.html", "w", encoding="utf-8") as f:
    f.write("".join(html_parts))

print("Built index.html")
