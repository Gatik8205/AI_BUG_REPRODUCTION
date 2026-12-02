const BASE = "/api";

async function post(endpoint, body) {
  const res = await fetch(`${BASE}${endpoint}`, {
    method:  "POST",
    headers: { "Content-Type": "application/json" },
    body:    JSON.stringify(body),
  });
  if (!res.ok) throw new Error(`API error ${res.status}`);
  return res.json();
}

async function get(endpoint) {
  const res = await fetch(`${BASE}${endpoint}`);
  if (!res.ok) throw new Error(`API error ${res.status}`);
  return res.json();
}

export const api = {
  models:    ()                      => get("/models"),
  analyze:   (code, language)        => post("/analyze",   { code, language }),
  reproduce: (code, language)        => post("/reproduce",  { code, language }),
  fix:       (code, language, bugs, model)  => post("/fix",        { code, language, bugs, model }),
  testgen:   (code, language, model)        => post("/testgen",    { code, language, model }),
  history:   (page = 1)              => get(`/history?page=${page}&limit=10`),
  deleteReport: async (id) => {
    const res = await fetch(`${BASE}/history/${id}`, { method: "DELETE" });
    if (!res.ok) throw new Error(`API error ${res.status}`);
    return res.json();
  },
};
