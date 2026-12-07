import { useEffect, useState } from "react";
import { fetchInventory, type Device, type DeviceSummary } from "./api";

export default function App() {
  const [devices, setDevices] = useState<Device[]>([]);
  const [summary, setSummary] = useState<DeviceSummary | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  async function loadInventory() {
    setLoading(true);
    setError("");
    try {
      const [rows, totals] = await fetchInventory();
      setDevices(rows);
      setSummary(totals);
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Unable to load inventory.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void loadInventory();
  }, []);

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
        <button className="refresh-button" onClick={() => void loadInventory()} disabled={loading}>
          {loading ? "Refreshing…" : "Refresh inventory"}
        </button>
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
          {!loading && !error && devices.length === 0 && <p className="table-message">No devices registered yet.</p>}
        </div>
      </section>
      <footer>NETPULSE <span>•</span> Inventory data supplied by FastAPI</footer>
    </main>
  );
}

function Metric({ label, value, tone }: { label: string; value?: number; tone: string }) {
  return <article className={`metric metric-${tone}`}><p>{label}</p><strong>{value ?? "—"}</strong></article>;
}