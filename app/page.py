"""The single-page frontend shell. Behaviour lives in static/app.js."""

PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Corpovia - The Company That Runs Itself</title>
<link rel="stylesheet" href="/styles.css">
</head>
<body>
<header class="topbar">
  <div class="brand"><span class="logo">CO</span><div><strong>CORPOVIA</strong><small>The Company That Runs Itself</small></div></div>
  <div class="badges"><span>All Departments Online</span><span>Human Approval On</span><em>Operations Live</em></div>
</header>
<section class="livebar">
  <span class="live-dot"></span><strong>LIVE COMPANY</strong><span id="liveClock">09:00 AM</span>
  <span>Leads <b id="kLeads">-</b></span><span>Orders <b id="kOrders">-</b></span>
  <span>Revenue <b id="kRevenue">-</b></span><span>Open tickets <b id="kTickets">-</b></span>
  <span>Visitors <b id="kVisitors">-</b></span>
  <button id="liveToggle" class="live-toggle">Pause Live</button>
  <em>All systems operational</em>
</section>
<main class="layout">
  <section class="stage-card">
    <div class="stage-head"><h1>Corpovia A Company in Motion</h1><p id="missionStatus">Sales, Inventory, Production, Marketing, Support and CMS work together under one Manager Agent. Give them a goal and watch the company think, decide and act.</p></div>
    <div id="stage" class="stage" aria-label="Animated company map">
      <div class="room" data-room="sales"><h3>Sales</h3><p>Customer segments</p></div>
      <div class="room" data-room="inventory"><h3>Inventory</h3><p>Stock and lead time</p></div>
      <div class="room" data-room="production"><h3>Production</h3><p>Delivery timeline</p></div>
      <div class="room boardroom" data-room="boardroom"><h3>Boardroom</h3><p>Manager Agent</p></div>
      <div class="room" data-room="marketing"><h3>Marketing</h3><p>Email and WhatsApp drafts</p></div>
      <div class="room" data-room="support"><h3>Support</h3><p>FAQ and handover</p></div>
      <div class="room" data-room="cms"><h3>CMS</h3><p>Website product page</p></div>
      <div id="agents"></div>
      <div id="bubble" class="bubble hidden"></div>
      <div id="crisisBanner" class="crisis hidden">CRISIS</div>
    </div>
    <div class="metrics">
      <div><small>Opted-in audience</small><strong id="mAudience">-</strong></div>
      <div><small>Expected leads</small><strong id="mLeads">-</strong></div>
      <div><small>Expected orders</small><strong id="mOrders">-</strong></div>
      <div><small>Expected revenue</small><strong id="mRevenue">-</strong></div>
    </div>
  </section>
  <aside class="panel">
    <h2>Mission Control</h2>
    <label for="command">Company goal</label>
    <textarea id="command" rows="3">Launch our Smart Vibration Sensor X2 for textile customers in Lahore</textarea>
    <div class="chips">
      <button data-preset="Launch our Smart Vibration Sensor X2 for textile customers in Lahore">Textile launch</button>
      <button data-preset="Launch our Energy Monitoring Meter E7 for food processing customers in Punjab">Energy meter</button>
      <button data-preset="Launch our PLC Control Panel Pro for cement and steel customers in KPK">PLC panel</button>
    </div>
    <label for="budget">Campaign budget: <strong id="budgetLabel">PKR 300,000</strong></label>
    <input id="budget" type="range" min="50000" max="1000000" step="50000" value="300000">
    <button id="launch" class="primary">Launch Mission</button>
    <div class="chaos-box">
      <label for="chaos">Chaos Mode</label>
      <select id="chaos">
        <option value="stock">Stock drops to zero</option>
        <option value="website">Website goes down</option>
        <option value="customer">Major customer is angry</option>
        <option value="competitor">Competitor launches first</option>
      </select>
      <button id="breakCompany" class="danger">Break the Company</button>
    </div>
    <label for="future">Future Slider: <strong id="futureLabel">Day 30</strong></label>
    <input id="future" type="range" min="0" max="90" step="1" value="30">
    <canvas id="chart" width="520" height="180"></canvas>
    <p id="futureText" class="muted">Drag the slider to travel into the company future.</p>
    <button id="reset" class="ghost">Reset Company</button>
  </aside>
  <section class="operations">
    <article class="card"><h2>Live Company Feed</h2><p class="muted">Agents reporting work as it happens.</p><ol id="liveFeed" class="live-feed"></ol></article>
    <article class="card"><h2>Incoming Orders</h2><p class="muted">Reserved automatically by the Inventory Agent.</p><div id="liveOrders"></div></article>
    <article class="card"><h2>Support Queue</h2><p class="muted">Support Agent replies, humans take over when needed.</p><div id="liveTickets"></div></article>
  </section>
  <section class="bottom">
    <article class="card">
      <h2>Mission Plan</h2>
      <p class="muted">Your complete launch plan, prepared by the departments.</p>
      <div id="surface"><p class="muted">Run a mission and the plan will appear here.</p></div>
      <div id="draft" class="draft hidden"></div>
      <button id="approve" class="primary" disabled>Approve Announcement</button>
      <p id="approveResult" class="muted"></p>
    </article>
    <article class="card">
      <h2>Live Agent Events</h2>
      <p class="muted">Departments reporting work in real time.</p>
      <ol id="log" class="log"></ol>
    </article>
    <article class="card">
      <h2>Department Performance</h2>
      <p class="muted">Workload, completed tasks and response time, updating live.</p>
      <div id="deptPerformance"></div>
    </article>
  </section>
</main>
<script src="/app.js"></script>
</body>
</html>
"""
