export type Device = {
  device_id: string;
  name: string;
  device_type: "router" | "switch" | "server";
  ip_address: string;
  status: "online" | "offline";
};

export type DeviceSummary = {
  total_devices: number;
  online_count: number;
  offline_count: number;
  device_types: string[];
};

export type DeviceFilters = {
  search: string;
  status: string;
  deviceType: string;
};

export type DeviceAnalytics = {
  total_devices: number;
  online_devices: number;
  offline_devices: number;
  devices_by_type_status: { device_type: string; status: "online" | "offline"; count: number }[];
  total_alerts: number;
  alert_counts_per_device: { device_id: string; name: string; alert_count: number }[];
  repeated_alert_devices: { device_id: string; name: string; alert_count: number }[];
  latest_alerts: { device_id: string; device_name: string; message: string; timestamp: string }[];
};

const apiBase = import.meta.env.VITE_API_URL ?? "http://127.0.0.1:8000";

export async function fetchInventory(
  filters: DeviceFilters,
  signal: AbortSignal,
): Promise<[Device[], DeviceSummary]> {
  const query = new URLSearchParams();
  if (filters.search.trim()) query.set("search", filters.search.trim());
  if (filters.status) query.set("status", filters.status);
  if (filters.deviceType) query.set("device_type", filters.deviceType);
  const [devicesResponse, summaryResponse] = await Promise.all([
    fetch(`${apiBase}/devices?${query}`, { signal }),
    fetch(`${apiBase}/devices/summary`, { signal }),
  ]);
  if (!devicesResponse.ok || !summaryResponse.ok) {
    throw new Error("The NetPulse API could not load inventory.");
  }
  return [await devicesResponse.json(), await summaryResponse.json()];
}

export async function registerDevice(device: Omit<Device, "status">): Promise<Device> {
  const response = await fetch(`${apiBase}/devices`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ ...device, status: "online" }),
  });
  if (!response.ok) {
    const body = await response.json().catch(() => null) as { detail?: string } | null;
    throw new Error(body?.detail ?? "Device registration failed.");
  }
  return response.json();
}

export async function fetchAnalytics(signal: AbortSignal): Promise<DeviceAnalytics> {
  const response = await fetch(`${apiBase}/analytics/devices`, { signal });
  if (!response.ok) throw new Error("Device analytics could not be loaded.");
  return response.json();
}