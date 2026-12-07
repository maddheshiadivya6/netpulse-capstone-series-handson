import { useEffect, useState, type FormEvent } from "react";
import { fetchAnalytics, fetchInventory, registerDevice, type Device, type DeviceAnalytics, type DeviceSummary } from "./api";

export default function App() {
  const [devices, setDevices] = useState<Device[]>([]);
  const [summary, setSummary] = useState<DeviceSummary | null>(null);
  const [analytics, setAnalytics] = useState<DeviceAnalytics | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState("");
  const [typeFilter, setTypeFilter] = useState("");
  const [addOpen, setAddOpen] = useState(false);
  const [adding, setAdding] = useState(false);
  const [addError, setAddError] = useState("");
  const [success, setSuccess] = useState("");
  const [refreshKey, setRefreshKey] = useState(0);

  useEffect(() => {
    const controller = new AbortController();
    setLoading(true);
    setError("");
    void Promise.all([
      fetchInventory({ search, status: statusFilter, deviceType: typeFilter }, controller.signal),
      fetchAnalytics(controller.signal),
    ])
      .then(([[rows, totals], insights]) => {
      setDevices(rows);
      setSummary(totals);
      setAnalytics(insights);
      })
      .catch((reason: unknown) => {
        if (reason instanceof Error && reason.name !== "AbortError") {
          setError(reason.message);
        }
      })
      .finally(() => setLoading(false));
    return () => controller.abort();
  }, [search, statusFilter, typeFilter, refreshKey]);

  async function submitDevice(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const data = new FormData(form);
    setAdding(true);
    setAddError("");
    setSuccess("");
    try {
      await registerDevice({
        device_id: String(data.get("device_id")),
        name: String(data.get("name")),
        device_type: data.get("device_type") as Device["device_type"],
        ip_address: String(data.get("ip_address")),
      });
      form.reset();
      setAddOpen(false);
      setSuccess("Device registered successfully.");
      setRefreshKey((value) => value + 1);
    } catch (reason) {
      setAddError(reason instanceof Error ? reason.message : "Device registration failed.");
    } finally {
      setAdding(false);
    }
  }

  return (
    <main className="shell">
      <header className="topbar">
        <a className="brand" href="/" aria-label="NetPulse home">
          <span className="brand-mark" aria-hidden="true">N</span>
          <span>NETPULSE</span>
        </a>
        <div className="topbar-meta"><span className="live-dot" /> Operations overview</div>
      </header>

      <section className="page-heading">
        <div>
          <p className="eyebrow">NETWORK OPERATIONS / INVENTORY</p>
          <h1>Device overview</h1>
          <p className="lede">Live status across your monitored infrastructure.</p>
        </div>
        <div className="heading-actions">
          <button className="refresh-button" onClick={() => setRefreshKey((value) => value + 1)} disabled={loading}>
            {loading ? "Refreshing…" : "Refresh inventory"}
          </button>
          <button className="add-button" onClick={() => setAddOpen((open) => !open)}>+ Add device</button>
        </div>
      </section>

      <section className="metrics" aria-label="Device summary">
        <Metric label="Total devices" value={summary?.total_devices} tone="ink" />
        <Metric label="Online" value={summary?.online_count} tone="green" />
        <Metric label="Offline" value={summary?.offline_count} tone="coral" />
      </section>

      <section className="inventory-section">
        <div className="section-heading">
          <div><p className="eyebrow">ASSET REGISTER</p><h2>All devices</h2></div>
          <span className="row-count">{devices.length} records</span>
        </div>
        {addOpen && <form className="device-form" onSubmit={submitDevice}>
          <label>Device ID<input name="device_id" required maxLength={20} placeholder="RTR-501" /></label>
          <label>Device name<input name="name" required maxLength={100} placeholder="Branch router" /></label>
          <label>Type<select name="device_type" defaultValue="router"><option value="router">Router</option><option value="switch">Switch</option><option value="server">Server</option></select></label>
          <label>IP address<input name="ip_address" required type="text" inputMode="decimal" placeholder="192.168.10.1" pattern="^(?:25[0-5]|2[0-4][0-9]|1?[0-9]?[0-9])(?:\.(?:25[0-5]|2[0-4][0-9]|1?[0-9]?[0-9])){3}$" /></label>
          <button className="add-button" type="submit" disabled={adding}>{adding ? "Registering…" : "Register device"}</button>
          {addError && <p className="form-error" role="alert">{addError}</p>}
        </form>}
        <div className="filters" aria-label="Device filters">
          <label className="search-field"><span>Search</span><input value={search} onChange={(event) => setSearch(event.target.value)} placeholder="Name, device ID, or IP" /></label>
          <label>Status<select value={statusFilter} onChange={(event) => setStatusFilter(event.target.value)}><option value="">All statuses</option><option value="online">Online</option><option value="offline">Offline</option></select></label>
          <label>Device type<select value={typeFilter} onChange={(event) => setTypeFilter(event.target.value)}><option value="">All types</option><option value="router">Router</option><option value="switch">Switch</option><option value="server">Server</option></select></label>
          {(search || statusFilter || typeFilter) && <button className="clear-button" onClick={() => { setSearch(""); setStatusFilter(""); setTypeFilter(""); }}>Clear filters</button>}
        </div>
        {success && <div className="success-notice" role="status">{success}</div>}
        {error && <div className="notice" role="alert">{error}</div>}
        <div className="table-wrap">
          <table>
            <thead><tr><th>Device</th><th>Type</th><th>IP address</th><th>Status</th></tr></thead>
            <tbody>
              {devices.map((device) => (
                <tr key={device.device_id}>
                  <td><span className="device-name">{device.name}</span><span className="device-id">{device.device_id}</span></td>
                  <td className="capitalize">{device.device_type}</td>
                  <td className="mono">{device.ip_address}</td>
                  <td><span className={`status status-${device.status}`}><span />{device.status}</span></td>
                </tr>
              ))}
            </tbody>
          </table>
          {loading && devices.length === 0 && <p className="table-message">Loading inventory…</p>}
          {!loading && !error && devices.length === 0 && <p className="table-message">No devices match these filters.</p>}
        </div>
      </section>
      {analytics && <section className="analytics-section">
        <div className="section-heading"><div><p className="eyebrow">HEALTH SIGNALS</p><h2>Device analytics</h2></div><span className="row-count">{analytics.total_alerts} alerts recorded</span></div>
        <div className="analytics-grid">
          <article className="analytics-panel distribution-panel">
            <h3>Device status by type</h3>
            {(["router", "switch", "server"] as const).map((type) => {
              const online = analytics.devices_by_type_status.find((row) => row.device_type === type && row.status === "online")?.count ?? 0;
              const offline = analytics.devices_by_type_status.find((row) => row.device_type === type && row.status === "offline")?.count ?? 0;
              const total = online + offline;
              return <div className="distribution-row" key={type}>
                <div className="distribution-label"><span>{type}</span><span>{total}</span></div>
                <div className="bar-track" aria-label={`${online} online, ${offline} offline`}>
                  <span className="bar-online" style={{ width: `${total ? (online / total) * 100 : 0}%` }} />
                  <span className="bar-offline" style={{ width: `${total ? (offline / total) * 100 : 0}%` }} />
                </div>
              </div>;
            })}
            <div className="bar-legend"><span><i className="legend-online" />Online</span><span><i className="legend-offline" />Offline</span></div>
          </article>
          <article className="analytics-panel">
            <h3>Repeated alerts</h3>
            {analytics.repeated_alert_devices.length ? <ul className="alert-list">{analytics.repeated_alert_devices.map((row) => <li key={row.device_id}><span><strong>{row.name}</strong><small>{row.device_id}</small></span><b>{row.alert_count}</b></li>)}</ul> : <p className="analytics-empty">No devices have repeated alerts.</p>}
          </article>
          <article className="analytics-panel latest-panel">
            <h3>Latest alerts</h3>
            {analytics.latest_alerts.length ? <ul className="alert-list">{analytics.latest_alerts.map((row) => <li key={`${row.device_id}-${row.timestamp}`}><span><strong>{row.message}</strong><small>{row.device_name} · {row.device_id}</small></span><time>{new Date(row.timestamp).toLocaleString()}</time></li>)}</ul> : <p className="analytics-empty">No alerts recorded.</p>}
          </article>
        </div>
      </section>}
      <footer>NETPULSE <span>•</span> Inventory data supplied by FastAPI</footer>
    </main>
  );
}

function Metric({ label, value, tone }: { label: string; value?: number; tone: string }) {
  return <article className={`metric metric-${tone}`}><p>{label}</p><strong>{value ?? "—"}</strong></article>;
}