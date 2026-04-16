import streamlit as st
import pandas as pd
from snowflake.snowpark.context import get_active_session

st.set_page_config(page_title="Publicis Campaign Reporting", layout="wide")

session = get_active_session()

@st.cache_data(ttl=600)
def load_campaign_performance():
    return session.sql("SELECT * FROM PUBLICIS_MEDIA_DEMO.MEDIA_ANALYTICS.VW_CAMPAIGN_PERFORMANCE").to_pandas()

@st.cache_data(ttl=600)
def load_channel_performance():
    return session.sql("SELECT * FROM PUBLICIS_MEDIA_DEMO.MEDIA_ANALYTICS.VW_CHANNEL_PERFORMANCE").to_pandas()

@st.cache_data(ttl=600)
def load_daily_performance():
    return session.sql("""
        SELECT dp.DATE_RECORDED, dp.IMPRESSIONS, dp.CLICKS, dp.CONVERSIONS,
               dp.SPEND_USD, dp.CTR_PCT, dp.CONVERSION_RATE_PCT, dp.CPM_USD, dp.CPC_USD,
               mp.MEDIA_CHANNEL, mp.PLATFORM, c.CAMPAIGN_NAME, c.AGENCY_BRAND, c.CAMPAIGN_OBJECTIVE
        FROM PUBLICIS_MEDIA_DEMO.MEDIA_ANALYTICS.DAILY_PERFORMANCE dp
        JOIN PUBLICIS_MEDIA_DEMO.MEDIA_ANALYTICS.MEDIA_PLACEMENTS mp ON dp.PLACEMENT_ID = mp.PLACEMENT_ID
        JOIN PUBLICIS_MEDIA_DEMO.MEDIA_ANALYTICS.CAMPAIGNS c ON mp.CAMPAIGN_ID = c.CAMPAIGN_ID
    """).to_pandas()

@st.cache_data(ttl=600)
def load_audience_insights():
    return session.sql("""
        SELECT ai.AGE_GROUP, ai.GENDER, ai.DEVICE_TYPE, ai.LOCATION_COUNTRY,
               SUM(ai.IMPRESSIONS) AS IMPRESSIONS, SUM(ai.CLICKS) AS CLICKS,
               SUM(ai.CONVERSIONS) AS CONVERSIONS, AVG(ai.TIME_SPENT_SECONDS) AS AVG_TIME_SPENT
        FROM PUBLICIS_MEDIA_DEMO.MEDIA_ANALYTICS.AUDIENCE_INSIGHTS ai
        GROUP BY ai.AGE_GROUP, ai.GENDER, ai.DEVICE_TYPE, ai.LOCATION_COUNTRY
    """).to_pandas()

@st.cache_data(ttl=600)
def load_revenue_impact():
    return session.sql("""
        SELECT c.CAMPAIGN_NAME, c.AGENCY_BRAND, c.CAMPAIGN_OBJECTIVE,
               SUM(r.ATTRIBUTED_REVENUE_USD) AS TOTAL_REVENUE,
               SUM(r.ONLINE_SALES_USD) AS ONLINE_SALES,
               SUM(r.OFFLINE_SALES_USD) AS OFFLINE_SALES,
               SUM(r.APP_DOWNLOADS) AS APP_DOWNLOADS,
               SUM(r.STORE_VISITS) AS STORE_VISITS,
               AVG(r.ROAS) AS AVG_ROAS
        FROM PUBLICIS_MEDIA_DEMO.MEDIA_ANALYTICS.REVENUE_IMPACT r
        JOIN PUBLICIS_MEDIA_DEMO.MEDIA_ANALYTICS.CAMPAIGNS c ON r.CAMPAIGN_ID = c.CAMPAIGN_ID
        GROUP BY c.CAMPAIGN_NAME, c.AGENCY_BRAND, c.CAMPAIGN_OBJECTIVE
    """).to_pandas()

st.title("Publicis Media — Campaign Reporting")

campaigns = load_campaign_performance()
channels = load_channel_performance()
daily = load_daily_performance()
audience = load_audience_insights()
revenue = load_revenue_impact()

total_spend = campaigns["TOTAL_SPEND_USD"].sum()
total_impressions = campaigns["TOTAL_IMPRESSIONS"].sum()
total_clicks = campaigns["TOTAL_CLICKS"].sum()
total_conversions = campaigns["TOTAL_CONVERSIONS"].sum()

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Spend", f"${total_spend:,.0f}")
col2.metric("Impressions", f"{total_impressions:,.0f}")
col3.metric("Clicks", f"{total_clicks:,.0f}")
col4.metric("Conversions", f"{total_conversions:,.0f}")

st.divider()

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Campaign Overview", "Channel Analysis", "Daily Trends", "Audience Insights", "Revenue Impact"
])

with tab1:
    st.subheader("Campaign Performance")

    col_filter1, col_filter2 = st.columns(2)
    with col_filter1:
        objectives = ["All"] + sorted(campaigns["CAMPAIGN_OBJECTIVE"].dropna().unique().tolist())
        selected_obj = st.selectbox("Campaign Objective", objectives, key="camp_obj")
    with col_filter2:
        agencies = ["All"] + sorted(campaigns["AGENCY_BRAND"].dropna().unique().tolist())
        selected_agency = st.selectbox("Agency Brand", agencies, key="camp_agency")

    filtered = campaigns.copy()
    if selected_obj != "All":
        filtered = filtered[filtered["CAMPAIGN_OBJECTIVE"] == selected_obj]
    if selected_agency != "All":
        filtered = filtered[filtered["AGENCY_BRAND"] == selected_agency]

    col_a, col_b = st.columns(2)
    with col_a:
        budget_by_obj = filtered.groupby("CAMPAIGN_OBJECTIVE")["TOTAL_BUDGET_USD"].sum().reset_index()
        st.bar_chart(budget_by_obj, x="CAMPAIGN_OBJECTIVE", y="TOTAL_BUDGET_USD")
        st.caption("Budget by Campaign Objective")

    with col_b:
        spend_by_agency = filtered.groupby("AGENCY_BRAND")["TOTAL_SPEND_USD"].sum().reset_index()
        st.bar_chart(spend_by_agency, x="AGENCY_BRAND", y="TOTAL_SPEND_USD")
        st.caption("Spend by Agency Brand")

    st.subheader("Top Campaigns by Conversions")
    top_campaigns = filtered.nlargest(10, "TOTAL_CONVERSIONS")[
        ["CAMPAIGN_NAME", "CLIENT_NAME", "AGENCY_BRAND", "CAMPAIGN_OBJECTIVE",
         "TOTAL_BUDGET_USD", "TOTAL_SPEND_USD", "TOTAL_IMPRESSIONS", "TOTAL_CLICKS",
         "TOTAL_CONVERSIONS", "AVG_CTR_PCT", "AVG_CONVERSION_RATE_PCT"]
    ]
    st.dataframe(top_campaigns, use_container_width=True)

with tab2:
    st.subheader("Channel Performance")

    col_c, col_d = st.columns(2)
    with col_c:
        spend_channel = channels.groupby("MEDIA_CHANNEL")["TOTAL_SPEND_USD"].sum().reset_index()
        st.bar_chart(spend_channel, x="MEDIA_CHANNEL", y="TOTAL_SPEND_USD")
        st.caption("Total Spend by Media Channel")

    with col_d:
        clicks_channel = channels.groupby("MEDIA_CHANNEL")["TOTAL_CLICKS"].sum().reset_index()
        st.bar_chart(clicks_channel, x="MEDIA_CHANNEL", y="TOTAL_CLICKS")
        st.caption("Total Clicks by Media Channel")

    col_e, col_f = st.columns(2)
    with col_e:
        ctr_platform = channels.groupby("PLATFORM")["AVG_CTR_PCT"].mean().reset_index()
        st.bar_chart(ctr_platform, x="PLATFORM", y="AVG_CTR_PCT")
        st.caption("Average CTR % by Platform")

    with col_f:
        cpm_platform = channels.groupby("PLATFORM")["AVG_CPM_USD"].mean().reset_index()
        st.bar_chart(cpm_platform, x="PLATFORM", y="AVG_CPM_USD")
        st.caption("Average CPM by Platform")

    st.subheader("Channel x Platform Breakdown")
    st.dataframe(channels, use_container_width=True)

with tab3:
    st.subheader("Daily Performance Trends")

    channels_list = ["All"] + sorted(daily["MEDIA_CHANNEL"].dropna().unique().tolist())
    selected_channel = st.selectbox("Media Channel", channels_list, key="daily_channel")

    daily_filtered = daily.copy()
    if selected_channel != "All":
        daily_filtered = daily_filtered[daily_filtered["MEDIA_CHANNEL"] == selected_channel]

    daily_agg = daily_filtered.groupby("DATE_RECORDED").agg(
        IMPRESSIONS=("IMPRESSIONS", "sum"),
        CLICKS=("CLICKS", "sum"),
        CONVERSIONS=("CONVERSIONS", "sum"),
        SPEND_USD=("SPEND_USD", "sum")
    ).reset_index().sort_values("DATE_RECORDED")

    col_g, col_h = st.columns(2)
    with col_g:
        st.line_chart(daily_agg, x="DATE_RECORDED", y=["IMPRESSIONS"])
        st.caption("Daily Impressions")

    with col_h:
        st.line_chart(daily_agg, x="DATE_RECORDED", y=["CLICKS", "CONVERSIONS"])
        st.caption("Daily Clicks & Conversions")

    st.line_chart(daily_agg, x="DATE_RECORDED", y="SPEND_USD")
    st.caption("Daily Spend (USD)")

with tab4:
    st.subheader("Audience Insights")

    col_i, col_j = st.columns(2)
    with col_i:
        age_data = audience.groupby("AGE_GROUP").agg(
            IMPRESSIONS=("IMPRESSIONS", "sum"),
            CLICKS=("CLICKS", "sum"),
            CONVERSIONS=("CONVERSIONS", "sum")
        ).reset_index()
        st.bar_chart(age_data, x="AGE_GROUP", y=["IMPRESSIONS", "CLICKS", "CONVERSIONS"])
        st.caption("Performance by Age Group")

    with col_j:
        device_data = audience.groupby("DEVICE_TYPE").agg(
            CLICKS=("CLICKS", "sum"),
            CONVERSIONS=("CONVERSIONS", "sum")
        ).reset_index()
        st.bar_chart(device_data, x="DEVICE_TYPE", y=["CLICKS", "CONVERSIONS"])
        st.caption("Clicks & Conversions by Device")

    col_k, col_l = st.columns(2)
    with col_k:
        gender_data = audience.groupby("GENDER").agg(
            IMPRESSIONS=("IMPRESSIONS", "sum")
        ).reset_index()
        st.bar_chart(gender_data, x="GENDER", y="IMPRESSIONS")
        st.caption("Impressions by Gender")

    with col_l:
        country_data = audience.groupby("LOCATION_COUNTRY").agg(
            CONVERSIONS=("CONVERSIONS", "sum")
        ).reset_index().nlargest(10, "CONVERSIONS")
        st.bar_chart(country_data, x="LOCATION_COUNTRY", y="CONVERSIONS")
        st.caption("Top 10 Countries by Conversions")

with tab5:
    st.subheader("Revenue Impact")

    total_rev = revenue["TOTAL_REVENUE"].sum()
    total_online = revenue["ONLINE_SALES"].sum()
    total_offline = revenue["OFFLINE_SALES"].sum()
    avg_roas = revenue["AVG_ROAS"].mean()

    rc1, rc2, rc3, rc4 = st.columns(4)
    rc1.metric("Attributed Revenue", f"${total_rev:,.0f}")
    rc2.metric("Online Sales", f"${total_online:,.0f}")
    rc3.metric("Offline Sales", f"${total_offline:,.0f}")
    rc4.metric("Avg ROAS", f"{avg_roas:.2f}x")

    col_m, col_n = st.columns(2)
    with col_m:
        rev_by_obj = revenue.groupby("CAMPAIGN_OBJECTIVE")["TOTAL_REVENUE"].sum().reset_index()
        st.bar_chart(rev_by_obj, x="CAMPAIGN_OBJECTIVE", y="TOTAL_REVENUE")
        st.caption("Revenue by Campaign Objective")

    with col_n:
        roas_by_agency = revenue.groupby("AGENCY_BRAND")["AVG_ROAS"].mean().reset_index()
        st.bar_chart(roas_by_agency, x="AGENCY_BRAND", y="AVG_ROAS")
        st.caption("Average ROAS by Agency")

    st.subheader("Top Campaigns by Revenue")
    top_rev = revenue.nlargest(10, "TOTAL_REVENUE")[
        ["CAMPAIGN_NAME", "AGENCY_BRAND", "CAMPAIGN_OBJECTIVE", "TOTAL_REVENUE",
         "ONLINE_SALES", "OFFLINE_SALES", "APP_DOWNLOADS", "STORE_VISITS", "AVG_ROAS"]
    ]
    st.dataframe(top_rev, use_container_width=True)
