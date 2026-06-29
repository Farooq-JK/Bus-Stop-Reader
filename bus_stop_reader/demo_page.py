DEMO_HTML = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Accessible Bus Stop Reader Prototype</title>
  <style>
    :root {
      color-scheme: light;
      font-family: Arial, Helvetica, sans-serif;
      background: #eef2f4;
      color: #172331;
      --ink: #172331;
      --muted: #5c6b78;
      --line: #cdd7df;
      --surface: #ffffff;
      --blue: #0b6bcb;
      --blue-dark: #084d92;
      --yellow: #ffd84d;
      --green: #0b7a55;
      --red: #b42318;
      --display: #101820;
    }

    * {
      box-sizing: border-box;
    }

    body {
      margin: 0;
      min-height: 100vh;
    }

    main {
      width: min(1220px, calc(100vw - 32px));
      margin: 0 auto;
      padding: 24px 0 38px;
    }

    header {
      display: flex;
      justify-content: space-between;
      gap: 16px;
      align-items: end;
      margin-bottom: 18px;
    }

    h1 {
      margin: 0;
      font-size: 1.8rem;
      line-height: 1.2;
    }

    h2 {
      margin: 0 0 12px;
      font-size: 1.05rem;
      line-height: 1.25;
    }

    .system-status {
      display: flex;
      gap: 8px;
      align-items: center;
      min-height: 34px;
      padding: 0 12px;
      border: 1px solid #a8d5c2;
      border-radius: 6px;
      background: #e7f7ef;
      color: #064b34;
      font-weight: 700;
    }

    .status-dot {
      width: 10px;
      height: 10px;
      border-radius: 50%;
      background: var(--green);
    }

    .prototype-grid {
      display: grid;
      grid-template-columns: minmax(0, 1.45fr) minmax(320px, 0.8fr);
      gap: 18px;
      align-items: stretch;
    }

    .panel {
      background: var(--surface);
      border: 1px solid var(--line);
      border-radius: 8px;
      overflow: hidden;
    }

    .panel-header {
      display: flex;
      justify-content: space-between;
      gap: 12px;
      align-items: center;
      padding: 14px 16px;
      border-bottom: 1px solid var(--line);
      background: #f8fafb;
    }

    .display-shell {
      padding: 18px;
      background: #d7dde2;
    }

    .display-board {
      min-height: 430px;
      padding: 18px;
      border: 8px solid #2a333d;
      border-radius: 6px;
      background: var(--display);
      color: var(--yellow);
      box-shadow: inset 0 0 0 1px #46525d;
    }

    .display-top {
      display: flex;
      justify-content: space-between;
      gap: 12px;
      align-items: center;
      padding-bottom: 14px;
      border-bottom: 2px solid #40505f;
      color: #f7fbff;
    }

    .stop-name {
      font-size: 1.45rem;
      font-weight: 800;
    }

    .clock {
      font-variant-numeric: tabular-nums;
      color: #d7e6ef;
    }

    .display-table {
      width: 100%;
      border-collapse: collapse;
      table-layout: fixed;
      margin-top: 8px;
      color: var(--yellow);
    }

    .display-table th,
    .display-table td {
      padding: 14px 8px;
      border-bottom: 1px solid #354656;
      text-align: left;
      font-size: 1.15rem;
      vertical-align: middle;
    }

    .display-table th {
      color: #a9c7d6;
      font-size: 0.86rem;
      text-transform: uppercase;
      letter-spacing: 0;
    }

    .route-pill {
      display: inline-grid;
      place-items: center;
      min-width: 54px;
      min-height: 38px;
      padding: 0 8px;
      border-radius: 4px;
      background: #ffd84d;
      color: #101820;
      font-weight: 900;
    }

    .due {
      font-weight: 900;
      color: #ffffff;
      font-variant-numeric: tabular-nums;
    }

    .device-panel {
      display: grid;
      grid-template-rows: auto 1fr;
    }

    .device-body {
      display: grid;
      gap: 16px;
      padding: 18px;
      align-content: start;
    }

    .button-zone {
      display: grid;
      place-items: center;
      min-height: 250px;
      border: 1px solid #d5e0e7;
      border-radius: 8px;
      background: #f7fafb;
    }

    .access-button {
      width: min(255px, 80vw);
      aspect-ratio: 1;
      border: 10px solid #8c1d18;
      border-radius: 50%;
      background: radial-gradient(circle at 35% 30%, #ff7368, #d92d20 58%, #a31712);
      color: #ffffff;
      box-shadow: 0 14px 0 #74120f, 0 20px 28px rgba(23, 35, 49, 0.22);
      font-size: 1.35rem;
      font-weight: 900;
      line-height: 1.2;
      cursor: pointer;
    }

    .access-button:active {
      transform: translateY(8px);
      box-shadow: 0 6px 0 #74120f, 0 10px 18px rgba(23, 35, 49, 0.2);
    }

    .access-button:disabled {
      filter: grayscale(0.35);
      cursor: wait;
    }

    .device-status {
      display: grid;
      gap: 8px;
      padding: 14px;
      border: 1px solid #c9e7d8;
      border-radius: 6px;
      background: #eef9f3;
    }

    .device-status strong {
      color: #064b34;
    }

    .controls {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 10px;
    }

    button.secondary {
      min-height: 46px;
      border: 1px solid #aac2d5;
      border-radius: 6px;
      background: #ffffff;
      color: var(--blue-dark);
      font: inherit;
      font-weight: 800;
      cursor: pointer;
    }

    button.secondary:disabled {
      color: #8a98a5;
      cursor: not-allowed;
    }

    .config {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 10px;
    }

    label {
      display: grid;
      gap: 6px;
      min-width: 0;
      color: var(--muted);
      font-size: 0.86rem;
      font-weight: 700;
    }

    input {
      width: 100%;
      min-height: 40px;
      padding: 0 10px;
      border: 1px solid #aab7c4;
      border-radius: 6px;
      color: var(--ink);
      font: inherit;
    }

    .announcement-panel {
      grid-column: 1 / -1;
    }

    .announcement {
      padding: 18px;
      min-height: 96px;
      font-size: 1.16rem;
      line-height: 1.55;
      border-left: 6px solid var(--blue);
      background: #ffffff;
    }

    .lower-grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 18px;
      margin-top: 18px;
    }

    .log-list,
    .metrics-list {
      display: grid;
      gap: 10px;
      padding: 16px;
      margin: 0;
      list-style: none;
    }

    .log-list li,
    .metrics-list li {
      display: flex;
      justify-content: space-between;
      gap: 12px;
      padding: 10px 0;
      border-bottom: 1px solid #e5ebef;
    }

    .log-list li:last-child,
    .metrics-list li:last-child {
      border-bottom: 0;
    }

    .muted {
      color: var(--muted);
    }

    @media (max-width: 920px) {
      header,
      .prototype-grid,
      .lower-grid {
        grid-template-columns: 1fr;
      }

      header {
        display: grid;
      }

      .display-board {
        min-height: 360px;
      }
    }

    @media (max-width: 640px) {
      main {
        width: min(100vw - 20px, 1220px);
        padding-top: 14px;
      }

      .config,
      .controls {
        grid-template-columns: 1fr;
      }

      .display-table th,
      .display-table td {
        padding: 10px 5px;
        font-size: 0.92rem;
      }

      .route-pill {
        min-width: 44px;
      }
    }
  </style>
</head>
<body>
  <main>
    <header>
      <div>
        <h1>Accessible Bus Stop Reader Prototype</h1>
        <div class="muted">Structured data feed · Raspberry Pi workflow simulation · Browser speech output</div>
      </div>
      <div class="system-status" aria-live="polite">
        <span class="status-dot" aria-hidden="true"></span>
        <span id="systemStatus">Backend connected</span>
      </div>
    </header>

    <section class="prototype-grid">
      <section class="panel" aria-labelledby="displayTitle">
        <div class="panel-header">
          <h2 id="displayTitle">Electronic Bus Stop Display</h2>
          <span id="displayUpdated" class="muted">Waiting for data</span>
        </div>
        <div class="display-shell">
          <div class="display-board">
            <div class="display-top">
              <div id="stopName" class="stop-name">Belfast City Hall</div>
              <div id="clock" class="clock">--:--</div>
            </div>
            <table class="display-table" aria-label="Simulated bus stop display">
              <thead>
                <tr>
                  <th style="width: 18%">Bus</th>
                  <th>Destination</th>
                  <th style="width: 24%">Due</th>
                </tr>
              </thead>
              <tbody id="displayRows">
                <tr><td colspan="3">Loading arrivals...</td></tr>
              </tbody>
            </table>
          </div>
        </div>
      </section>

      <section class="panel device-panel" aria-labelledby="deviceTitle">
        <div class="panel-header">
          <h2 id="deviceTitle">Accessibility Device</h2>
          <span id="deviceMode" class="muted">Simulated Pi</span>
        </div>
        <div class="device-body">
          <div class="button-zone">
            <button id="announceButton" class="access-button" type="button">Press for audio</button>
          </div>

          <div class="device-status">
            <strong id="statusText">Ready</strong>
            <span id="statusDetail">Speaker idle. Last request has not run.</span>
          </div>

          <div class="controls">
            <button id="repeatButton" class="secondary" type="button" disabled>Repeat audio</button>
            <button id="refreshButton" class="secondary" type="button">Refresh display</button>
          </div>

          <div class="config">
            <label>
              Device ID
              <input id="deviceId" value="lab-pi-001" autocomplete="off">
            </label>
            <label>
              Stop ID
              <input id="stopId" value="BEL-CITY-HALL" autocomplete="off">
            </label>
            <label>
              API key
              <input id="apiKey" placeholder="Blank for local demo" autocomplete="off">
            </label>
            <label>
              Speech rate
              <input id="speechRate" type="number" value="0.9" min="0.6" max="1.2" step="0.1">
            </label>
          </div>
        </div>
      </section>

      <section class="panel announcement-panel" aria-labelledby="announcementTitle">
        <div class="panel-header">
          <h2 id="announcementTitle">Spoken Announcement</h2>
          <span id="announcementMeta" class="muted">No announcement yet</span>
        </div>
        <div id="announcement" class="announcement" aria-live="polite">
          Press the accessibility button to hear the current bus arrivals.
        </div>
      </section>
    </section>

    <section class="lower-grid">
      <section class="panel" aria-labelledby="activityTitle">
        <div class="panel-header">
          <h2 id="activityTitle">Interaction Log</h2>
          <span class="muted">Current session</span>
        </div>
        <ol id="activityLog" class="log-list">
          <li><span class="muted">No button presses recorded in this browser session.</span></li>
        </ol>
      </section>

      <section class="panel" aria-labelledby="metricsTitle">
        <div class="panel-header">
          <h2 id="metricsTitle">Prototype Metrics</h2>
          <span class="muted">Backend counters</span>
        </div>
        <ul class="metrics-list">
          <li><span>Button presses</span><strong id="metricPresses">0</strong></li>
          <li><span>Successful presses</span><strong id="metricSuccess">0</strong></li>
          <li><span>Announcements</span><strong id="metricAnnouncements">0</strong></li>
          <li><span>Success rate</span><strong id="metricRate">0%</strong></li>
        </ul>
      </section>
    </section>
  </main>

  <script>
    const announceButton = document.getElementById("announceButton");
    const repeatButton = document.getElementById("repeatButton");
    const refreshButton = document.getElementById("refreshButton");
    const statusText = document.getElementById("statusText");
    const statusDetail = document.getElementById("statusDetail");
    const systemStatus = document.getElementById("systemStatus");
    const announcementBox = document.getElementById("announcement");
    const announcementMeta = document.getElementById("announcementMeta");
    const displayRows = document.getElementById("displayRows");
    const displayUpdated = document.getElementById("displayUpdated");
    const stopName = document.getElementById("stopName");
    const clock = document.getElementById("clock");
    const activityLog = document.getElementById("activityLog");
    let lastAnnouncement = "";
    let localLogCount = 0;

    function headers() {
      const apiKey = document.getElementById("apiKey").value.trim();
      const result = {"Accept": "application/json"};
      if (apiKey) {
        result["X-API-Key"] = apiKey;
      }
      return result;
    }

    function updateClock() {
      const now = new Date();
      clock.textContent = now.toLocaleTimeString([], {hour: "2-digit", minute: "2-digit"});
    }

    function setStatus(title, detail) {
      statusText.textContent = title;
      statusDetail.textContent = detail;
    }

    function renderDisplay(arrivals) {
      displayRows.innerHTML = "";
      if (!arrivals.length) {
        displayRows.innerHTML = "<tr><td colspan=\\"3\\">No arrivals available</td></tr>";
        return;
      }
      for (const arrival of arrivals) {
        const row = document.createElement("tr");
        const dueText = arrival.due_in_minutes <= 0 ? "Due" : `${arrival.due_in_minutes} min`;
        row.innerHTML = `
          <td><span class="route-pill">${arrival.route_number}</span></td>
          <td>${arrival.destination}</td>
          <td class="due">${dueText}</td>
        `;
        displayRows.appendChild(row);
      }
    }

    function renderMetrics(metrics) {
      document.getElementById("metricPresses").textContent = metrics.button_presses;
      document.getElementById("metricSuccess").textContent = metrics.successful_presses;
      document.getElementById("metricAnnouncements").textContent = metrics.announcements;
      document.getElementById("metricRate").textContent = `${Math.round(metrics.success_rate * 100)}%`;
    }

    function addLog(message, detail) {
      if (localLogCount === 0) {
        activityLog.innerHTML = "";
      }
      localLogCount += 1;
      const item = document.createElement("li");
      item.innerHTML = `<span>${message}</span><span class="muted">${detail}</span>`;
      activityLog.prepend(item);
    }

    function speak(text) {
      lastAnnouncement = text;
      repeatButton.disabled = false;
      if (!("speechSynthesis" in window)) {
        setStatus("Speech unavailable", "This browser does not expose speech synthesis.");
        return;
      }
      window.speechSynthesis.cancel();
      const utterance = new SpeechSynthesisUtterance(text);
      utterance.rate = Number(document.getElementById("speechRate").value || 0.9);
      utterance.volume = 1;
      utterance.onstart = () => setStatus("Speaking", "The announcement is playing through this browser.");
      utterance.onend = () => setStatus("Ready", "Announcement completed.");
      window.speechSynthesis.speak(utterance);
    }

    async function refreshDisplay() {
      const stopId = document.getElementById("stopId").value.trim();
      const response = await fetch(`/stops/${encodeURIComponent(stopId)}/arrivals`, {headers: headers()});
      if (!response.ok) {
        throw new Error(`Display refresh failed with status ${response.status}`);
      }
      const body = await response.json();
      stopName.textContent = body.stop.stop_name;
      renderDisplay(body.arrivals);
      displayUpdated.textContent = `Updated ${new Date().toLocaleTimeString([], {hour: "2-digit", minute: "2-digit"})}`;
      systemStatus.textContent = "Backend connected";
      return body;
    }

    async function refreshMetrics() {
      const response = await fetch("/metrics", {headers: headers()});
      if (response.ok) {
        renderMetrics(await response.json());
      }
    }

    async function announceBuses() {
      announceButton.disabled = true;
      setStatus("Requesting arrivals", "Button press sent to the simulated backend.");
      try {
        const requestHeaders = headers();
        requestHeaders["Content-Type"] = "application/json";
        const response = await fetch("/button-presses", {
          method: "POST",
          headers: requestHeaders,
          body: JSON.stringify({
            device_id: document.getElementById("deviceId").value.trim(),
            stop_id: document.getElementById("stopId").value.trim()
          })
        });
        if (!response.ok) {
          throw new Error(`Button press failed with status ${response.status}`);
        }
        const body = await response.json();
        const text = body.announcement.spoken_text;
        announcementBox.textContent = text;
        announcementMeta.textContent = `${body.announcement.arrival_count} arrivals · ${body.press.response_ms} ms`;
        renderDisplay(body.arrivals);
        displayUpdated.textContent = `Updated ${new Date().toLocaleTimeString([], {hour: "2-digit", minute: "2-digit"})}`;
        addLog("Accessibility button pressed", `${body.press.response_ms} ms`);
        await refreshMetrics();
        speak(text);
      } catch (error) {
        systemStatus.textContent = "Backend issue";
        setStatus("Unable to announce", error.message);
        announcementBox.textContent = "Sorry, bus arrival information is not available right now.";
        addLog("Failed button press", error.message);
      } finally {
        announceButton.disabled = false;
      }
    }

    announceButton.addEventListener("click", announceBuses);
    refreshButton.addEventListener("click", async () => {
      try {
        setStatus("Refreshing display", "Fetching the latest simulated display data.");
        await refreshDisplay();
        await refreshMetrics();
        setStatus("Ready", "Display data refreshed.");
      } catch (error) {
        setStatus("Refresh failed", error.message);
      }
    });
    repeatButton.addEventListener("click", () => {
      if (lastAnnouncement) {
        speak(lastAnnouncement);
      }
    });

    updateClock();
    setInterval(updateClock, 1000);
    refreshDisplay().then(refreshMetrics).catch((error) => {
      systemStatus.textContent = "Backend issue";
      setStatus("Startup check failed", error.message);
    });
  </script>
</body>
</html>
"""
