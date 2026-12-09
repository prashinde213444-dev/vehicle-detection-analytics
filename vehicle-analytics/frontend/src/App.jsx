import React, { useEffect, useState } from "react";
import { getEvents, getSummary, getTimeseries } from "./api.js";

const refreshMs = Math.max(
  1000,
  Number(import.meta.env.VITE_DASHBOARD_REFRESH_MS || 3000),
);

function Breakdown({ title, items, emptyLabel }) {
  const max = Math.max(1, ...items.map((item) => item.count));
  return (
    <section className="panel">
      <h2>{title}</h2>
      {items.length === 0 ? (
        <p className="muted">{emptyLabel}</p>
      ) : (
        <ul className="breakdown">
          {items.map(({ label, count }) => (
            <li key={label}>
              <span className="breakdown-label">{label}</span>
              <span className="bar-track">
                <span className="bar" style={{ width: `${(count / max) * 100}%` }} />
              </span>
              <strong>{count}</strong>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}

function App() {
  const [summary, setSummary] = useState(null);
  const [events, setEvents] = useState([]);
  const [points, setPoints] = useState([]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);
  const [updatedAt, setUpdatedAt] = useState(null);

  useEffect(() => {
    let active = true;
    let timer;
    const refresh = async () => {
      try {
        const [nextSummary, nextEvents, nextSeries] = await Promise.all([
          getSummary(),
          getEvents(),
          getTimeseries(),
        ]);
        if (!active) return;
        setSummary(nextSummary);
        setEvents(nextEvents);
        setPoints(nextSeries.points);
        setUpdatedAt(new Date());
        setError("");
      } catch (reason) {
        if (active) setError(reason.message || "Could not load analytics.");
      } finally {
        if (active) {
          setLoading(false);
          timer = window.setTimeout(refresh, refreshMs);
        }
      }
    };
    refresh();
    return () => {
      active = false;
      window.clearTimeout(timer);
    };
  }, []);

  const directions = Object.fromEntries(
    (summary?.by_direction || []).map(({ label, count }) => [label, count]),
  );

  return (
    <main className="shell">
      <header className="header">
        <div>
          <p className="eyebrow">CPU-ONLY VIDEO ANALYTICS</p>
          <h1>Vehicle count dashboard</h1>
          <p className="subtitle">Counts are generated from configured line-crossing events.</p>
        </div>
        <div className="refresh">
          <span className={`status-dot ${error ? "status-error" : ""}`} />
          {error ? "API unavailable" : "Auto-refresh on"}
        </div>
      </header>

      {error && <div className="notice error" role="alert">{error}</div>}
      {loading && !summary ? (
        <div className="notice" role="status">Loading analytics…</div>
      ) : (
        <>
          <section className="metrics" aria-label="Vehicle count summary">
            <article className="metric-card primary">
              <span>Total counted</span>
              <strong>{summary?.total ?? 0}</strong>
              <small>Persisted crossing events</small>
            </article>
            <article className="metric-card">
              <span>Incoming</span>
              <strong>{directions.in ?? 0}</strong>
              <small>Direction: in</small>
            </article>
            <article className="metric-card">
              <span>Outgoing</span>
              <strong>{directions.out ?? 0}</strong>
              <small>Direction: out</small>
            </article>
          </section>

          <section className="grid">
            <Breakdown title="Vehicle types" items={summary?.by_type || []} emptyLabel="No vehicle events yet." />
            <Breakdown title="Vehicle colors" items={summary?.by_color || []} emptyLabel="No color data yet." />
            <section className="panel series-panel">
              <h2>Events by hour</h2>
              {points.length === 0 ? (
                <p className="muted">No events in the selected time range.</p>
              ) : (
                <div className="series" aria-label="Hourly vehicle count">
                  {points.slice(-12).map(({ bucket, count }) => (
                    <div className="series-column" key={bucket} title={`${new Date(bucket).toLocaleString()}: ${count}`}>
                      <span className="series-value">{count}</span>
                      <span className="series-bar" style={{ height: `${Math.max(4, (count / Math.max(...points.map((point) => point.count))) * 100)}%` }} />
                      <span className="series-label">{new Date(bucket).toLocaleTimeString([], { hour: "2-digit" })}</span>
                    </div>
                  ))}
                </div>
              )}
            </section>
          </section>

          <section className="panel events-panel">
            <div className="panel-heading">
              <div>
                <h2>Recent crossing events</h2>
                <p className="muted">Latest persisted vehicle records</p>
              </div>
              <span className="muted">
                {updatedAt ? `Updated ${updatedAt.toLocaleTimeString()}` : ""}
              </span>
            </div>
            {events.length === 0 ? (
              <p className="muted empty">No events recorded. Start the publisher and CPU inference service.</p>
            ) : (
              <div className="table-scroll">
                <table>
                  <thead>
                    <tr>
                      <th>Crossed at</th><th>Track</th><th>Type</th><th>Color</th><th>Direction</th><th>Confidence</th>
                    </tr>
                  </thead>
                  <tbody>
                    {events.map((event) => (
                      <tr key={event.id}>
                        <td>{new Date(event.crossed_at).toLocaleString()}</td>
                        <td>{event.track_id}</td>
                        <td>{event.vehicle_type}</td>
                        <td>{event.vehicle_color}</td>
                        <td><span className={`tag ${event.direction}`}>{event.direction}</span></td>
                        <td>{Math.round(event.confidence * 100)}%</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </section>
        </>
      )}

      <footer>
        Inference runs on CPU using OpenCV DNN and SORT-style tracking. This is not NVIDIA DeepStream.
      </footer>
    </main>
  );
}

export default App;
