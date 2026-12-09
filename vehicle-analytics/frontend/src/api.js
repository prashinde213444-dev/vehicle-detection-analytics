async function get(path) {
  const response = await fetch(path);
  if (!response.ok) {
    throw new Error(`Request failed (${response.status})`);
  }
  return response.json();
}

export const getSummary = () => get("/api/analytics/summary");
export const getEvents = (limit = 20) => get(`/api/events?limit=${limit}&offset=0`);
export const getTimeseries = () => get("/api/analytics/timeseries?interval=hour");
