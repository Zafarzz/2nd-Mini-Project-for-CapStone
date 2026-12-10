"""
Flexora — Publication-Grade ERD Diagram Generator
Renders a vector-sharp Entity-Relationship Diagram (screenshots/erd.png)
directly matching app/schema.sql using Playwright Chromium at 2x DPI.
"""

import os
from playwright.sync_api import sync_playwright

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_PATH = os.path.join(BASE_DIR, "screenshots", "erd.png")

ERD_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    width: 1600px;
    height: 980px;
    background: #F4F7FB;
    font-family: 'DejaVu Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    color: #0B1F3A;
    overflow: hidden;
    position: relative;
  }
  .header {
    position: absolute;
    top: 26px;
    left: 40px;
    right: 40px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-bottom: 14px;
    border-bottom: 2px solid #D3DFEE;
  }
  .title-block {
    display: flex;
    align-items: center;
    gap: 14px;
  }
  .title-main {
    font-size: 24px;
    font-weight: 800;
    color: #0B1F3A;
    letter-spacing: -0.4px;
  }
  .title-sub {
    font-size: 13px;
    color: #4B617E;
    margin-top: 2px;
  }
  .legend {
    display: flex;
    gap: 16px;
    align-items: center;
    background: #FFFFFF;
    border: 1px solid #D3DFEE;
    border-radius: 10px;
    padding: 8px 16px;
    font-size: 12px;
    font-weight: 700;
    color: #4B617E;
  }
  .legend-item { display: flex; align-items: center; gap: 6px; }

  svg.connectors {
    position: absolute;
    inset: 0;
    width: 1600px;
    height: 980px;
    pointer-events: none;
  }

  .entity {
    position: absolute;
    background: #FFFFFF;
    border: 2px solid #1E3A61;
    border-radius: 12px;
    overflow: hidden;
    box-shadow: 0 4px 14px rgba(11, 31, 58, 0.06);
  }
  .entity.core {
    border-color: #1F6FEB;
    box-shadow: 0 6px 18px rgba(31, 111, 235, 0.12);
  }
  .entity-header {
    background: #0B1F3A;
    color: #FFFFFF;
    padding: 10px 14px;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  .entity.core .entity-header {
    background: #1F6FEB;
  }
  .entity-name {
    font-size: 15px;
    font-weight: 800;
    letter-spacing: 0.2px;
  }
  .entity-tag {
    font-size: 10px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    background: rgba(255,255,255,0.16);
    padding: 2px 7px;
    border-radius: 999px;
  }
  .cols {
    padding: 6px 0;
  }
  .col-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 5px 12px;
    font-size: 12.5px;
    border-bottom: 1px solid #EEF3F9;
  }
  .col-row:last-child { border-bottom: none; }
  .col-left {
    display: flex;
    align-items: center;
    gap: 7px;
    font-weight: 600;
    color: #0B1F3A;
  }
  .col-type {
    font-family: 'DejaVu Sans Mono', monospace;
    font-size: 11px;
    color: #4B617E;
    font-weight: 600;
  }
  .key-badge {
    display: inline-block;
    font-family: 'DejaVu Sans Mono', monospace;
    font-size: 10px;
    font-weight: 800;
    padding: 1px 5px;
    border-radius: 4px;
    min-width: 24px;
    text-align: center;
  }
  .pk { background: #1F6FEB; color: #FFFFFF; }
  .fk { background: #E0F2FE; color: #0369A1; border: 1px solid #7DD3FC; }
  .uq { background: #FEF3C7; color: #92400E; }

  .footer-note {
    position: absolute;
    bottom: 18px;
    left: 40px;
    right: 40px;
    display: flex;
    justify-content: space-between;
    font-size: 11.5px;
    color: #4B617E;
    font-weight: 600;
  }
</style>
</head>
<body>
  <div class="header">
    <div class="title-block">
      <svg width="36" height="36" viewBox="0 0 80 80" fill="none">
        <rect x="10" y="8" width="16" height="64" rx="5" fill="#0B1F3A" />
        <rect x="32" y="8" width="38" height="16" rx="8" fill="#1F6FEB" />
        <rect x="32" y="30" width="28" height="16" rx="8" fill="#0B1F3A" />
        <circle cx="52" cy="38" r="4.5" fill="#F4F7FB" />
      </svg>
      <div>
        <div class="title-main">Flexora — Entity-Relationship Diagram (MySQL 8.0)</div>
        <div class="title-sub">Database: flexora_db · 5 Normalized Relational Tables (3NF) · 6 Foreign Keys · InnoDB Engine</div>
      </div>
    </div>
    <div class="legend">
      <div class="legend-item"><span class="key-badge pk">PK</span> Primary Key</div>
      <div class="legend-item"><span class="key-badge fk">FK</span> Foreign Key</div>
      <div class="legend-item"><span class="key-badge uq">UQ</span> Unique</div>
      <div class="legend-item"><span style="color:#1F6FEB;font-weight:800;">1 ───&lt; N</span> One-to-Many</div>
    </div>
  </div>

  <!-- Orthogonal Relationship Connectors (computed dynamically from exact box geometry) -->
  <svg class="connectors" id="erdSvg" viewBox="0 0 1600 980">
    <defs>
      <marker id="crows-foot" viewBox="0 0 14 14" refX="13" refY="7" markerWidth="12" markerHeight="12" orient="auto">
        <path d="M 1 7 L 13 2 M 1 7 L 13 7 M 1 7 L 13 12" stroke="#1F6FEB" stroke-width="2" fill="none" />
      </marker>
      <marker id="crows-foot-sky" viewBox="0 0 14 14" refX="13" refY="7" markerWidth="12" markerHeight="12" orient="auto">
        <path d="M 1 7 L 13 2 M 1 7 L 13 7 M 1 7 L 13 12" stroke="#0EA5E9" stroke-width="2" fill="none" />
      </marker>
      <marker id="crows-foot-navy" viewBox="0 0 14 14" refX="13" refY="7" markerWidth="12" markerHeight="12" orient="auto">
        <path d="M 1 7 L 13 2 M 1 7 L 13 7 M 1 7 L 13 12" stroke="#0B1F3A" stroke-width="2" fill="none" />
      </marker>
      <marker id="one-bar" viewBox="0 0 10 14" refX="2" refY="7" markerWidth="10" markerHeight="12" orient="auto">
        <path d="M 5 1 L 5 13" stroke="#0B1F3A" stroke-width="2.2" fill="none" />
      </marker>
    </defs>
  </svg>

  <!-- Entity 1: CLUBS -->
  <div class="entity" id="ent-clubs" style="left:40px; top:125px; width:340px;">
    <div class="entity-header">
      <span class="entity-name">clubs</span>
      <span class="entity-tag">Venue</span>
    </div>
    <div class="cols">
      <div class="col-row"><span class="col-left"><span class="key-badge pk">PK</span> club_id</span><span class="col-type">INT AUTO_INC</span></div>
      <div class="col-row"><span class="col-left"><span class="key-badge uq">UQ</span> name</span><span class="col-type">VARCHAR(120)</span></div>
      <div class="col-row"><span class="col-left"><span class="key-badge uq">UQ</span> city</span><span class="col-type">VARCHAR(80)</span></div>
      <div class="col-row"><span class="col-left">address</span><span class="col-type">VARCHAR(255)</span></div>
      <div class="col-row"><span class="col-left">phone</span><span class="col-type">VARCHAR(32)</span></div>
      <div class="col-row"><span class="col-left">opens_at / closes_at</span><span class="col-type">TIME</span></div>
      <div class="col-row"><span class="col-left">is_active</span><span class="col-type">TINYINT(1)</span></div>
      <div class="col-row"><span class="col-left">created_at</span><span class="col-type">TIMESTAMP</span></div>
    </div>
  </div>

  <!-- Entity 2: ZONES -->
  <div class="entity" id="ent-zones" style="left:500px; top:125px; width:355px;">
    <div class="entity-header">
      <span class="entity-name">zones</span>
      <span class="entity-tag">Tariff Hall</span>
    </div>
    <div class="cols">
      <div class="col-row"><span class="col-left"><span class="key-badge pk">PK</span> zone_id</span><span class="col-type">INT AUTO_INC</span></div>
      <div class="col-row"><span class="col-left"><span class="key-badge fk">FK</span> club_id</span><span class="col-type">INT &rarr; clubs</span></div>
      <div class="col-row"><span class="col-left"><span class="key-badge uq">UQ</span> name</span><span class="col-type">VARCHAR(80)</span></div>
      <div class="col-row"><span class="col-left">zone_type</span><span class="col-type">ENUM(Std/VIP/Boot)</span></div>
      <div class="col-row"><span class="col-left">price_per_hour</span><span class="col-type">DECIMAL(10,2)</span></div>
      <div class="col-row"><span class="col-left">gpu / cpu</span><span class="col-type">VARCHAR(80)</span></div>
      <div class="col-row"><span class="col-left">ram_gb / monitor_hz</span><span class="col-type">INT</span></div>
      <div class="col-row"><span class="col-left">created_at</span><span class="col-type">TIMESTAMP</span></div>
    </div>
  </div>

  <!-- Entity 3: PCS -->
  <div class="entity" id="ent-pcs" style="left:500px; top:515px; width:355px;">
    <div class="entity-header">
      <span class="entity-name">pcs</span>
      <span class="entity-tag">Seats / Stations</span>
    </div>
    <div class="cols">
      <div class="col-row"><span class="col-left"><span class="key-badge pk">PK</span> pc_id</span><span class="col-type">INT AUTO_INC</span></div>
      <div class="col-row"><span class="col-left"><span class="key-badge fk">FK</span> club_id</span><span class="col-type">INT &rarr; clubs</span></div>
      <div class="col-row"><span class="col-left"><span class="key-badge fk">FK</span> zone_id</span><span class="col-type">INT &rarr; zones</span></div>
      <div class="col-row"><span class="col-left"><span class="key-badge uq">UQ</span> seat_number</span><span class="col-type">VARCHAR(20)</span></div>
      <div class="col-row"><span class="col-left">specs</span><span class="col-type">VARCHAR(200)</span></div>
      <div class="col-row"><span class="col-left">hourly_rate</span><span class="col-type">DECIMAL(10,2)</span></div>
      <div class="col-row"><span class="col-left">status</span><span class="col-type">ENUM(Avail/Occ/Mnt)</span></div>
      <div class="col-row"><span class="col-left">created_at</span><span class="col-type">TIMESTAMP</span></div>
    </div>
  </div>

  <!-- Entity 4: CUSTOMERS -->
  <div class="entity" id="ent-customers" style="left:1080px; top:125px; width:470px;">
    <div class="entity-header">
      <span class="entity-name">customers</span>
      <span class="entity-tag">Players</span>
    </div>
    <div class="cols">
      <div class="col-row"><span class="col-left"><span class="key-badge pk">PK</span> customer_id</span><span class="col-type">INT AUTO_INCREMENT</span></div>
      <div class="col-row"><span class="col-left">full_name</span><span class="col-type">VARCHAR(120) NOT NULL</span></div>
      <div class="col-row"><span class="col-left"><span class="key-badge uq">UQ</span> phone</span><span class="col-type">VARCHAR(32) NOT NULL</span></div>
      <div class="col-row"><span class="col-left"><span class="key-badge uq">UQ</span> email</span><span class="col-type">VARCHAR(120)</span></div>
      <div class="col-row"><span class="col-left">membership_tier</span><span class="col-type">ENUM(Regular/Silver/Gold/VIP)</span></div>
      <div class="col-row"><span class="col-left">is_active / created_at</span><span class="col-type">TINYINT(1) / TIMESTAMP</span></div>
    </div>
  </div>

  <!-- Entity 5: BOOKINGS (Core Transactional Entity) -->
  <div class="entity core" id="ent-bookings" style="left:1080px; top:430px; width:470px;">
    <div class="entity-header">
      <span class="entity-name">bookings</span>
      <span class="entity-tag">Core Transaction</span>
    </div>
    <div class="cols">
      <div class="col-row"><span class="col-left"><span class="key-badge pk">PK</span> booking_id</span><span class="col-type">INT AUTO_INCREMENT</span></div>
      <div class="col-row"><span class="col-left"><span class="key-badge uq">UQ</span> booking_code</span><span class="col-type">VARCHAR(16) NOT NULL</span></div>
      <div class="col-row"><span class="col-left"><span class="key-badge fk">FK</span> customer_id</span><span class="col-type">INT &rarr; customers (RESTRICT)</span></div>
      <div class="col-row"><span class="col-left"><span class="key-badge fk">FK</span> club_id</span><span class="col-type">INT &rarr; clubs (RESTRICT)</span></div>
      <div class="col-row"><span class="col-left"><span class="key-badge fk">FK</span> pc_id</span><span class="col-type">INT &rarr; pcs (RESTRICT)</span></div>
      <div class="col-row"><span class="col-left">start_time / end_time</span><span class="col-type">DATETIME (CHECK end &gt; start)</span></div>
      <div class="col-row"><span class="col-left">duration_hours</span><span class="col-type">DECIMAL(5,2) (CHECK &gt; 0)</span></div>
      <div class="col-row"><span class="col-left">hourly_rate_snapshot</span><span class="col-type">DECIMAL(10,2) NOT NULL</span></div>
      <div class="col-row"><span class="col-left">total_price</span><span class="col-type">DECIMAL(10,2) (CHECK &gt;= 0)</span></div>
      <div class="col-row"><span class="col-left">status</span><span class="col-type">ENUM(Active/Completed/Cancelled)</span></div>
      <div class="col-row"><span class="col-left">notes / created_at</span><span class="col-type">VARCHAR(255) / TIMESTAMP</span></div>
    </div>
  </div>

  <div class="footer-note">
    <span>Referential Integrity: ON DELETE CASCADE (clubs &rarr; zones &rarr; pcs) · ON DELETE RESTRICT (bookings &rarr; customers, clubs, pcs)</span>
    <span>Business Rule: Application-enforced non-overlapping time windows prevent PC double-booking</span>
  </div>

  <script>
    const svg = document.getElementById('erdSvg');
    const NS = 'http://www.w3.org/2000/svg';
    const box = (id) => document.getElementById(id).getBoundingClientRect();

    function addLine(d, color, endMarker, dashed = false) {
      const p = document.createElementNS(NS, 'path');
      p.setAttribute('d', d);
      p.setAttribute('stroke', color);
      p.setAttribute('stroke-width', '2.5');
      p.setAttribute('fill', 'none');
      if (dashed) p.setAttribute('stroke-dasharray', '6,4');
      p.setAttribute('marker-start', 'url(#one-bar)');
      p.setAttribute('marker-end', `url(#${endMarker})`);
      svg.appendChild(p);
    }

    function addLabel(x, y, text, borderColor = '#D3DFEE', textColor = '#0B1F3A') {
      const w = text.length * 7.2 + 22;
      const r = document.createElementNS(NS, 'rect');
      r.setAttribute('x', x - w / 2);
      r.setAttribute('y', y - 11);
      r.setAttribute('width', w);
      r.setAttribute('height', 22);
      r.setAttribute('rx', 6);
      r.setAttribute('fill', '#FFFFFF');
      r.setAttribute('stroke', borderColor);
      svg.appendChild(r);

      const t = document.createElementNS(NS, 'text');
      t.setAttribute('x', x);
      t.setAttribute('y', y + 4);
      t.setAttribute('text-anchor', 'middle');
      t.setAttribute('font-size', '11');
      t.setAttribute('font-weight', '700');
      t.setAttribute('fill', textColor);
      t.textContent = text;
      svg.appendChild(t);
    }

    const clubs = box('ent-clubs');
    const zones = box('ent-zones');
    const pcs = box('ent-pcs');
    const customers = box('ent-customers');
    const bookings = box('ent-bookings');

    // 1. clubs -> zones (horizontal)
    const yCZ = clubs.top + 96;
    addLine(`M ${clubs.right} ${yCZ} L ${zones.left} ${yCZ}`, '#1F6FEB', 'crows-foot');
    addLabel((clubs.right + zones.left) / 2, yCZ - 18, '1 : N');

    // 2. zones -> pcs (vertical)
    const xZP = zones.left + zones.width / 2;
    addLine(`M ${xZP} ${zones.bottom} L ${xZP} ${pcs.top}`, '#1F6FEB', 'crows-foot');
    addLabel(xZP, (zones.bottom + pcs.top) / 2, '1 : N (zone_id)');

    // 3. clubs -> pcs (L-route from clubs bottom-right-ish to pcs left)
    const xCP = clubs.left + 235;
    const yCP = pcs.top + 96;
    addLine(`M ${xCP} ${clubs.bottom} L ${xCP} ${yCP} L ${pcs.left} ${yCP}`, '#0EA5E9', 'crows-foot-sky', true);
    addLabel((xCP + pcs.left) / 2, yCP, '1 : N (club_id)', '#BAE6FD', '#0369A1');

    // 4. clubs -> bookings (clean bottom corridor from clubs bottom-left to bookings bottom)
    const xCB = clubs.left + 135;
    const yCorridor = 880;
    const xBookBot = bookings.left + bookings.width / 2;
    addLine(`M ${xCB} ${clubs.bottom} L ${xCB} ${yCorridor} L ${xBookBot} ${yCorridor} L ${xBookBot} ${bookings.bottom}`, '#0B1F3A', 'crows-foot-navy');
    addLabel((xCB + xBookBot) / 2, yCorridor, 'clubs 1 : N bookings (club_id)');

    // 5. pcs -> bookings (horizontal)
    const yPB = pcs.top + 145;
    addLine(`M ${pcs.right} ${yPB} L ${bookings.left} ${yPB}`, '#1F6FEB', 'crows-foot');
    addLabel((pcs.right + bookings.left) / 2, yPB - 18, '1 : N (pc_id)');

    // 6. customers -> bookings (vertical)
    const xCuB = customers.left + customers.width / 2;
    addLine(`M ${xCuB} ${customers.bottom} L ${xCuB} ${bookings.top}`, '#1F6FEB', 'crows-foot');
    addLabel(xCuB, (customers.bottom + bookings.top) / 2, '1 : N (customer_id)');
  </script>
</body>
</html>
"""


def main():
    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1600, "height": 980}, device_scale_factor=2)
        page.set_content(ERD_HTML)
        page.wait_for_timeout(300)
        page.screenshot(path=OUT_PATH, full_page=False)
        browser.close()
    print(f"Generated ERD diagram at: {OUT_PATH}")


if __name__ == "__main__":
    main()
