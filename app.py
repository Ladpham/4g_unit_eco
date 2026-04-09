import streamlit as st
import pandas as pd
import altair as alt
from datetime import date

# --------------------------------------------------
# CONFIG
# --------------------------------------------------
st.set_page_config(page_title="4G Capital Kuza — Unit Economics", layout="wide")
LOAN_TENURE_DAYS = 21  # KUZA ~3-week credit facility

# --------------------------------------------------
# PRESETS HISTORIQUES
# Source: 4G Capital Management Accounts Feb 2025 (Kenya KUZA)
#
# revenue_pct   = Revenue / Disbursements × 100 (take-rate on volume)
# direct_cost_pct = Provisioning / Disbursements × 100
# cadence       = avg loans per customer per month
# Disbursements = active_customers × alv_usd × cadence
#
# Feb-25: 5,440 customers × $297 × 1.5 = $2,427k ≈ actual $2,401k ✓
# Revenue $222k / $2,401k = 9.25% ✓
# Direct costs $98k / $2,401k = 4.1% ✓
# EBITDA $23k = GP $124k - Staff $53k - IT $27k - Other $24k + finance income $3k ✓
# --------------------------------------------------
PRESETS_BY_DATE = {
    date(2024, 9, 1): {
        "name": "Réel — Sep 2024",
        "revenue_pct": 6.8,
        "direct_cost_pct": 3.0,
        "npl_pct": 2.8,
        "collection_rate_pct": 97.0,
        "active_customers": 5200,
        "alv_usd": 275,
        "cadence_per_month": 1.8,
        "opex_staff_k": 90.0,
        "opex_tech_k": 27.0,
        "opex_other_k": 20.0,
        "finance_cost_k": 9.0,
    },
    date(2024, 12, 1): {
        "name": "Réel — Dec 2024",
        "revenue_pct": 8.5,
        "direct_cost_pct": 3.5,
        "npl_pct": 3.6,
        "collection_rate_pct": 96.4,
        "active_customers": 5600,
        "alv_usd": 311,
        "cadence_per_month": 1.7,
        "opex_staff_k": 95.0,
        "opex_tech_k": 27.0,
        "opex_other_k": 22.0,
        "finance_cost_k": 10.0,
    },
    date(2025, 1, 1): {
        "name": "Réel — Jan 2025",
        "revenue_pct": 10.1,
        "direct_cost_pct": 3.6,
        "npl_pct": 3.7,
        "collection_rate_pct": 96.3,
        "active_customers": 5497,
        "alv_usd": 290,
        "cadence_per_month": 1.6,
        "opex_staff_k": 94.0,
        "opex_tech_k": 27.0,
        "opex_other_k": 22.0,
        "finance_cost_k": 10.0,
    },
    date(2025, 2, 1): {
        "name": "Réel — Feb 2025",
        "revenue_pct": 9.2,   # Kenya: $222k / $2,401k; group = 8.7%
        "direct_cost_pct": 4.1,
        "npl_pct": 4.8,
        "collection_rate_pct": 95.2,
        "active_customers": 5440,
        "alv_usd": 297,
        "cadence_per_month": 1.5,
        "opex_staff_k": 53.0,
        "opex_tech_k": 27.0,
        "opex_other_k": 24.0,
        "finance_cost_k": 10.0,
    },
}

DEFAULT_DATE = date(2025, 2, 1)
HISTORY_DATES = [date(2024, 9, 1), date(2024, 12, 1), date(2025, 1, 1), date(2025, 2, 1)]

# --------------------------------------------------
# SCÉNARIOS RAPIDES
# --------------------------------------------------
SCENARIOS_PRESETS = {
    "Custom": None,
    "Réalité — Feb 2025": {
        "revenue_pct": 9.2,
        "direct_cost_pct": 4.1,
        "npl_pct": 4.8,
        "collection_rate_pct": 95.2,
        "active_customers": 5440,
        "alv_usd": 297,
        "cadence_per_month": 1.5,
        "opex_staff_k": 53.0,
        "opex_tech_k": 27.0,
        "opex_other_k": 24.0,
        "finance_cost_k": 10.0,
        "scenario_name_autofill": "Réalité — Feb 2025",
    },
    "Portfolio Sain — Q2 2025": {
        "revenue_pct": 9.5,
        "direct_cost_pct": 3.0,
        "npl_pct": 2.8,
        "collection_rate_pct": 97.0,
        "active_customers": 6500,
        "alv_usd": 310,
        "cadence_per_month": 1.7,
        "opex_staff_k": 60.0,
        "opex_tech_k": 27.0,
        "opex_other_k": 24.0,
        "finance_cost_k": 11.0,
        "scenario_name_autofill": "Portfolio Sain — Q2 2025",
    },
    "Scale Kenya — 2025": {
        "revenue_pct": 9.0,
        "direct_cost_pct": 3.0,
        "npl_pct": 3.0,
        "collection_rate_pct": 96.5,
        "active_customers": 9000,
        "alv_usd": 320,
        "cadence_per_month": 1.8,
        "opex_staff_k": 75.0,
        "opex_tech_k": 27.0,
        "opex_other_k": 25.0,
        "finance_cost_k": 15.0,
        "scenario_name_autofill": "Scale Kenya — 2025",
    },
    "Full Scale — All Markets": {
        "revenue_pct": 9.5,
        "direct_cost_pct": 2.8,
        "npl_pct": 2.5,
        "collection_rate_pct": 97.5,
        "active_customers": 15000,
        "alv_usd": 350,
        "cadence_per_month": 2.0,
        "opex_staff_k": 120.0,
        "opex_tech_k": 30.0,
        "opex_other_k": 35.0,
        "finance_cost_k": 25.0,
        "scenario_name_autofill": "Full Scale — All Markets",
    },
}


def apply_scenario_preset(name: str):
    preset = SCENARIOS_PRESETS.get(name)
    if not preset:
        return
    allowed = {
        "revenue_pct", "direct_cost_pct", "npl_pct", "collection_rate_pct",
        "active_customers", "alv_usd", "cadence_per_month",
        "opex_staff_k", "opex_tech_k", "opex_other_k", "finance_cost_k",
        "scenario_name_autofill",
    }
    for k, v in preset.items():
        if k in allowed:
            st.session_state[k] = v


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------
if "scenarios" not in st.session_state:
    st.session_state.scenarios = []
if "scenario_date" not in st.session_state:
    st.session_state.scenario_date = DEFAULT_DATE
if "last_loaded_date" not in st.session_state:
    st.session_state.last_loaded_date = None

for k, default_val in [
    ("revenue_pct", 9.2),
    ("direct_cost_pct", 4.1),
    ("npl_pct", 4.8),
    ("collection_rate_pct", 95.2),
    ("active_customers", 5440),
    ("alv_usd", 297),
    ("cadence_per_month", 1.5),
    ("opex_staff_k", 53.0),
    ("opex_tech_k", 27.0),
    ("opex_other_k", 24.0),
    ("finance_cost_k", 10.0),
]:
    if k not in st.session_state:
        st.session_state[k] = default_val


def apply_preset_for_date(d: date, force: bool = False):
    if d not in PRESETS_BY_DATE:
        return
    if (not force) and (st.session_state.last_loaded_date == d):
        return
    p = PRESETS_BY_DATE[d]
    for k in ["revenue_pct", "direct_cost_pct", "npl_pct", "collection_rate_pct",
              "active_customers", "alv_usd", "cadence_per_month",
              "opex_staff_k", "opex_tech_k", "opex_other_k", "finance_cost_k"]:
        if k in p:
            st.session_state[k] = float(p[k]) if k != "active_customers" else int(p[k])
    st.session_state["scenario_name_autofill"] = p.get("name", f"Preset – {d.isoformat()}")
    st.session_state.last_loaded_date = d


if "seeded_history" not in st.session_state:
    st.session_state.seeded_history = False

if not st.session_state.seeded_history:
    for d in HISTORY_DATES:
        p = PRESETS_BY_DATE[d]
        gm = p["revenue_pct"] - p["direct_cost_pct"]
        st.session_state.scenarios.append({
            "date": d, "name": p["name"], "gross_margin_on_disb_pct": gm,
        })
    st.session_state.seeded_history = True

apply_preset_for_date(st.session_state.scenario_date, force=False)

# --------------------------------------------------
# CSS  (4G Capital palette: orange #E8671B / navy #1A1F5E)
# --------------------------------------------------
st.markdown("""
<style>
div.block-container { padding-top: 2rem; padding-bottom: 1rem; }
.stSidebar > div:first-child { padding-top: 1rem; }
h1 { font-size: 1.25rem !important; font-weight: 800 !important; letter-spacing: -0.03em; margin-bottom: 0 !important; margin-top: 0 !important; }
h2, h3 { font-size: 0.9rem !important; font-weight: 700 !important; letter-spacing: -0.02em; margin-top: 0.5rem !important; }
p, li, .stMarkdown p { font-size: 12px !important; }
.stMetric label { font-size: 10px !important; text-transform: uppercase; letter-spacing: 0.04em; opacity: 0.6; }
.stMetric [data-testid="stMetricValue"] { font-size: 18px !important; font-weight: 800 !important; }

.kpi-card {
  border: 1px solid rgba(0,0,0,0.08);
  border-radius: 12px;
  padding: 12px 16px 10px 16px;
  background: white;
  text-align: center;
}
.kpi-card .kpi-label { font-size: 10px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.06em; opacity: 0.55; margin-bottom: 4px; }
.kpi-card .kpi-value { font-size: 22px; font-weight: 900; line-height: 1; color: #1A1F5E; }
.kpi-card .kpi-value.pos { color: #1B5A43; }
.kpi-card .kpi-value.neg { color: #C0392B; }
.kpi-card .kpi-sub { font-size: 10px; opacity: 0.5; margin-top: 3px; }
.kpi-card .kpi-sub2 { font-size: 10px; opacity: 0.35; margin-top: 1px; font-style: italic; }

.cm-equation {
  display: flex; align-items: center; gap: 6px;
  padding: 10px 14px;
  background: rgba(26,31,94,0.05);
  border-radius: 10px;
  font-size: 13px; font-weight: 700; flex-wrap: wrap; margin-top: 6px;
}
.cm-equation .rev { color: #1B5A43; }
.cm-equation .cost { color: #C0392B; }
.cm-equation .result { font-size: 15px; padding: 2px 10px; border-radius: 6px; background: rgba(26,31,94,0.10); color: #1A1F5E; }
.cm-equation .result.pos { background: rgba(27,90,67,0.12); color: #1B5A43; }
.cm-equation .result.neg { background: rgba(192,57,43,0.10); color: #C0392B; }

.wb-card {
  border: 1px solid rgba(0,0,0,0.09); border-radius: 12px;
  padding: 14px 16px 12px 16px; background: white; margin-bottom: 10px;
}
.section-label {
  font-size: 10px; font-weight: 700; text-transform: uppercase;
  letter-spacing: 0.07em; opacity: 0.45; margin-bottom: 8px;
}

.pnl-table { width: 100%; border-collapse: collapse; font-size: 12px; }
.pnl-table td { padding: 5px 10px; border-bottom: 1px solid rgba(0,0,0,0.06); }
.pnl-table td:last-child { text-align: right; font-weight: 600; font-variant-numeric: tabular-nums; }
.pnl-row-sub td { opacity: 0.70; font-size: 11px; }
.pnl-row-sub td:first-child { padding-left: 22px; }
.pnl-row-margin td {
  font-weight: 800; font-size: 12px;
  background: rgba(26,31,94,0.06);
  border-top: 1.5px solid rgba(26,31,94,0.20) !important;
  border-bottom: 1.5px solid rgba(26,31,94,0.20) !important;
  color: #1A1F5E;
}
.pnl-row-ebitda td {
  font-weight: 900; font-size: 13px;
  background: rgba(232,103,27,0.08);
  border-top: 2px solid rgba(232,103,27,0.30) !important;
  color: #E8671B;
  padding-top: 8px; padding-bottom: 8px;
}
.pnl-row-neg td:last-child { color: #C0392B; }
.pnl-row-pos td:last-child { color: #1B5A43; }

.narrative-box {
  border-left: 3px solid #1A1F5E;
  padding: 8px 14px;
  background: rgba(26,31,94,0.04);
  border-radius: 0 8px 8px 0;
  margin: 8px 0; font-size: 12px;
}
.narrative-box.orange { border-left-color: #E8671B; background: rgba(232,103,27,0.04); }
.narrative-box.green { border-left-color: #1B5A43; background: rgba(27,90,67,0.04); }
</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------
with st.sidebar:
    st.markdown("### 4G Capital")
    st.markdown("**Kuza** · Unit Economics")
    st.markdown("---")

    page = st.radio("", ["📊 Simulateur", "📖 Le modèle"], label_visibility="collapsed")

    if page == "📊 Simulateur":
        st.markdown("---")
        st.markdown('<div class="section-label">Scénario</div>', unsafe_allow_html=True)

        def _on_scenario_change():
            s = st.session_state["_scenario_select"]
            if s != "Custom":
                apply_scenario_preset(s)

        st.selectbox("", list(SCENARIOS_PRESETS.keys()), key="_scenario_select",
                     label_visibility="collapsed", on_change=_on_scenario_change)
        st.markdown("")

        st.markdown('<div class="section-label">Date de référence</div>', unsafe_allow_html=True)
        dcols = st.columns([0.65, 0.35])
        with dcols[0]:
            picked = st.date_input("", value=st.session_state.get("scenario_date", DEFAULT_DATE),
                                   label_visibility="collapsed")
            st.session_state["scenario_date"] = picked
            apply_preset_for_date(picked, force=False)
        with dcols[1]:
            if st.button("Today", use_container_width=True):
                st.session_state["scenario_date"] = DEFAULT_DATE
                apply_preset_for_date(DEFAULT_DATE, force=True)
                st.rerun()

        st.markdown("")
        st.markdown('<div class="section-label">Sauvegarder</div>', unsafe_allow_html=True)
        scenario_label = st.text_input("", value=st.session_state.get("scenario_name_autofill", "Scenario"),
                                       label_visibility="collapsed", placeholder="Nom du scénario")
        if st.button("💾 Sauvegarder", use_container_width=True, type="primary"):
            d = st.session_state["scenario_date"]
            rev = float(st.session_state["revenue_pct"])
            dc = float(st.session_state["direct_cost_pct"])
            gm_disb = rev - dc
            replaced = False
            for i, s in enumerate(st.session_state.scenarios):
                if s.get("date") == d:
                    st.session_state.scenarios[i] = {
                        "date": d, "name": scenario_label, "gross_margin_on_disb_pct": gm_disb,
                    }
                    replaced = True
                    break
            if not replaced:
                st.session_state.scenarios.append({
                    "date": d, "name": scenario_label, "gross_margin_on_disb_pct": gm_disb,
                })
            st.success("✓ Sauvegardé")

        if len(st.session_state.scenarios) > 0:
            st.markdown("---")
            st.markdown('<div class="section-label">Points sauvegardés</div>', unsafe_allow_html=True)
            for s in sorted(st.session_state.scenarios, key=lambda x: x["date"]):
                val = s["gross_margin_on_disb_pct"]
                color = "#1B5A43" if val >= 0 else "#C0392B"
                st.markdown(
                    f'<div style="font-size:11px; margin-bottom:3px;">'
                    f'<span style="opacity:0.5;">{s["date"].strftime("%b %y")}</span> '
                    f'<span style="font-weight:700; color:{color};">GM {val:+.2f}%</span> '
                    f'<span style="opacity:0.6;">{s["name"][:20]}</span></div>',
                    unsafe_allow_html=True,
                )
            if st.button("Effacer", use_container_width=True):
                st.session_state.scenarios = []
                st.session_state.seeded_history = False
                st.rerun()

# ==================================================
# PAGE 2 — LE MODÈLE
# ==================================================
if page == "📖 Le modèle":
    st.title("Le modèle économique de Kuza")
    st.markdown("---")

    st.subheader("🏗️ Qu'est-ce que Kuza ?")
    st.markdown("""
    <div class="narrative-box">
    Kuza est le produit B2B de <strong>4G Capital</strong> — une facilité de crédit court terme
    adressée aux <strong>distributeurs et grossistes</strong> (boissons alcoolisées, FMCG) en Kenya
    et Uganda. Les clients reçoivent une ligne de crédit renouvelable (~21 jours de tenure),
    rechargeable jusqu'à <strong>1.5–2× par mois</strong>.<br><br>
    <strong>Ce n'est pas du microcrédit individuel</strong> : les tickets sont plus élevés
    (ALV ~$297), la base est plus petite (~5,400 clients) mais le volume est significatif
    (~$2.4m/mois décaissés).
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")
    st.subheader("💰 La mécanique de revenus")
    col_a, col_b = st.columns([0.55, 0.45])
    with col_a:
        st.markdown("""
        **Revenu = % du volume décaissé à chaque cycle**

        Ticket moyen ~$297, tenure ~21 jours, ~1.5 cycles/mois par client.
        Take-rate ~9.2% du volume → **MRR ~$222k** sur $2.4m décaissés (Kenya).

        **Les 2 coûts qui érodent la marge brute :**
        - **Provisionnement (4.1%)** : write-offs + provisions sur portefeuille → cible <3%
        - **OpEx alloué (staff + IT)** : ~$104k/mois fixe → principal levier de scale
        """)
    with col_b:
        st.markdown("""
        <div class="narrative-box green">
        <strong>Données réelles Feb 2025 (Kenya Kuza)</strong><br><br>
        Disbursements : $2.4m | 5,440 clients actifs | ALV $297<br>
        Revenue : $222k (9.2%) | Direct costs : $98k (4.1%)<br>
        Gross Profit : $124k (56%) | NPL : 4.8%<br>
        EBITDA : $23k | Collections : 95.2%
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")
    st.subheader("🚀 Les 3 leviers")
    st.markdown("""
    | Levier | Impact | Timeline | Statut |
    |---|---|---|---|
    | **Réduction NPL** | Provisioning 4.1% → 3.0% → **+$26k/mois** | Q2 2025 | Collections intensifiées |
    | **Cadence** | 1.5 → 1.8 cycles → **+20% volume** sur même base | 3-6 mois | Dépend de la tenure ALV |
    | **Scale clients** | 5,440 → 9,000 actifs → EBITDA ×3 sur OpEx fixe | 2025 | Priorité croissance |

    **L'OpEx est quasi-fixe.** 5,440 → 9,000 clients = quasi même équipe. Le levier est là.
    """)

    st.markdown("---")
    st.subheader("🎯 Les 4 scénarios")
    s1, s2 = st.columns(2)
    with s1:
        st.markdown("""
        **Réalité Feb 2025** — $2.4m disbursed, GM 56%, EBITDA $23k (Kenya).
        NPL 4.8% est le principal drag — cadence revenue rate impact.

        **Portfolio Sain Q2 2025** — NPL cible 2.8%, revenue rate 9.5%,
        6,500 clients actifs. EBITDA ~$75k sur même OpEx structure.
        """)
    with s2:
        st.markdown("""
        **Scale Kenya 2025** — 9,000 clients, $5.2m/mois disbursed.
        EBITDA ~$155k avec OpEx légèrement supérieur ($127k). Levier d'échelle clair.

        **Full Scale All Markets** — 15,000 clients Kenya + Uganda mature.
        $10.5m/mois. EBITDA ~$500k/mois. OpEx $185k total.
        """)

    st.markdown("---")
    st.markdown("""
    <div class="narrative-box">
    <strong>Méthodologie</strong><br>
    Monthly Disbursements = Active Customers × ALV × Cadence |
    Revenue = Disbursements × revenue_rate% |
    Gross Profit = Revenue − Provisioning |
    EBITDA = Gross Profit − Staff OpEx − Tech OpEx − Other OpEx
    </div>
    """, unsafe_allow_html=True)

# ==================================================
# PAGE 1 — SIMULATEUR
# ==================================================
else:
    # -------- CALCULATIONS --------
    revenue_pct        = float(st.session_state["revenue_pct"])
    direct_cost_pct    = float(st.session_state["direct_cost_pct"])
    npl_pct            = float(st.session_state["npl_pct"])
    collection_rate    = float(st.session_state["collection_rate_pct"])
    active_customers   = int(st.session_state["active_customers"])
    alv_usd            = float(st.session_state["alv_usd"])
    cadence_per_month  = float(st.session_state["cadence_per_month"])
    opex_staff_k       = float(st.session_state["opex_staff_k"])
    opex_tech_k        = float(st.session_state["opex_tech_k"])
    opex_other_k       = float(st.session_state["opex_other_k"])
    finance_cost_k     = float(st.session_state["finance_cost_k"])

    monthly_disb_k     = active_customers * alv_usd * cadence_per_month / 1000
    monthly_rev_k      = monthly_disb_k * (revenue_pct / 100)
    direct_cost_k_val  = monthly_disb_k * (direct_cost_pct / 100)
    gross_profit_k     = monthly_rev_k - direct_cost_k_val
    gross_margin_rev_pct = (gross_profit_k / monthly_rev_k * 100) if monthly_rev_k > 0 else 0
    cm_on_disb_pct     = revenue_pct - direct_cost_pct  # % of disbursements

    total_opex_k       = opex_staff_k + opex_tech_k + opex_other_k
    ebitda_k           = gross_profit_k - total_opex_k
    net_profit_k       = ebitda_k - finance_cost_k

    annual_rev_k       = monthly_rev_k * 12
    nb_loans_per_month = active_customers * cadence_per_month
    rev_per_customer_k = monthly_rev_k / active_customers if active_customers > 0 else 0

    # CM cascade
    cm1_k = gross_profit_k                          # Revenue - Provisioning
    cm2_k = cm1_k - opex_staff_k                    # After staff
    ebitda_cascade_k = cm2_k - opex_tech_k - opex_other_k  # = ebitda_k

    # Break-even disbursements
    if cm_on_disb_pct > 0:
        be_disb_k = total_opex_k / (cm_on_disb_pct / 100)
    else:
        be_disb_k = float("inf")

    # -------- HEADER --------
    st.markdown(
        '<h1 style="margin-bottom:2px;">Unit Economics — 4G Capital · Kuza</h1>'
        '<p style="opacity:0.45; font-size:11px; margin-top:0;">Credit facility B2B · Kenya (primary) · Données réelles Feb 2025</p>',
        unsafe_allow_html=True,
    )

    # -------- KPI BAR --------
    k1, k2, k3, k4, k5 = st.columns(5)
    gm_cls  = "pos" if gross_margin_rev_pct >= 50 else "neg"
    eb_cls  = "pos" if ebitda_k >= 0 else "neg"

    with k1:
        st.markdown(f"""
        <div class="kpi-card">
          <div class="kpi-label">Disbursements</div>
          <div class="kpi-value">{monthly_disb_k:,.0f}<span style="font-size:13px;"> k$</span></div>
          <div class="kpi-sub">{active_customers:,} clients · ALV ${alv_usd:.0f}</div>
          <div class="kpi-sub2">{cadence_per_month:.1f}× cadence/mois</div>
        </div>""", unsafe_allow_html=True)

    with k2:
        st.markdown(f"""
        <div class="kpi-card">
          <div class="kpi-label">Revenue MRR</div>
          <div class="kpi-value">{monthly_rev_k:,.0f}<span style="font-size:13px;"> k$</span></div>
          <div class="kpi-sub">{revenue_pct:.2f}% take-rate</div>
          <div class="kpi-sub2">ARR {annual_rev_k:,.0f} k$</div>
        </div>""", unsafe_allow_html=True)

    with k3:
        st.markdown(f"""
        <div class="kpi-card">
          <div class="kpi-label">Gross Profit</div>
          <div class="kpi-value {gm_cls}">{gross_profit_k:,.0f}<span style="font-size:13px;"> k$</span></div>
          <div class="kpi-sub">{gross_margin_rev_pct:.1f}% gross margin</div>
          <div class="kpi-sub2">CM sur disb : {cm_on_disb_pct:+.2f}%</div>
        </div>""", unsafe_allow_html=True)

    with k4:
        st.markdown(f"""
        <div class="kpi-card">
          <div class="kpi-label">EBITDA</div>
          <div class="kpi-value {eb_cls}">{ebitda_k:+,.0f}<span style="font-size:13px;"> k$</span></div>
          <div class="kpi-sub">opex total {total_opex_k:,.0f} k$</div>
          <div class="kpi-sub2">net {net_profit_k:+,.0f} k$ après finance</div>
        </div>""", unsafe_allow_html=True)

    with k5:
        npl_cls = "pos" if npl_pct < 3.0 else ("" if npl_pct < 4.0 else "neg")
        coll_cls = "pos" if collection_rate >= 97 else ("" if collection_rate >= 95 else "neg")
        st.markdown(f"""
        <div class="kpi-card">
          <div class="kpi-label">Portfolio Quality</div>
          <div class="kpi-value {npl_cls}">{npl_pct:.1f}<span style="font-size:13px;">% NPL</span></div>
          <div class="kpi-sub">{collection_rate:.1f}% collection rate</div>
          <div class="kpi-sub2">{nb_loans_per_month:,.0f} prêts/mois</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<div style='margin-top:12px;'></div>", unsafe_allow_html=True)

    # -------- TABS --------
    tab_sim, tab_pnl, tab_evol = st.tabs(["⚙️ Simulation", "📊 P&L cascade", "📈 Évolution"])

    # ==================================================
    # TAB 1 — SIMULATION
    # ==================================================
    with tab_sim:
        inp_col, out_col = st.columns([0.52, 0.48], gap="large")

        with inp_col:
            # Section 1: Revenue & Cost rates
            st.markdown('<div class="section-label">Taux — % du volume décaissé</div>', unsafe_allow_html=True)
            r1c1, r1c2 = st.columns(2, gap="medium")
            with r1c1:
                st.slider("Take-rate / Revenue (%)", 4.0, 15.0, step=0.1, key="revenue_pct",
                          help="Intérêts + pénalités / disbursements. Jan-25 : 10.1% | Feb-25 : 9.2%")
                st.caption("Réel Feb 2025 : 9.2% | Jan : 10.1% | Sep-24 : 6.8%")
                st.slider("NPL (%)", 0.0, 10.0, step=0.1, key="npl_pct",
                          help="Non-performing loans. Portfolio quality KPI.")
                st.caption("Réel Feb : 4.8% | Jan : 3.7% | cible <3%")
            with r1c2:
                st.slider("Provisionnement / Direct cost (%)", 0.0, 8.0, step=0.1, key="direct_cost_pct",
                          help="Write-offs + provisions / disbursements. Réel : 4.1%")
                st.caption("Réel Feb : 4.1% | cible <3.0%")
                st.slider("Collection rate (%)", 85.0, 99.9, step=0.1, key="collection_rate_pct",
                          help="Overall collection rate. Feb : 95.2%, OTC : 89.4%")
                st.caption("Overall : 95.2% | On-time : 89.4%")

            # CM equation
            cm_cls2 = "pos" if cm_on_disb_pct >= 0 else "neg"
            st.markdown(f"""
            <div class="cm-equation">
              <span class="rev">+{revenue_pct:.2f}%</span>
              <span style="opacity:0.4;">−</span>
              <span class="cost">{direct_cost_pct:.2f}%</span>
              <span style="opacity:0.4;">=</span>
              <span class="result {cm_cls2}">CM {cm_on_disb_pct:+.2f}% sur disb.</span>
              <span style="opacity:0.35; font-size:11px;">= {gross_margin_rev_pct:.1f}% gross margin</span>
            </div>
            """, unsafe_allow_html=True)
            st.divider()

            # Section 2: Volume drivers
            st.markdown('<div class="section-label">Volume &amp; portefeuille</div>', unsafe_allow_html=True)
            v1, v2, v3 = st.columns(3, gap="small")
            with v1:
                st.slider("Clients actifs", 1000, 30000, step=100, key="active_customers")
                st.caption("Réel Feb : 5,440")
            with v2:
                st.slider("ALV moyen ($)", 50, 1000, step=10, key="alv_usd")
                st.caption("Réel Feb : $297")
            with v3:
                st.slider("Cadence / mois", 0.5, 4.0, step=0.1, key="cadence_per_month")
                st.caption("Réel Feb : 1.5 | Jan : 1.6")

            st.markdown(f"""
            <div style="font-size:11px; padding:7px 10px; background:rgba(26,31,94,0.04);
                        border-radius:8px; margin-top:4px;">
              {active_customers:,} clients × ${alv_usd:.0f} × {cadence_per_month:.1f} =
              <strong>{monthly_disb_k:,.0f} k$/mois</strong>
              ({nb_loans_per_month:,.0f} prêts)
            </div>
            """, unsafe_allow_html=True)
            st.divider()

            # Section 3: OpEx
            st.markdown('<div class="section-label">OpEx mensuel (k$) — alloués Kuza Kenya</div>', unsafe_allow_html=True)
            p1, p2, p3 = st.columns(3, gap="small")
            with p1:
                st.slider("Staff (k$)", 0.0, 300.0, step=1.0, key="opex_staff_k")
                st.caption("Réel : $53k")
            with p2:
                st.slider("Tech / IT (k$)", 0.0, 100.0, step=1.0, key="opex_tech_k")
                st.caption("Réel : $27k")
            with p3:
                st.slider("Other OpEx (k$)", 0.0, 100.0, step=1.0, key="opex_other_k")
                st.caption("Mktg+Travel+Comm+Pro : $24k")
            st.slider("Finance cost (k$/mois)", 0.0, 50.0, step=0.5, key="finance_cost_k")
            st.caption(f"Réel : $10k | Total OpEx : {total_opex_k:,.0f} k$")

        # ---- OUTPUTS --------
        with out_col:
            st.markdown('<div class="section-label" style="margin-bottom:14px;">P&L cascade</div>', unsafe_allow_html=True)
            cascade_data_sim = pd.DataFrame({
                "Étape": ["Gross Profit", "After Staff", "EBITDA"],
                "Valeur": [cm1_k, cm2_k, ebitda_cascade_k],
                "c": ["pos" if v >= 0 else "neg" for v in [cm1_k, cm2_k, ebitda_cascade_k]],
            })
            cs_sim = alt.Scale(domain=["pos", "neg"], range=["#1A1F5E", "#F83131"])
            casc_bar_sim = (
                alt.Chart(cascade_data_sim)
                .mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6,
                          cornerRadiusBottomLeft=6, cornerRadiusBottomRight=6)
                .encode(
                    x=alt.X("Étape:N", sort=["Gross Profit", "After Staff", "EBITDA"],
                            title=None, axis=alt.Axis(labelFontSize=13, labelPadding=6)),
                    y=alt.Y("Valeur:Q", title="k$", axis=alt.Axis(labelFontSize=11)),
                    color=alt.Color("c:N", scale=cs_sim, legend=None),
                    tooltip=[alt.Tooltip("Étape:N"), alt.Tooltip("Valeur:Q", format=",.1f", title="k$")],
                )
            )
            casc_lbl_sim = (
                alt.Chart(cascade_data_sim)
                .mark_text(dy=-14, fontSize=13, fontWeight="bold", color="#333")
                .encode(
                    x=alt.X("Étape:N", sort=["Gross Profit", "After Staff", "EBITDA"]),
                    y="Valeur:Q",
                    text=alt.Text("Valeur:Q", format=".1f"),
                )
            )
            st.altair_chart(
                (casc_bar_sim + casc_lbl_sim).properties(height=220),
                use_container_width=True,
            )

            # Portfolio quality metrics
            st.markdown('<div class="section-label" style="margin-bottom:10px;">Portfolio & clients</div>', unsafe_allow_html=True)
            rr1, rr2, rr3 = st.columns(3)
            with rr1:
                st.metric("Clients actifs", f"{active_customers:,}", delta=f"ALV ${alv_usd:.0f}")
            with rr2:
                st.metric("Rev / client / mois", f"${rev_per_customer_k*1000:.0f}")
            with rr3:
                st.metric("Gross Margin", f"{gross_margin_rev_pct:.1f}%")

            st.markdown("<div style='margin-top:8px;'></div>", unsafe_allow_html=True)

            # Break-even bar
            if cm_on_disb_pct > 0 and be_disb_k < float("inf"):
                ratio = monthly_disb_k / be_disb_k if be_disb_k > 0 else 0
                bar_pct = min(100, ratio * 100)
                bar_color = "#1B5A43" if ratio >= 1.0 else "#1A1F5E"
                st.markdown(
                    '<div class="section-label" style="margin-bottom:10px;">Progression vers le break-even</div>',
                    unsafe_allow_html=True,
                )
                st.markdown(f"""
                <div style="background:rgba(0,0,0,0.07); border-radius:8px; height:14px; overflow:hidden;">
                  <div style="width:{bar_pct:.1f}%; height:100%; background:{bar_color}; border-radius:8px;"></div>
                </div>
                <div style="display:flex; justify-content:space-between; align-items:baseline;
                            margin-top:10px; font-size:12px;">
                  <span style="font-size:20px; font-weight:900; color:{bar_color}; line-height:1;">{bar_pct:.0f}%</span>
                  <span style="opacity:0.7;">
                    <strong>{monthly_disb_k:,.0f} k$</strong> actuel
                    &nbsp;→&nbsp;
                    cible <strong>{be_disb_k:,.0f} k$</strong> disbursed
                  </span>
                </div>
                <div style="font-size:10px; opacity:0.4; margin-top:6px;">
                  = {be_disb_k/alv_usd/cadence_per_month:,.0f} clients actifs nécessaires à paramètres constants
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(
                    '<div style="font-size:11px; color:#C0392B; padding:10px 14px; '
                    'background:rgba(192,57,43,0.06); border-radius:8px;">'
                    '⚠️ CM négative — provisionnement > take-rate</div>',
                    unsafe_allow_html=True,
                )

    # ==================================================
    # TAB 2 — P&L
    # ==================================================
    with tab_pnl:
        def color_val(v):
            c = "#1B5A43" if v >= 0 else "#C0392B"
            return f'<span style="color:{c}; font-weight:700;">{v:+,.1f} k$</span>'
        def neutral_val(v):
            return f'<span style="font-weight:600;">{v:,.1f} k$</span>'

        tbl_col, chart_col = st.columns([0.50, 0.50], gap="large")

        with tbl_col:
            st.markdown('<div class="section-label">P&L mensuelle Kuza</div>', unsafe_allow_html=True)
            st.markdown(f"""
            <table class="pnl-table">
              <tr><td><b>Revenue</b> <span style="opacity:0.4;">({revenue_pct:.2f}% × {monthly_disb_k:,.0f} k$)</span></td><td>{neutral_val(monthly_rev_k)}</td></tr>
              <tr class="pnl-row-sub"><td>↳ Provisionnement / Write-offs</td><td>{color_val(-direct_cost_k_val)}</td></tr>
              <tr class="pnl-row-margin"><td>Gross Profit <span style="opacity:0.5;">({gross_margin_rev_pct:.1f}%)</span></td><td>{color_val(cm1_k)}</td></tr>
              <tr class="pnl-row-sub"><td>↳ Staff cost <span style="opacity:0.5;">(alloué Kuza)</span></td><td>{color_val(-opex_staff_k)}</td></tr>
              <tr class="pnl-row-margin"><td>CM 2 — après staff</td><td>{color_val(cm2_k)}</td></tr>
              <tr class="pnl-row-sub"><td>↳ Tech / IT</td><td>{color_val(-opex_tech_k)}</td></tr>
              <tr class="pnl-row-sub"><td>↳ Other OpEx (mktg, travel, comm...)</td><td>{color_val(-opex_other_k)}</td></tr>
              <tr class="pnl-row-ebitda"><td>EBITDA</td><td>{color_val(ebitda_k)}</td></tr>
              <tr class="pnl-row-sub"><td>↳ Finance cost (dette)</td><td>{color_val(-finance_cost_k)}</td></tr>
              <tr style="font-weight:900;"><td>Net Profit avant impôts</td><td>{color_val(net_profit_k)}</td></tr>
            </table>
            """, unsafe_allow_html=True)

            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown('<div class="section-label">Ratios clés</div>', unsafe_allow_html=True)
            st.markdown(f"""
            <table class="pnl-table">
              <tr><td>Disbursements</td><td><span style="font-weight:600;">{monthly_disb_k:,.0f} k$/mois</span></td></tr>
              <tr><td>Revenue rate</td><td><span style="font-weight:600;">{revenue_pct:.2f}%</span></td></tr>
              <tr><td>Provisioning rate</td><td><span style="font-weight:600;">{direct_cost_pct:.2f}%</span></td></tr>
              <tr><td>CM sur disbursements</td><td><span style="font-weight:700; color:{'#1B5A43' if cm_on_disb_pct>0 else '#C0392B'};">{cm_on_disb_pct:+.2f}%</span></td></tr>
              <tr><td>Gross Margin (sur revenue)</td><td><span style="font-weight:600;">{gross_margin_rev_pct:.1f}%</span></td></tr>
              <tr><td>NPL</td><td><span style="font-weight:600; color:{'#1B5A43' if npl_pct<3 else '#C0392B'};">{npl_pct:.1f}%</span></td></tr>
              <tr><td>Collection rate</td><td><span style="font-weight:600;">{collection_rate:.1f}%</span></td></tr>
            </table>
            """, unsafe_allow_html=True)

        with chart_col:
            eb_color = "#1B5A43" if ebitda_k >= 0 else "#C0392B"
            st.markdown(f"""
            <div style="text-align:center; padding:20px; border:2px solid {eb_color};
                        border-radius:14px; background:{'rgba(27,90,67,0.06)' if ebitda_k >= 0 else 'rgba(192,57,43,0.06)'};
                        margin-bottom:16px;">
              <div style="font-size:11px; font-weight:700; text-transform:uppercase;
                          letter-spacing:0.06em; opacity:0.55; margin-bottom:6px;">EBITDA / mois</div>
              <div style="font-size:36px; font-weight:900; color:{eb_color}; line-height:1;">
                {ebitda_k:+,.1f} k$
              </div>
              <div style="font-size:11px; opacity:0.5; margin-top:6px;">
                {active_customers:,} clients · ${alv_usd:.0f} ALV · {cadence_per_month:.1f}× cadence
              </div>
            </div>
            """, unsafe_allow_html=True)

            # Waterfall per disbursement %
            st.markdown('<div class="section-label">Décomposition par $ décaissé (%)</div>', unsafe_allow_html=True)
            wf_steps  = ["Take-rate", "Provision.", "CM brute"]
            wf_values = [revenue_pct, -direct_cost_pct, cm_on_disb_pct]
            wf_starts, wf_ends, running = [], [], 0.0
            for v in wf_values[:-1]:
                wf_starts.append(running); running += v; wf_ends.append(running)
            wf_starts.append(0.0); wf_ends.append(cm_on_disb_pct)
            wf_df = pd.DataFrame({
                "step": wf_steps, "value": wf_values,
                "start": wf_starts, "end": wf_ends,
                "type": ["positive", "negative", "total"],
            })
            wf_cs = alt.Scale(domain=["positive", "negative", "total"], range=["#1B5A43", "#F83131", "#1A1F5E"])
            wf_bar = (
                alt.Chart(wf_df).mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4,
                                          cornerRadiusBottomLeft=4, cornerRadiusBottomRight=4)
                .encode(
                    x=alt.X("step:N", sort=wf_steps, title=None, axis=alt.Axis(labelFontSize=11, labelPadding=6)),
                    y=alt.Y("start:Q", axis=alt.Axis(title="%", labelFontSize=10)),
                    y2="end:Q",
                    color=alt.Color("type:N", scale=wf_cs, legend=None),
                    tooltip=[alt.Tooltip("step:N"), alt.Tooltip("value:Q", format=".2f", title="%")],
                )
            )
            wf_lbl = (
                alt.Chart(wf_df).mark_text(dy=-13, fontSize=12, fontWeight="bold", color="#333")
                .encode(
                    x=alt.X("step:N", sort=wf_steps), y="end:Q",
                    text=alt.Text("value:Q", format="+.2f"),
                )
            )
            st.altair_chart((wf_bar + wf_lbl).properties(height=220), use_container_width=True)

    # ==================================================
    # TAB 3 — ÉVOLUTION
    # ==================================================
    with tab_evol:
        if len(st.session_state.scenarios) > 1:
            scen_df = pd.DataFrame(st.session_state.scenarios).sort_values("date")
            scen_df["date_str"] = scen_df["date"].apply(lambda d: d.strftime("%b %Y"))
            scen_df["gm_fmt"] = scen_df["gross_margin_on_disb_pct"].apply(lambda v: f"{v:+.2f}%")

            st.markdown('<div class="section-label">Évolution CM sur disbursements (revenue rate − provisioning)</div>', unsafe_allow_html=True)
            line_chart = (
                alt.Chart(scen_df)
                .mark_line(point=alt.OverlayMarkDef(size=80), strokeWidth=2.5, color="#E8671B")
                .encode(
                    x=alt.X("date_str:N", sort=list(scen_df["date_str"]), title=None,
                            axis=alt.Axis(labelFontSize=12)),
                    y=alt.Y("gross_margin_on_disb_pct:Q", title="CM sur disb (%)",
                            scale=alt.Scale(zero=False), axis=alt.Axis(labelFontSize=11)),
                    tooltip=[
                        alt.Tooltip("name:N", title="Scénario"),
                        alt.Tooltip("gross_margin_on_disb_pct:Q", format=".2f", title="CM %"),
                    ],
                )
            )
            labels_chart = (
                alt.Chart(scen_df).mark_text(dy=-14, fontSize=11, fontWeight="bold", color="#E8671B")
                .encode(
                    x=alt.X("date_str:N", sort=list(scen_df["date_str"])),
                    y="gross_margin_on_disb_pct:Q",
                    text="gm_fmt:N",
                )
            )
            st.altair_chart((line_chart + labels_chart).properties(height=280), use_container_width=True)

            st.markdown('<div class="section-label">Points enregistrés</div>', unsafe_allow_html=True)
            display_df = scen_df[["date_str", "name", "gross_margin_on_disb_pct"]].copy()
            display_df.columns = ["Date", "Label", "CM on Disb %"]
            display_df["CM on Disb %"] = display_df["CM on Disb %"].apply(lambda v: f"{v:+.2f}%")
            st.dataframe(display_df, use_container_width=True, hide_index=True)
        else:
            st.markdown("""
            <div style="text-align:center; padding:60px 20px; opacity:0.4;">
              <div style="font-size:32px;">📈</div>
              <div style="font-size:13px; margin-top:8px;">
                Sauvegarde des scénarios via la sidebar pour voir l'évolution dans le temps.
              </div>
            </div>
            """, unsafe_allow_html=True)
