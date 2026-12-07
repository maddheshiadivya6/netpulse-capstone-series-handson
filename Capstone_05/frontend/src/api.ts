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

const apiBase = import.meta.env.VITE_API_URL ?? "http://127.0.0.1:8000";

export async function fetchInventory(): Promise<[Device[], DeviceSummary]> {
  const [devicesResponse, summaryResponse] = await Promise.all([
    fetch(`${apiBase}/devices`),
    fetch(`${apiBase}/devices/summary`),
  ]);
  if (!devicesResponse.ok || !summaryResponse.ok) {
    throw new Error("The NetPulse API could not load inventory.");
  }
  return [await devicesResponse.json(), await summaryResponse.json()];
}