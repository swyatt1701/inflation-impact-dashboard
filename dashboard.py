import os
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from sqlalchemy import create_engine
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(
    page_title="Inflation's Impact on American Workers",
    page_icon="💰",
    layout="wide"
)

# Neon enging connection
engine = create_engine(os.getenv('NEON_URL'))

"""
# locaL machine engine connection
engine = create_engine(
    f"postgresql+psycopg2://azazel:{os.getenv('DB_PASSWORD')}@localhost/fed_returns"
)
"""
@st.cache_data
def load_savings_data():
    return pd.read_sql("""
        SELECT date, fed_funds_rate, cpi, inflation_yoy,
               real_return_fed_funds, real_return_cd,
               real_return_treasury, cd_6month, treasury_10yr
        FROM monthly_metrics
        ORDER BY date
    """, engine, parse_dates=['date'])

@st.cache_data
def load_minwage_federal():
    return pd.read_sql("""
        SELECT 
            EXTRACT(YEAR FROM m.date)::int AS year,
            ROUND(AVG(m.cpi)::numeric, 4) AS avg_cpi,
            MIN(s.min_wage) AS min_wage,
            ROUND((MIN(s.min_wage) / AVG(m.cpi))::numeric * 100, 4) AS real_wage_indexed
        FROM monthly_metrics m
        INNER JOIN state_minimum_wage s ON m.date = s.date
        WHERE s.state_code = 'US'
        GROUP BY EXTRACT(YEAR FROM m.date)
        ORDER BY year ASC
    """, engine)

@st.cache_data
def load_minwage_states():
    return pd.read_sql("""
        SELECT 
            EXTRACT(YEAR FROM m.date)::int AS year,
            s.state,
            s.state_code,
            MIN(s.min_wage) AS min_wage,
            ROUND(AVG(m.cpi)::numeric, 4) AS avg_cpi,
            ROUND((MIN(s.min_wage) / AVG(m.cpi))::numeric * 100, 4) AS real_wage_indexed,
            bool_or(s.uses_federal_rate) AS uses_federal_rate
        FROM monthly_metrics m
        INNER JOIN state_minimum_wage s ON m.date = s.date
        WHERE s.state_code != 'US'
        GROUP BY EXTRACT(YEAR FROM m.date), s.state, s.state_code
        ORDER BY s.state, year ASC
    """, engine)

savings_df = load_savings_data()
federal_df = load_minwage_federal()
states_df = load_minwage_states()

# ── Title ──────────────────────────────────────────────────────────────
st.title("Inflation's Impact on American Workers")
st.markdown("Exploring real returns on savings and the purchasing power of minimum wage, 1938–2026")

# ── Tabs ───────────────────────────────────────────────────────────────
tab1, tab2 = st.tabs(["💰 Savings & Interest Rates", "💵 Minimum Wage"])

# ══════════════════════════════════════════════════════════════════════
with tab1:
    st.header("Has Keeping Money in the Bank Been a Successful Wealth Growth Tool?")

    min_year = int(savings_df['date'].dt.year.min())
    max_year = int(savings_df['date'].dt.year.max())

    year_range = st.slider(
        "Select year range",
        min_value=min_year,
        max_value=max_year,
        value=(min_year, max_year),
        key="savings_slider"
    )

    mask = (
        (savings_df['date'].dt.year >= year_range[0]) &
        (savings_df['date'].dt.year <= year_range[1])
    )
    filtered = savings_df[mask]

    col1, col2, col3 = st.columns(3)
    with col1:
        avg_real = filtered['real_return_fed_funds'].mean()
        st.metric("Avg Real Return (Fed Funds)", f"{avg_real:.2f}%")
    with col2:
        pct_negative = (filtered['real_return_fed_funds'] < 0).mean() * 100
        st.metric("Months with Negative Real Return", f"{pct_negative:.1f}%")
    with col3:
        worst = filtered['real_return_fed_funds'].min()
        st.metric("Worst Single Month", f"{worst:.2f}%")

    fig = px.line(
        filtered,
        x='date',
        y=['fed_funds_rate', 'inflation_yoy', 'real_return_fed_funds'],
        title="Fed Funds Rate vs Inflation vs Real Return",
        labels={'value': 'Percent (%)', 'date': 'Date', 'variable': 'Series'},
        color_discrete_map={
            'fed_funds_rate': '#2196F3',
            'inflation_yoy': '#F44336',
            'real_return_fed_funds': '#4CAF50'
        }
    )
    fig.add_hline(y=0, line_dash="dash", line_color="gray", opacity=0.5)
    st.plotly_chart(fig, use_container_width=True)

    cd_data = filtered[filtered['cd_6month'].notna()]
    if len(cd_data) > 0:
        fig2 = px.line(
            cd_data,
            x='date',
            y=['cd_6month', 'real_return_cd'],
            title="6-Month CD Rate vs Real CD Return",
            labels={'value': 'Percent (%)', 'date': 'Date', 'variable': 'Series'}
        )
        fig2.add_hline(y=0, line_dash="dash", line_color="gray", opacity=0.5)
        st.plotly_chart(fig2, use_container_width=True)

    st.caption("""
        **Methodology:** Real return = nominal rate − year-over-year CPI inflation.
        Fed funds rate used as proxy for deposit rates. Savings account national rate
        only available from 2021; 6-month CD rate available 1964–2013.
        Data source: Federal Reserve Economic Data (FRED), St. Louis Fed.
    """)

# ══════════════════════════════════════════════════════════════════════
with tab2:
    st.header("Has Minimum Wage Kept Pace with Inflation?")

    min_year_mw = int(federal_df['year'].min())
    max_year_mw = int(federal_df['year'].max())

    year_range_mw = st.slider(
        "Select year range",
        min_value=min_year_mw,
        max_value=max_year_mw,
        value=(min_year_mw, max_year_mw),
        key="minwage_slider"
    )

    fed_filtered = federal_df[
        (federal_df['year'] >= year_range_mw[0]) &
        (federal_df['year'] <= year_range_mw[1])
    ]

    col1, col2, col3 = st.columns(3)
    with col1:
        peak = fed_filtered['real_wage_indexed'].max()
        peak_year = fed_filtered.loc[fed_filtered['real_wage_indexed'].idxmax(), 'year']
        st.metric("Peak Real Value", f"{peak:.2f}", f"in {peak_year}")
    with col2:
        current = fed_filtered['real_wage_indexed'].iloc[-1]
        st.metric("Current Real Value", f"{current:.2f}")
    with col3:
        pct_change = ((current - peak) / peak) * 100
        st.metric("Change from Peak", f"{pct_change:.1f}%")

    fig3 = px.line(
        fed_filtered,
        x='year',
        y=['min_wage', 'real_wage_indexed'],
        title="Federal Minimum Wage: Nominal vs Real Purchasing Power",
        labels={'value': 'Value', 'year': 'Year', 'variable': 'Series'},
        color_discrete_map={
            'min_wage': '#2196F3',
            'real_wage_indexed': '#FF9800'
        }
    )
    st.plotly_chart(fig3, use_container_width=True)

    st.subheader("Compare States")
    all_states = sorted(states_df['state'].unique().tolist())
    default_states = ['Illinois', 'California', 'Texas', 'New York', 'Florida']
    selected_states = st.multiselect(
        "Select states to compare",
        options=all_states,
        default=default_states
    )

    if selected_states:
        state_filtered = states_df[
            (states_df['state'].isin(selected_states)) &
            (states_df['year'] >= year_range_mw[0]) &
            (states_df['year'] <= year_range_mw[1])
        ]

        fig4 = px.line(
            state_filtered,
            x='year',
            y='real_wage_indexed',
            color='state',
            title="Real Minimum Wage Purchasing Power by State",
            labels={
                'real_wage_indexed': 'Real Value (CPI Indexed)',
                'year': 'Year',
                'state': 'State'
            }
        )
        st.plotly_chart(fig4, use_container_width=True)

    st.caption("""
        **Methodology:** Real wage indexed = (nominal minimum wage / avg annual CPI) × 100.
        States with no state minimum wage law (Alabama, Louisiana, Mississippi,
        South Carolina, Tennessee) use the federal rate.
        Pre-1968 values reflect federal minimum wage floor for all states.
        Data sources: U.S. Department of Labor via FRED; BLS CPI via FRED.
    """)
