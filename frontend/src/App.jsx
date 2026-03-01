import { useEffect, useMemo, useState } from "react";

const API_BASE = "http://localhost:8000";

// Shared helper to POST JSON payloads to the backend.
async function postJson(path, payload) {
  const res = await fetch(`${API_BASE}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  return res.json();
}

export default function App() {
  // Role selection drives the 3-sided marketplace UX panels.
  const [role, setRole] = useState("investor");

  // Demo state for founder credibility interaction.
  const [legalFlags, setLegalFlags] = useState(1);

  // Dashboard data loaded from backend analytics endpoints.
  const [survivability, setSurvivability] = useState(null);
  const [credibility, setCredibility] = useState(null);
  const [valuation, setValuation] = useState(null);
  const [inconsistency, setInconsistency] = useState(null);
  const [matchmaking, setMatchmaking] = useState(null);
  const [visibility, setVisibility] = useState([]);
  const [trends, setTrends] = useState([]);

  // Fetch all key analytics for the landing dashboard and refresh when demo input changes.
  useEffect(() => {
    async function loadData() {
      const [s, c, v, i, m, vis, demand] = await Promise.all([
        postJson("/api/analytics/survivability", {
          revenue: 220000,
          expenses: 162000,
          cash_reserves: 90000,
          debt: 60000,
          revenue_growth_pct: 14,
        }),
        postJson("/api/analytics/founder-credibility", {
          years_experience: 10,
          prior_exits: 1,
          legal_flags: legalFlags,
          tax_compliance_score: 87,
          identity_verification_score: 93,
        }),
        postJson("/api/analytics/valuation", {
          annual_revenue: 1100000,
          gross_margin_pct: 58,
          cogs: 220000,
          annual_growth_pct: 24,
          shares_outstanding: 900000,
        }),
        postJson("/api/analytics/inconsistencies", {
          reported_revenue_tax: 1012000,
          reported_revenue_bank: 989000,
          reported_revenue_statement: 1034000,
        }),
        postJson("/api/analytics/matchmaking", {
          investor_risk_tolerance: "medium",
          investor_ticket_size_k: 250,
          startup_risk_level: "medium",
          startup_capital_needed_k: 220,
          sector_alignment_score: 91,
        }),
        fetch(`${API_BASE}/api/analytics/visibility`).then((r) => r.json()),
        fetch(`${API_BASE}/api/analytics/market-demand`).then((r) => r.json()),
      ]);

      setSurvivability(s);
      setCredibility(c);
      setValuation(v);
      setInconsistency(i);
      setMatchmaking(m);
      setVisibility(vis.hot_now || []);
      setTrends(demand.trending_sectors || []);
    }

    loadData();
  }, [legalFlags]);

  // Top ticker text for investor-like live market feeling.
  const tickerText = useMemo(() => {
    if (!trends.length) return "Loading sector momentum...";
    return trends
      .map((t) => `${t.sector} ${t.change_pct > 0 ? "▲" : "▼"} ${Math.abs(t.change_pct)}%`)
      .join("   •   ");
  }, [trends]);

  return (
    <div className="app-shell">
      {/* Live-style stock/sector ticker */}
      <header className="ticker-bar">
        <div className="ticker-track">{tickerText}   •   {tickerText}</div>
      </header>

      <div className="layout">
        {/* Left navigation inspired by investing platforms */}
        <aside className="sidebar">
          <h1>Linkedge</h1>
          <p className="subtitle">From Networks to Net Worth</p>

          <div className="role-switcher">
            <button onClick={() => setRole("investor")} className={role === "investor" ? "active" : ""}>
              Investor
            </button>
            <button onClick={() => setRole("startup")} className={role === "startup" ? "active" : ""}>
              Startup
            </button>
            <button onClick={() => setRole("consumer")} className={role === "consumer" ? "active" : ""}>
              Consumer
            </button>
          </div>

          <nav>
            <a href="#">Dashboard</a>
            <a href="#">Discover Businesses</a>
            <a href="#">Messages</a>
            <a href="#">Financial Data Room</a>
            <a href="#">Favorites</a>
            <a href="#">Settings</a>
          </nav>
        </aside>

        <main className="content">
          {/* Summary panel for key metrics from platform intelligence engines */}
          <section className="card-grid">
            <MetricCard title="Quarterly Survivability" value={survivability?.survivability_score} detail={survivability?.risk_band} />
            <MetricCard title="Founder Credibility" value={credibility?.credibility_score} detail={credibility?.credibility_band} />
            <MetricCard title="Estimated Price / Share" value={valuation?.estimated_price_per_share} detail="valuation engine" prefix="$" />
            <MetricCard title="Match Score" value={matchmaking?.match_score} detail={matchmaking?.recommendation} />
          </section>

          {/* Founder credibility demo control requested by user */}
          <section className="panel">
            <h2>Founder Credibility Demo</h2>
            <p>
              Move legal/compliance flags to simulate profile changes and watch credibility score update instantly.
            </p>
            <label>
              Legal flags: <strong>{legalFlags}</strong>
            </label>
            <input
              type="range"
              min="0"
              max="8"
              value={legalFlags}
              onChange={(e) => setLegalFlags(Number(e.target.value))}
            />
          </section>

          {/* Role-based 3-sided marketplace experience section */}
          <section className="panel">
            {role === "investor" && (
              <>
                <h2>Investor Workspace</h2>
                <p>Recent views, business discovery, data & specifications, favorites/share, and contact workflows.</p>
                <input className="search" placeholder="Search startups, sectors, founders..." />
              </>
            )}

            {role === "startup" && (
              <>
                <h2>Startup Console</h2>
                <p>Message inbox, investor requests, profile views, interest rates, and traction statistics.</p>
                <input className="search" placeholder="Search investors or opportunities..." />
              </>
            )}

            {role === "consumer" && (
              <>
                <h2>Good morning 👋 Marketplace</h2>
                <p>Recommended products and deals from innovative verified businesses.</p>
                <input className="search" placeholder="Search products and offers..." />
              </>
            )}
          </section>

          {/* Visibility engine and consistency results */}
          <section className="split">
            <div className="panel">
              <h2>Visibility Engine: Hot Businesses</h2>
              <ul>
                {visibility.map((biz) => (
                  <li key={biz.name}>
                    <strong>{biz.name}</strong> · {biz.sector} · Traction {biz.traction}
                  </li>
                ))}
              </ul>
            </div>

            <div className="panel">
              <h2>Document Consistency Check</h2>
              <p>Variance: {inconsistency?.max_variance_pct}%</p>
              <p>Status: {inconsistency?.status}</p>
            </div>
          </section>
        </main>
      </div>
    </div>
  );
}

function MetricCard({ title, value, detail, prefix = "" }) {
  return (
    <article className="metric-card">
      <p>{title}</p>
      <h3>
        {prefix}
        {value ?? "--"}
      </h3>
      <small>{detail ?? "loading..."}</small>
    </article>
  );
}
