import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import seaborn as sns
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
import os, time, io, base64, smtplib, re
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
import random

st.set_page_config(page_title="Nasee | Customer Segmentation", page_icon="🧠", layout="wide", initial_sidebar_state="expanded")

DATA_PATH = "customer_dataset_300.xlsx"

def get_theme():
    return st.session_state.get("theme", "dark")

def inject_css():
    theme = get_theme()
    if theme == "dark":
        css_vars = """
        :root{
            --bg:#0B131E;--side:#111B27;--accent:#2DD4BF;--sub:#94A3B8;--text:#FFFFFF;
            --card:#1E293B;--success:#34D399;--purple:#8B5CF6;--orange:#F97316;
            --pink:#EC4899;--yellow:#F59E0B;--border:#334155;--card2:#162032;
            --input-bg:#1E293B;--input-border:#334155;--table-hover:rgba(45,212,191,0.1);
            --table-even:rgba(45,212,191,0.04);--chat-user:rgba(45,212,191,0.1);
            --chat-user-border:rgba(45,212,191,0.3);--chat-ai:rgba(139,92,246,0.1);
            --chat-ai-border:rgba(139,92,246,0.3);--rec-bg:rgba(52,211,153,0.1);
            --rec-border:#34D399;--sub-text:#64748B;
        }
        """
        metric_text = "#111B27"
    else:
        css_vars = """
        :root{
            --bg:#F0F4F8;--side:#FFFFFF;--accent:#0D9488;--sub:#64748B;--text:#0F172A;
            --card:#FFFFFF;--success:#059669;--purple:#7C3AED;--orange:#EA580C;
            --pink:#DB2777;--yellow:#D97706;--border:#E2E8F0;--card2:#F8FAFC;
            --input-bg:#F8FAFC;--input-border:#CBD5E1;--table-hover:rgba(13,148,136,0.08);
            --table-even:rgba(13,148,136,0.03);--chat-user:rgba(13,148,136,0.08);
            --chat-user-border:rgba(13,148,136,0.3);--chat-ai:rgba(124,58,237,0.08);
            --chat-ai-border:rgba(124,58,237,0.3);--rec-bg:rgba(5,150,105,0.08);
            --rec-border:#059669;--sub-text:#94A3B8;
        }
        """
        metric_text = "#FFFFFF"

    st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700;900&family=Rajdhani:wght@300;400;500;600;700&family=Space+Mono:wght@400;700&display=swap');
    {css_vars}
    header[data-testid="stHeader"]{{background:rgba(0,0,0,0)!important;visibility:hidden!important}}
    #MainMenu,footer{{visibility:hidden}}
    .block-container{{padding-top:0rem!important;padding-bottom:0rem!important}}
    .stApp{{background:var(--bg)!important;font-family:'Rajdhani',sans-serif!important;color:var(--text)!important}}
    [data-testid="stSidebar"]{{background:var(--side)!important;border-right:1px solid var(--border)}}
    [data-testid="stSidebar"] *{{color:var(--text)!important;font-family:'Rajdhani',sans-serif!important}}
    [data-testid="metric-container"]{{background:var(--card)!important;border:1px solid var(--border)!important;border-radius:12px!important;padding:20px!important;position:relative;overflow:hidden;}}
    [data-testid="metric-container"]::before{{content:'';position:absolute;top:0;left:0;right:0;height:3px;background:linear-gradient(90deg,#2DD4BF,#8B5CF6,#F97316,#34D399);}}
    [data-testid="metric-container"] label{{color:var(--sub)!important;font-family:'Rajdhani',sans-serif!important;font-size:12px!important;letter-spacing:1px}}
    [data-testid="metric-container"] [data-testid="stMetricValue"]{{font-family:'Orbitron',sans-serif!important;font-size:22px!important}}
    [data-testid="column"]:nth-child(1) [data-testid="stMetricValue"]{{color:#2DD4BF!important;}}
    [data-testid="column"]:nth-child(2) [data-testid="stMetricValue"]{{color:#A78BFA!important;}}
    [data-testid="column"]:nth-child(3) [data-testid="stMetricValue"]{{color:#34D399!important;}}
    [data-testid="column"]:nth-child(4) [data-testid="stMetricValue"]{{color:#F97316!important;}}
    .stTextInput input,.stNumberInput input{{background:var(--input-bg)!important;color:var(--text)!important;border:1px solid var(--input-border)!important;border-radius:8px!important;font-family:'Rajdhani',sans-serif!important;font-size:14px!important}}
    .stButton>button{{background:var(--accent)!important;color:{metric_text}!important;border:none!important;border-radius:8px!important;font-family:'Rajdhani',sans-serif!important;font-weight:700!important;font-size:14px!important;letter-spacing:1px!important;padding:10px 28px!important;transition:all 0.2s!important}}
    .stButton>button:hover{{opacity:0.85!important;transform:translateY(-1px);box-shadow:0 4px 15px rgba(45,212,191,0.3)}}
    [data-testid="stSelectbox"]>div>div{{background:var(--input-bg)!important;border:1px solid var(--input-border)!important;border-radius:8px!important;color:var(--text)!important}}
    h1,h2,h3{{font-family:'Orbitron',sans-serif!important;color:var(--text)!important}}
    h2{{color:var(--accent)!important;font-size:17px!important;letter-spacing:1px}}
    .stTabs [data-baseweb="tab-list"]{{background:var(--card)!important;border-radius:8px;padding:4px}}
    .stTabs [data-baseweb="tab"]{{background:transparent!important;color:var(--sub)!important;font-family:'Rajdhani',sans-serif!important;font-weight:600;border-radius:6px}}
    .stTabs [aria-selected="true"]{{background:var(--accent)!important;color:{metric_text}!important}}
    ::-webkit-scrollbar{{width:6px}}
    ::-webkit-scrollbar-track{{background:var(--bg)}}
    ::-webkit-scrollbar-thumb{{background:var(--border);border-radius:3px}}
    ::-webkit-scrollbar-thumb:hover{{background:var(--accent)}}
    .nasee-card{{background:var(--card);border:1px solid var(--border);border-radius:12px;padding:20px;margin:8px 0}}
    .nasee-rec{{background:var(--rec-bg);border-left:3px solid var(--rec-border);padding:10px 15px;border-radius:0 8px 8px 0;color:var(--rec-border);margin-top:8px;font-size:13px}}
    .color-table{{width:100%;border-collapse:collapse;font-family:'Rajdhani',sans-serif;font-size:14px}}
    .color-table th{{background:var(--card);color:var(--accent);padding:10px 14px;text-align:left;font-size:11px;letter-spacing:1.5px;text-transform:uppercase;border-bottom:2px solid var(--border)}}
    .color-table td{{padding:10px 14px;border-bottom:1px solid var(--border);color:var(--text)}}
    .color-table tr:nth-child(even) td{{background:var(--table-even)}}
    .color-table tr:hover td{{background:var(--table-hover)!important;transition:0.15s}}
    .whatif-metric{{background:var(--card);border:1px solid var(--border);border-radius:10px;padding:14px;text-align:center}}
    .insight-card{{background:var(--card);border-radius:14px;padding:20px;border:1px solid var(--border);margin-bottom:12px}}
    .insight-number{{font-family:'Orbitron',sans-serif;font-size:32px;font-weight:900}}
    .insight-label{{font-family:'Rajdhani',sans-serif;font-size:11px;letter-spacing:2px;color:var(--sub);margin-top:4px}}
    .chat-user{{background:var(--chat-user);border:1px solid var(--chat-user-border);border-radius:12px 12px 4px 12px;padding:12px 16px;margin:8px 0;color:var(--text);font-family:'Rajdhani',sans-serif;font-size:14px;text-align:right;}}
    .chat-ai{{background:var(--chat-ai);border:1px solid var(--chat-ai-border);border-radius:12px 12px 12px 4px;padding:12px 16px;margin:8px 0;color:var(--text);font-family:'Rajdhani',sans-serif;font-size:14px;}}
    .rfm-badge{{display:inline-block;padding:4px 12px;border-radius:20px;font-size:11px;font-weight:700;letter-spacing:1px;}}
    .alert-pulse{{animation:pulse-alert 2s ease-in-out infinite;}}
    @keyframes pulse-alert{{0%,100%{{opacity:1;}}50%{{opacity:0.5;}}}}
    .campaign-card{{background:var(--card);border:1px solid var(--border);border-radius:14px;padding:20px;margin-bottom:14px;color:var(--text);}}
    .email-section{{background:var(--card);border:1.5px solid #2DD4BF33;border-radius:14px;padding:20px;margin-top:16px;}}
    .email-section-title{{font-family:'Orbitron',sans-serif;font-size:12px;color:#2DD4BF;letter-spacing:2px;margin-bottom:14px;}}
    @keyframes fadeInUp{{from{{opacity:0;transform:translateY(20px)}}to{{opacity:1;transform:translateY(0)}}}}
    @keyframes spin-slow{{from{{transform:rotate(0deg)}}to{{transform:rotate(360deg)}}}}
    @keyframes glow-pulse{{0%,100%{{box-shadow:0 0 10px rgba(45,212,191,0.3);}}50%{{box-shadow:0 0 28px rgba(45,212,191,0.7);}}}}
    @keyframes shimmer{{0%{{background-position:-200% 0;}}100%{{background-position:200% 0;}}}}
    @keyframes bar-fill{{from{{width:0%;}}to{{width:var(--bar-w);}}}}
    .stat-highlight-card{{
        background:var(--card);
        border-radius:16px;
        padding:22px 20px 18px 20px;
        position:relative;
        overflow:hidden;
        transition:transform 0.2s,box-shadow 0.2s;
    }}
    .stat-highlight-card:hover{{transform:translateY(-3px);}}
    .stat-highlight-card::after{{
        content:'';
        position:absolute;
        inset:0;
        border-radius:16px;
        padding:2px;
        background:var(--card-grad);
        -webkit-mask:linear-gradient(#fff 0 0) content-box, linear-gradient(#fff 0 0);
        -webkit-mask-composite:destination-out;
        mask-composite:exclude;
        pointer-events:none;
    }}
    .rfm-segment-card{{
        background:var(--card);
        border-radius:16px;
        padding:20px;
        text-align:center;
        position:relative;
        overflow:hidden;
        transition:transform 0.2s;
    }}
    .rfm-segment-card:hover{{transform:translateY(-4px);}}
    .rfm-bar-track{{height:10px;background:rgba(255,255,255,0.07);border-radius:99px;overflow:hidden;margin-top:6px;}}
    .rfm-bar-fill{{height:100%;border-radius:99px;animation:bar-fill 1s ease forwards;}}
    </style>
    """, unsafe_allow_html=True)

def show_loading():
    p = st.empty()
    with p.container():
        st.markdown("""
        <style>
        .loading-wrap{position:fixed;inset:0;background:#0B131E;display:flex;flex-direction:column;align-items:center;justify-content:center;z-index:9999}
        .loading-ring{width:100px;height:100px;border:3px solid #1E293B;border-top:3px solid #2DD4BF;border-right:3px solid #8B5CF6;border-radius:50%;animation:spin-slow 1.2s linear infinite;margin-bottom:28px}
        .loading-inner{position:absolute;width:70px;height:70px;border:2px solid transparent;border-bottom:2px solid #34D399;border-radius:50%;animation:spin-slow 0.8s linear infinite reverse;margin-top:-98px;margin-left:15px}
        .loading-title{font-family:'Orbitron',sans-serif;font-size:24px;font-weight:900;color:#2DD4BF;letter-spacing:6px}
        .loading-sub{font-family:'Rajdhani',sans-serif;font-size:12px;color:#94A3B8;letter-spacing:4px;margin-top:8px}
        .loading-bar-bg{width:280px;height:3px;background:#1E293B;border-radius:99px;margin-top:28px;overflow:hidden}
        .loading-bar-fill{height:100%;border-radius:99px;background:linear-gradient(90deg,#2DD4BF,#8B5CF6);animation:load-progress 2s ease forwards}
        @keyframes load-progress{0%{width:0%}30%{width:40%}60%{width:70%}100%{width:100%}}
        </style>
        <link href="https://fonts.googleapis.com/css2?family=Orbitron:wght@900&family=Rajdhani:wght@500&display=swap" rel="stylesheet">
        <div class="loading-wrap">
            <div style="position:relative;display:flex;align-items:center;justify-content:center;width:100px;height:100px;margin-bottom:24px;">
                <div class="loading-ring"></div><div class="loading-inner"></div>
                <div style="position:absolute;font-size:28px;">🧠</div>
            </div>
            <div class="loading-title">NASEE AI</div>
            <div class="loading-sub">INITIALIZING SEGMENTATION ENGINE</div>
            <div class="loading-bar-bg"><div class="loading-bar-fill"></div></div>
        </div>
        """, unsafe_allow_html=True)
    time.sleep(2.2)
    p.empty()

def show_login():
    st.markdown("""
    <link href="https://fonts.googleapis.com/css2?family=Syne:wght@700;800&family=Inter:wght@300;400;500&display=swap" rel="stylesheet">
    <style>
    .stApp{background:#0B0F1A!important}
    .login-bg{position:fixed;inset:0;z-index:0;background-image:url('https://wallpaperbat.com/img/907455-landscape-hd-wallpaper-and-background.png');background-size:cover;background-position:center}
    .login-bg-overlay{position:fixed;inset:0;z-index:1;background:rgba(8,14,24,0.52)}
    .login-grid-lines{position:fixed;inset:0;z-index:1;background-image:linear-gradient(rgba(45,212,191,0.03) 1px,transparent 1px),linear-gradient(90deg,rgba(45,212,191,0.03) 1px,transparent 1px);background-size:48px 48px}
    .login-card{background:rgba(10,16,28,0.82);border:1px solid rgba(45,212,191,0.22);border-radius:24px;padding:40px 36px 32px 36px;backdrop-filter:blur(18px);box-shadow:0 0 60px rgba(139,92,246,0.18),0 0 120px rgba(45,212,191,0.1);position:relative;z-index:10;margin-top:30px}
    .login-brand{font-family:'Syne',sans-serif;font-size:52px;font-weight:800;background:linear-gradient(135deg,#A78BFA 0%,#2DD4BF 55%,#34D399 100%);-webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text;letter-spacing:10px;text-align:center;margin-bottom:6px}
    .login-sub{font-family:'Inter',sans-serif;font-size:10px;font-weight:300;color:#475569;letter-spacing:5px;text-transform:uppercase;text-align:center;margin-bottom:22px}
    .login-icon-wrap{text-align:center;font-size:50px;margin-bottom:16px;filter:drop-shadow(0 0 24px #8B5CF6)}
    .login-divider{height:1px;background:linear-gradient(90deg,transparent,rgba(139,92,246,0.6),rgba(45,212,191,0.6),transparent);margin:0 0 26px 0}
    .login-pills{display:flex;gap:10px;justify-content:center;flex-wrap:wrap;margin-bottom:22px}
    .login-pill{background:rgba(45,212,191,0.08);border:1px solid rgba(45,212,191,0.2);border-radius:40px;padding:6px 14px;font-size:12px;font-family:'Rajdhani',sans-serif;color:#64748B}
    .login-pill-p{border-color:rgba(139,92,246,0.3);background:rgba(139,92,246,0.08)}
    .login-pill-g{border-color:rgba(52,211,153,0.3);background:rgba(52,211,153,0.08)}
    @keyframes glow-pulse{0%,100%{opacity:0.6;transform:scale(1)}50%{opacity:1;transform:scale(1.05)}}
    .login-orb1{position:fixed;width:600px;height:600px;border-radius:50%;background:radial-gradient(circle,rgba(139,92,246,0.18) 0%,transparent 70%);top:-200px;right:-150px;z-index:2;animation:glow-pulse 6s ease-in-out infinite}
    .login-orb2{position:fixed;width:500px;height:500px;border-radius:50%;background:radial-gradient(circle,rgba(45,212,191,0.14) 0%,transparent 70%);bottom:-150px;left:-100px;z-index:2;animation:glow-pulse 5s ease-in-out infinite reverse}
    div[data-testid="stForm"]{background:rgba(10,16,28,0.82)!important;border:1px solid rgba(45,212,191,0.12)!important;border-top:none!important;border-radius:0 0 24px 24px!important;padding:0 36px 28px 36px!important;margin-top:-18px!important;position:relative;z-index:10;backdrop-filter:blur(18px);box-shadow:0 20px 60px rgba(0,0,0,0.5)}
    </style>
    <div class="login-bg"></div><div class="login-bg-overlay"></div><div class="login-grid-lines"></div>
    <div class="login-orb1"></div><div class="login-orb2"></div>
    """, unsafe_allow_html=True)
    _, mid, _ = st.columns([1, 1.2, 1])
    with mid:
        st.markdown("""
        <div class="login-card">
            <div class="login-icon-wrap">🧠</div>
            <div class="login-brand">USER X</div>
            <div class="login-sub">AI &nbsp;·&nbsp; Segmentation &nbsp;·&nbsp; Intelligence</div>
            <div class="login-pills">
                <span class="login-pill">📊 Analytics</span>
                <span class="login-pill login-pill-p">🤖 AI Clusters</span>
                <span class="login-pill login-pill-g">🔮 Insights</span>
            </div>
            <div class="login-divider"></div>
        </div>
        """, unsafe_allow_html=True)
        with st.form("login_form"):
            username  = st.text_input("👤  Username", value="Naseema", placeholder="Enter your username")
            password  = st.text_input("🔐  Password", type="password", placeholder="Enter password")
            st.markdown("<div style='height:6px'></div>", unsafe_allow_html=True)
            submitted = st.form_submit_button("⚡  AUTHORIZE ACCESS", use_container_width=True)
        st.markdown("""<div style="text-align:center;margin-top:14px;position:relative;z-index:2;font-family:'Inter',sans-serif;font-size:10px;color:#334155;letter-spacing:3px;">🔒 &nbsp; SECURED BY NASEE PROTOCOL v3.0</div>""", unsafe_allow_html=True)
        if submitted:
            if password == "1234":
                st.session_state.logged_in = True
                st.session_state.username  = username
                st.session_state.show_loading = True
                st.rerun()
            else:
                st.error("🚫 Identity Unverified — Incorrect Password")

@st.cache_data
def load_data(path):
    if os.path.exists(path):
        return pd.read_excel(path)
    return None

def get_df(): return st.session_state.get("df")

def get_col(df, *keywords):
    for kw in keywords:
        for c in df.columns:
            if kw.lower() in c.lower(): return c
    return None

def recommend(row):
    try:    inc = float(row.get('Annual_Income_INR', 0) or 0)
    except: inc = 0
    try:    ord_val = float(row.get('Avg_Order_Value_INR', 0) or 0)
    except: ord_val = 0
    try:    age = int(row.get('Age', 0) or 0)
    except: age = 0
    if inc > 1200000 and ord_val > 5000: return "Offer VIP membership, exclusive luxury bundles & personal account manager."
    if inc > 800000 and age < 35:        return "Target with premium subscriptions, tech gadgets & lifestyle products."
    if inc > 600000:                     return "Recommend mid-to-high range products, loyalty rewards & seasonal offers."
    if age < 30 and ord_val > 3000:      return "Engage with trending products, social media campaigns & flash sales."
    if age > 50:                         return "Offer convenience-focused products, health & wellness bundles & easy returns."
    if ord_val < 2000 and inc < 400000:  return "Promote budget-friendly combos, cashback deals & referral programs."
    return "Enroll in loyalty program, send personalized offers & recommend bestsellers."

def spending_tier(order_val):
    if order_val >= 7000:   return "💎 High Spender",   "#2DD4BF"
    elif order_val >= 3500: return "⭐ Medium Spender", "#F59E0B"
    else:                   return "📦 Low Spender",    "#94A3B8"

def dark_style(fig, ax=None):
    theme = get_theme()
    if theme == "dark":
        bg = '#0B131E'; card = '#1E293B'; tick = '#94A3B8'; spine = '#334155'
    else:
        bg = '#F0F4F8'; card = '#FFFFFF'; tick = '#64748B'; spine = '#E2E8F0'
    fig.patch.set_facecolor(bg)
    if ax:
        ax.set_facecolor(card)
        ax.tick_params(colors=tick)
        ax.xaxis.label.set_color(tick)
        ax.yaxis.label.set_color(tick)
        ax.title.set_color('#0F172A' if theme == 'light' else '#FFFFFF')
        for sp in ax.spines.values(): sp.set_color(spine)

def get_avatar_color(name):
    colors = [("#2DD4BF","#0B131E"),("#8B5CF6","#F0EBFF"),("#F97316","#1A0A00"),("#34D399","#0A1F14"),("#EC4899","#1F0A14"),("#F59E0B","#1F1500"),("#6366F1","#0A0B1F"),("#14B8A6","#001F1C")]
    idx = sum(ord(c) for c in str(name)) % len(colors)
    return colors[idx]

def get_dataset_context(df):
    income_col = get_col(df,'income'); order_col = get_col(df,'order'); age_col = get_col(df,'age')
    gender_col = get_col(df,'gender'); city_col = get_col(df,'city')
    lines = [f"Total customers: {len(df)}"]
    if income_col: lines.append(f"Avg Annual Income: ₹{int(df[income_col].mean()):,}")
    if order_col:  lines.append(f"Avg Order Value: ₹{int(df[order_col].mean()):,}")
    if age_col:    lines.append(f"Avg Age: {int(df[age_col].mean())}")
    if city_col:   lines.append(f"Top Cities: {', '.join(df[city_col].value_counts().head(5).index.tolist())}")
    if order_col:
        high = len(df[df[order_col]>=7000]); mid = len(df[(df[order_col]>=3500)&(df[order_col]<7000)]); low = len(df[df[order_col]<3500])
        lines.append(f"Spending tiers: High={high}, Medium={mid}, Low={low}")
    return lines

# ═══════════════════════════════════════════════════════════
# EMAIL SENDING FUNCTION (Gmail SMTP)
# ═══════════════════════════════════════════════════════════

def is_valid_email(email):
    pattern = r'^[\w\.-]+@[\w\.-]+\.\w{2,}$'
    return re.match(pattern, email.strip()) is not None

def send_email_smtp(sender_email, sender_app_password, recipient_email, subject, body_text, body_html=None):
    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"]    = sender_email
        msg["To"]      = recipient_email
        part1 = MIMEText(body_text, "plain", "utf-8")
        msg.attach(part1)
        if body_html:
            part2 = MIMEText(body_html, "html", "utf-8")
            msg.attach(part2)
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(sender_email, sender_app_password)
            server.sendmail(sender_email, recipient_email, msg.as_string())
        return True, f"✅ Email sent successfully to {recipient_email}!"
    except smtplib.SMTPAuthenticationError:
        return False, "❌ Authentication failed! Check your Gmail address and App Password."
    except smtplib.SMTPRecipientsRefused:
        return False, f"❌ Recipient email '{recipient_email}' was rejected."
    except smtplib.SMTPException as e:
        return False, f"❌ SMTP Error: {str(e)}"
    except Exception as e:
        return False, f"❌ Unexpected error: {str(e)}"

def build_html_email(subject, campaign_body, brand, segment, sender_name):
    html_body = campaign_body.replace("**", "<strong>", 1)
    while "**" in html_body:
        html_body = html_body.replace("**", "</strong>", 1)
        if "**" in html_body:
            html_body = html_body.replace("**", "<strong>", 1)
    html_body = html_body.replace("\n", "<br>")
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <title>{subject}</title>
    </head>
    <body style="margin:0;padding:0;background:#0B131E;font-family:'Segoe UI',Arial,sans-serif;">
        <table width="100%" cellpadding="0" cellspacing="0" style="background:#0B131E;padding:30px 0;">
            <tr><td align="center">
                <table width="600" cellpadding="0" cellspacing="0" style="background:#1E293B;border-radius:16px;overflow:hidden;border:1px solid #334155;">
                    <tr>
                        <td style="background:linear-gradient(135deg,#0B131E,#1E293B);padding:32px;text-align:center;border-bottom:2px solid #2DD4BF;">
                            <div style="font-size:32px;margin-bottom:10px;">🧠</div>
                            <h1 style="margin:0;font-size:24px;font-weight:900;color:#2DD4BF;letter-spacing:4px;font-family:'Courier New',monospace;">{brand.upper() if brand else 'NASEE AI'}</h1>
                            <p style="margin:6px 0 0;font-size:11px;color:#64748B;letter-spacing:3px;">POWERED BY NASEE AI · CUSTOMER INTELLIGENCE</p>
                        </td>
                    </tr>
                    <tr>
                        <td style="padding:16px 32px 0;text-align:center;">
                            <span style="background:rgba(45,212,191,0.1);border:1px solid #2DD4BF;color:#2DD4BF;padding:6px 18px;border-radius:20px;font-size:12px;font-weight:700;letter-spacing:1px;">
                                📊 TARGET: {segment}
                            </span>
                        </td>
                    </tr>
                    <tr>
                        <td style="padding:28px 32px;color:#CBD5E1;font-size:15px;line-height:1.8;">
                            {html_body}
                        </td>
                    </tr>
                    <tr>
                        <td style="padding:0 32px;">
                            <div style="height:1px;background:linear-gradient(90deg,transparent,#2DD4BF,#8B5CF6,transparent);"></div>
                        </td>
                    </tr>
                    <tr>
                        <td style="padding:20px 32px;text-align:center;">
                            <p style="margin:0;font-size:11px;color:#475569;letter-spacing:2px;">
                                Sent via <strong style="color:#2DD4BF;">NASEE AI</strong> Campaign Engine · {datetime.now().strftime('%d %b %Y')}
                            </p>
                            <p style="margin:6px 0 0;font-size:10px;color:#334155;">Sent by: {sender_name}</p>
                        </td>
                    </tr>
                </table>
            </td></tr>
        </table>
    </body>
    </html>
    """

# ═══════════════════════════════════════════════════════════
# EMAIL SETTINGS PAGE
# ═══════════════════════════════════════════════════════════

def pg_email_settings():
    st.markdown("## ✉️ Email Settings")
    st.markdown("""
    <div style="background:rgba(45,212,191,0.08);border:1px solid #2DD4BF;border-radius:12px;padding:16px 20px;margin-bottom:20px;">
        <div style="font-family:'Orbitron',sans-serif;font-size:12px;color:#2DD4BF;letter-spacing:2px;margin-bottom:10px;">📋 HOW TO GET A GMAIL APP PASSWORD</div>
        <ol style="font-size:13px;color:#94A3B8;line-height:2;margin:0;padding-left:20px;">
            <li>Go to → <strong style="color:#2DD4BF;">myaccount.google.com</strong></li>
            <li>Security → Enable <strong style="color:#2DD4BF;">2-Step Verification</strong></li>
            <li>Security → <strong style="color:#2DD4BF;">App Passwords</strong></li>
            <li>Create one, name it "NASEE AI"</li>
            <li>Copy the <strong style="color:#2DD4BF;">16-character password</strong> and paste below (no spaces)</li>
        </ol>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        gmail_addr = st.text_input("📧 Your Gmail Address", value=st.session_state.get("sender_email", ""), placeholder="yourname@gmail.com")
    with col2:
        app_pwd = st.text_input("🔑 Gmail App Password (16 chars)", type="password", value=st.session_state.get("sender_app_password", ""), placeholder="abcdefghijklmnop")

    col_save, col_test = st.columns(2)
    with col_save:
        if st.button("💾 Save Email Settings", use_container_width=True):
            if not gmail_addr or not is_valid_email(gmail_addr):
                st.error("Please enter a valid Gmail address.")
            elif not app_pwd or len(app_pwd.replace(" ", "")) < 16:
                st.error("App password must be 16 characters.")
            else:
                st.session_state.sender_email = gmail_addr.strip()
                st.session_state.sender_app_password = app_pwd.replace(" ", "").strip()
                st.success("✅ Email settings saved!")

    with col_test:
        test_recipient = st.text_input("Test recipient email", placeholder="test@gmail.com", label_visibility="collapsed")
        if st.button("🧪 Send Test Email", use_container_width=True):
            if not st.session_state.get("sender_email") or not st.session_state.get("sender_app_password"):
                st.error("Save your email settings first!")
            elif not test_recipient or not is_valid_email(test_recipient):
                st.error("Enter a valid recipient email to test.")
            else:
                with st.spinner("Sending test email..."):
                    success, msg = send_email_smtp(
                        sender_email=st.session_state.sender_email,
                        sender_app_password=st.session_state.sender_app_password,
                        recipient_email=test_recipient.strip(),
                        subject="🧠 NASEE AI — Test Email",
                        body_text="This is a test email from NASEE AI Campaign Engine.",
                        body_html=build_html_email("Test", "🎉 **Test Successful!**\n\nEmail integration working!", "NASEE AI", "Test", st.session_state.get("username","Admin"))
                    )
                if success: st.success(msg); st.balloons()
                else: st.error(msg)

    if st.session_state.get("sender_email") and st.session_state.get("sender_app_password"):
        st.markdown(f"""<div style="background:rgba(52,211,153,0.1);border:1px solid #34D399;border-radius:10px;padding:12px 16px;margin-top:16px;">
            ✅ <strong style="color:#34D399;">Email Configured</strong> — Sending from: {st.session_state.sender_email}</div>""", unsafe_allow_html=True)
    else:
        st.markdown("""<div style="background:rgba(249,115,22,0.1);border:1px solid #F97316;border-radius:10px;padding:12px 16px;margin-top:16px;">
            ⚠️ <strong style="color:#F97316;">Email Not Configured</strong> — Enter your Gmail details above.</div>""", unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════
# CAMPAIGN GENERATOR — Email only
# ═══════════════════════════════════════════════════════════
def generate_campaign(segment, goal, brand, offer, seg_stats):
    brand = brand if brand else "Our Brand"
    offer = offer if offer else "Special Offer"
    count = seg_stats.get('count', 0)
    avg_income = seg_stats.get('avg_income', 0)
    avg_order  = seg_stats.get('avg_order', 0)
    avg_age    = seg_stats.get('avg_age', 0)
    top_city   = seg_stats.get('top_city', 'India')

    if "High" in segment:
        emoji_set = "💎👑✨"; cta = "CLAIM YOUR VIP ACCESS"
    elif "Medium" in segment:
        emoji_set = "⭐🎯💫"; cta = "UNLOCK YOUR REWARD"
    elif "Young" in segment:
        emoji_set = "🔥💥🚀"; cta = "GRAB IT NOW"
    elif "Senior" in segment:
        emoji_set = "🌟❤️🎁"; cta = "SHOP WITH EASE"
    else:
        emoji_set = "🎉💰🛍️"; cta = "SHOP NOW"

    goal_msg = {
        "Boost Sales":        f"Don't miss out on {offer}! Limited time only.",
        "Reduce Churn":       f"We miss you! Come back with {offer} — just for you.",
        "Re-engagement":      f"It's been a while! Here's {offer} to welcome you back.",
        "New Product Launch": f"Introducing something amazing — and you get {offer} to try it first!",
        "Festival Offer":     f"Celebrate the season with {offer} — exclusively for you!",
        "Loyalty Reward":     f"You've earned it! Enjoy {offer} as our thank-you.",
        "Referral Program":   f"Share the love! Refer a friend and both get {offer}.",
    }.get(goal, f"Special offer: {offer}")

    return f"""## 📧 Email Campaign

**Subject Line:** {emoji_set[0]} {brand} Exclusive: {offer} Just for You, Valued Customer!

**Preheader:** Your personalized offer is waiting — open before it expires!

---

**Dear Valued Customer,**

We know you're one of our {segment.split('(')[0].strip()} and we want to make sure you feel special.

{goal_msg}

**Why this is perfect for you:**
- ✅ Curated based on your shopping profile
- ✅ Average savings for customers like you: ₹{int(avg_order * 0.2):,}+
- ✅ Available in {top_city} and across India

**What's included:**
- 🎁 {offer}
- 🚀 Priority customer support
- ⚡ Fast delivery within 2-3 days

---

**[{cta}]**  ← Click this button

---

*This offer is valid for 48 hours only. Don't miss it!*

Best regards,
**{brand} Team**

*To unsubscribe, click here. © {brand} India*"""


def show_churn_alerts(df):
    order_col = get_col(df,'order'); age_col = get_col(df,'age'); name_col = get_col(df,'name','customer_name')
    if not order_col: return
    risk_df = df.copy()
    risk_df['churn_score'] = 50
    if order_col: risk_df['churn_score'] -= (risk_df[order_col] / 200).clip(0, 30)
    if age_col:   risk_df['churn_score'] += (risk_df[age_col] / 10).clip(0, 20)
    at_risk = risk_df[risk_df['churn_score'] > 55]
    high_val_at_risk = at_risk[at_risk[order_col] >= 5000] if order_col else at_risk.head(0)
    if len(high_val_at_risk) > 0:
        names = []
        if name_col: names = high_val_at_risk[name_col].head(3).tolist()
        st.markdown(f"""
        <div style="background:rgba(249,115,22,0.1);border:1px solid #F97316;border-radius:10px;padding:10px 16px;margin-bottom:16px;display:flex;align-items:center;gap:12px;">
            <span style="font-size:20px;" class="alert-pulse">🔴</span>
            <span style="font-family:'Rajdhani',sans-serif;font-size:13px;color:#FED7AA;">
                <strong style="color:#F97316;">CHURN ALERT:</strong> &nbsp;
                {len(high_val_at_risk)} high-value customers showing churn signals!
                {(' — ' + ', '.join(names)) if names else ''}
                &nbsp;→ Visit <strong>Recommendations</strong> to take action.
            </span>
        </div>""", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════
# STATISTICAL SUMMARY — highlighted cards
# ═══════════════════════════════════════════════════════════
def pg_dash():
    st.markdown("## 📊 Segmentation Summary")
    df = get_df()
    if df is None:
        st.warning("⚠ No data loaded. Please place your dataset file in the app directory.")
        return
    show_churn_alerts(df)
    income_col = get_col(df,'income'); order_col = get_col(df,'order'); city_col = get_col(df,'city')
    total      = len(df)
    avg_income = int(df[income_col].mean()) if income_col else 0
    avg_order  = int(df[order_col].mean())  if order_col  else 0
    cities     = df[city_col].nunique()     if city_col   else 0

    # ── HIGHLIGHTED STAT CARDS ──────────────────────────────
    st.markdown(f"""
    <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin-bottom:28px;">

      <!-- TOTAL RECORDS -->
      <div style="
        background:linear-gradient(135deg,#0d1f2d 0%,#1E293B 100%);
        border:1.5px solid #2DD4BF;
        border-radius:16px;padding:22px 20px 18px;
        box-shadow:0 0 24px rgba(45,212,191,0.25),inset 0 1px 0 rgba(45,212,191,0.15);
        position:relative;overflow:hidden;">
        <div style="position:absolute;top:-18px;right:-18px;width:80px;height:80px;border-radius:50%;
            background:radial-gradient(circle,rgba(45,212,191,0.18) 0%,transparent 70%);"></div>
        <div style="font-size:28px;margin-bottom:6px;">👥</div>
        <div style="font-family:'Orbitron',sans-serif;font-size:26px;font-weight:900;color:#2DD4BF;letter-spacing:1px;">{total:,}</div>
        <div style="font-family:'Rajdhani',sans-serif;font-size:11px;color:#94A3B8;letter-spacing:2px;margin-top:4px;">TOTAL RECORDS</div>
        <div style="margin-top:10px;height:3px;border-radius:99px;background:linear-gradient(90deg,#2DD4BF,transparent);"></div>
      </div>

      <!-- AVG ANNUAL INCOME -->
      <div style="
        background:linear-gradient(135deg,#1a1028 0%,#1E293B 100%);
        border:1.5px solid #A78BFA;
        border-radius:16px;padding:22px 20px 18px;
        box-shadow:0 0 24px rgba(167,139,250,0.25),inset 0 1px 0 rgba(167,139,250,0.15);
        position:relative;overflow:hidden;">
        <div style="position:absolute;top:-18px;right:-18px;width:80px;height:80px;border-radius:50%;
            background:radial-gradient(circle,rgba(167,139,250,0.18) 0%,transparent 70%);"></div>
        <div style="font-size:28px;margin-bottom:6px;">💰</div>
        <div style="font-family:'Orbitron',sans-serif;font-size:22px;font-weight:900;color:#A78BFA;letter-spacing:1px;">₹{avg_income:,}</div>
        <div style="font-family:'Rajdhani',sans-serif;font-size:11px;color:#94A3B8;letter-spacing:2px;margin-top:4px;">AVG ANNUAL INCOME</div>
        <div style="margin-top:10px;height:3px;border-radius:99px;background:linear-gradient(90deg,#A78BFA,transparent);"></div>
      </div>

      <!-- AVG ORDER VALUE -->
      <div style="
        background:linear-gradient(135deg,#0a1f14 0%,#1E293B 100%);
        border:1.5px solid #34D399;
        border-radius:16px;padding:22px 20px 18px;
        box-shadow:0 0 24px rgba(52,211,153,0.25),inset 0 1px 0 rgba(52,211,153,0.15);
        position:relative;overflow:hidden;">
        <div style="position:absolute;top:-18px;right:-18px;width:80px;height:80px;border-radius:50%;
            background:radial-gradient(circle,rgba(52,211,153,0.18) 0%,transparent 70%);"></div>
        <div style="font-size:28px;margin-bottom:6px;">🛒</div>
        <div style="font-family:'Orbitron',sans-serif;font-size:22px;font-weight:900;color:#34D399;letter-spacing:1px;">₹{avg_order:,}</div>
        <div style="font-family:'Rajdhani',sans-serif;font-size:11px;color:#94A3B8;letter-spacing:2px;margin-top:4px;">AVG ORDER VALUE</div>
        <div style="margin-top:10px;height:3px;border-radius:99px;background:linear-gradient(90deg,#34D399,transparent);"></div>
      </div>

      <!-- UNIQUE CITIES -->
      <div style="
        background:linear-gradient(135deg,#1f1200 0%,#1E293B 100%);
        border:1.5px solid #F97316;
        border-radius:16px;padding:22px 20px 18px;
        box-shadow:0 0 24px rgba(249,115,22,0.25),inset 0 1px 0 rgba(249,115,22,0.15);
        position:relative;overflow:hidden;">
        <div style="position:absolute;top:-18px;right:-18px;width:80px;height:80px;border-radius:50%;
            background:radial-gradient(circle,rgba(249,115,22,0.18) 0%,transparent 70%);"></div>
        <div style="font-size:28px;margin-bottom:6px;">🏙️</div>
        <div style="font-family:'Orbitron',sans-serif;font-size:26px;font-weight:900;color:#F97316;letter-spacing:1px;">{cities}</div>
        <div style="font-family:'Rajdhani',sans-serif;font-size:11px;color:#94A3B8;letter-spacing:2px;margin-top:4px;">UNIQUE CITIES</div>
        <div style="margin-top:10px;height:3px;border-radius:99px;background:linear-gradient(90deg,#F97316,transparent);"></div>
      </div>

    </div>
    """, unsafe_allow_html=True)

    if order_col:
        st.markdown("### 🏷️ Spending Tier Breakdown")
        high=len(df[df[order_col]>=7000]); medium=len(df[(df[order_col]>=3500)&(df[order_col]<7000)]); low=len(df[df[order_col]<3500]); total_r=len(df)
        st.markdown(f"""
        <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:16px;margin:16px 0;">
            <div style="background:var(--card);border:1.5px solid #2DD4BF;border-radius:14px;padding:20px;text-align:center;">
                <div style="font-size:32px;margin-bottom:6px;">💎</div>
                <div style="font-family:'Orbitron',sans-serif;font-size:28px;font-weight:900;color:#2DD4BF;">{high}</div>
                <div style="font-family:'Rajdhani',sans-serif;font-size:12px;color:var(--sub);letter-spacing:2px;margin-top:4px;">HIGH SPENDERS</div>
                <div style="font-size:11px;color:var(--sub-text);margin-top:4px;">Avg Order ≥ ₹7,000</div>
                <div style="margin-top:10px;height:4px;background:var(--border);border-radius:99px;"><div style="height:100%;width:{int(high/total_r*100)}%;background:#2DD4BF;border-radius:99px;"></div></div>
                <div style="font-size:11px;color:#2DD4BF;margin-top:4px;">{int(high/total_r*100)}%</div>
            </div>
            <div style="background:var(--card);border:1.5px solid #F59E0B;border-radius:14px;padding:20px;text-align:center;">
                <div style="font-size:32px;margin-bottom:6px;">⭐</div>
                <div style="font-family:'Orbitron',sans-serif;font-size:28px;font-weight:900;color:#F59E0B;">{medium}</div>
                <div style="font-family:'Rajdhani',sans-serif;font-size:12px;color:var(--sub);letter-spacing:2px;margin-top:4px;">MEDIUM SPENDERS</div>
                <div style="font-size:11px;color:var(--sub-text);margin-top:4px;">Avg Order ₹3,500–₹7,000</div>
                <div style="margin-top:10px;height:4px;background:var(--border);border-radius:99px;"><div style="height:100%;width:{int(medium/total_r*100)}%;background:#F59E0B;border-radius:99px;"></div></div>
                <div style="font-size:11px;color:#F59E0B;margin-top:4px;">{int(medium/total_r*100)}%</div>
            </div>
            <div style="background:var(--card);border:1.5px solid #94A3B8;border-radius:14px;padding:20px;text-align:center;">
                <div style="font-size:32px;margin-bottom:6px;">📦</div>
                <div style="font-family:'Orbitron',sans-serif;font-size:28px;font-weight:900;color:#94A3B8;">{low}</div>
                <div style="font-family:'Rajdhani',sans-serif;font-size:12px;color:var(--sub);letter-spacing:2px;margin-top:4px;">LOW SPENDERS</div>
                <div style="font-size:11px;color:var(--sub-text);margin-top:4px;">Avg Order &lt; ₹3,500</div>
                <div style="margin-top:10px;height:4px;background:var(--border);border-radius:99px;"><div style="height:100%;width:{int(low/total_r*100)}%;background:#94A3B8;border-radius:99px;"></div></div>
                <div style="font-size:11px;color:#94A3B8;margin-top:4px;">{int(low/total_r*100)}%</div>
            </div>
        </div>""", unsafe_allow_html=True)

def pg_data():
    st.markdown("## 📂 Master Database")
    df = get_df()
    if df is None: st.warning("No data loaded."); return
    tab1, tab2, tab3 = st.tabs(["🔍 View & Search", "✏️ Edit / Delete", "➕ Add Customer"])
    with tab1:
        col_f1, _, _ = st.columns([3, 1, 1])
        with col_f1:
            search = st.text_input("🔍 Search records", placeholder="Search any field...", label_visibility="collapsed")
        income_col = get_col(df,'income'); order_col = get_col(df,'order'); age_col = get_col(df,'age'); gender_col = get_col(df,'gender')
        c1,c2,c3,c4,c5,c6 = st.columns(6)
        show_high   = c1.checkbox("💎 High Income")
        show_young  = c2.checkbox("🔥 Age < 30")
        show_senior = c3.checkbox("🌟 Age > 50")
        show_male   = c4.checkbox("👨 Male")
        show_female = c5.checkbox("👩 Female")
        show_top    = c6.checkbox("🛒 Top Buyers")
        display_df = df.copy()
        if search:
            mask = display_df.apply(lambda r: search.lower() in r.astype(str).str.lower().str.cat(sep=' '), axis=1)
            display_df = display_df[mask]
        if show_high and income_col:   display_df = display_df[display_df[income_col] > 800000]
        if show_young and age_col:     display_df = display_df[display_df[age_col] < 30]
        if show_senior and age_col:    display_df = display_df[display_df[age_col] > 50]
        if show_male and gender_col:   display_df = display_df[display_df[gender_col].astype(str).str.lower() == 'male']
        if show_female and gender_col: display_df = display_df[display_df[gender_col].astype(str).str.lower() == 'female']
        if show_top and order_col:     display_df = display_df[display_df[order_col] >= display_df[order_col].quantile(0.8)]
        st.caption(f"📋 Showing **{len(display_df)}** of **{len(df)}** records")
        preview = display_df.head(100); col_names = list(preview.columns)
        color_map = {}
        if income_col: color_map[income_col] = '#2DD4BF'
        if order_col:  color_map[order_col]  = '#34D399'
        if age_col:    color_map[age_col]    = '#A78BFA'
        if gender_col: color_map[gender_col] = '#F472B6'
        header_cells = "".join(f"<th>{c}</th>" for c in col_names)
        rows_html = ""
        for _, row in preview.iterrows():
            cells = ""
            for c in col_names:
                val = row[c]
                if c in color_map: cells += f'<td style="color:{color_map[c]};font-weight:600;">{val}</td>'
                else: cells += f'<td>{val}</td>'
            rows_html += f"<tr>{cells}</tr>"
        st.markdown(f"""<div style="overflow-x:auto;max-height:480px;overflow-y:auto;border-radius:12px;border:1px solid var(--border);">
        <table class="color-table"><thead><tr>{header_cells}</tr></thead><tbody>{rows_html}</tbody></table></div>""", unsafe_allow_html=True)
        st.download_button("⬇ Export Filtered CSV", display_df.to_csv(index=False).encode('utf-8'), "customer_data_filtered.csv", "text/csv")
    with tab2:
        st.info("💡 Edit cells directly. Delete rows using the trash icon. Click **Save All Changes** when done.")
        edited = st.data_editor(df, use_container_width=True, num_rows="dynamic", height=460, key="data_editor_main")
        if st.button("💾 Save All Changes", use_container_width=True):
            st.session_state.df = edited.reset_index(drop=True)
            st.success("✅ Changes saved!"); st.rerun()
    with tab3:
        with st.form("add_form_inline"):
            col1, col2 = st.columns(2)
            with col1:
                cid = st.text_input("Customer ID *"); name = st.text_input("Name *")
                age = st.number_input("Age", 1, 120, 25); gender = st.selectbox("Gender", ["Male","Female","Other"])
            with col2:
                city = st.text_input("City")
                income = st.number_input("Annual Income (INR)", 0, 10000000, 500000, step=10000)
                order_val = st.number_input("Avg Order Value (INR)", 0, 500000, 3000, step=100)
            submitted = st.form_submit_button("💾 SAVE CUSTOMER", use_container_width=True)
        if submitted:
            if not cid or not name:
                st.error("Customer ID and Name are required.")
            else:
                new_row = {"Customer_ID": cid, "Name": name, "Age": age, "Gender": gender,
                           "City": city, "Annual_Income_INR": income, "Avg_Order_Value_INR": order_val}
                st.session_state.df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
                st.success("✅ Customer added!"); st.balloons()

def pg_viz():
    st.markdown("## 📈 Visualization & EDA")
    df = get_df()
    if df is None: st.warning("No data loaded."); return
    chart_map = {"Income Distribution":"income","Age Distribution":"age","Gender Split":"gender","Top Cities":"city","Income vs Order Value":"scatter","Income Segments":"segment","Correlation Heatmap":"heatmap","Gender Buying Power":"gbuy","Spending Tier Chart":"tier"}
    choice = st.selectbox("Select Chart", list(chart_map.keys())); key = chart_map[choice]
    income_col = get_col(df,'income'); order_col = get_col(df,'order'); age_col = get_col(df,'age'); gender_col = get_col(df,'gender'); city_col = get_col(df,'city')
    fig, ax = plt.subplots(figsize=(11, 4.5)); dark_style(fig, ax); done = False
    if key == "income" and income_col:
        data = df[income_col].dropna()
        n, bins, patches = ax.hist(data, bins=25, edgecolor='none')
        cmap_colors = plt.cm.cool(np.linspace(0.2, 1.0, len(patches)))
        for patch, color in zip(patches, cmap_colors): patch.set_facecolor(color); patch.set_alpha(0.92)
        ax.set_title("Annual Income Distribution", fontsize=13, fontweight='bold'); ax.set_xlabel("Income (INR)"); done = True
    elif key == "age" and age_col:
        data = df[age_col].dropna()
        n, bins, patches = ax.hist(data, bins=20, edgecolor='none')
        cmap_colors = plt.cm.plasma(np.linspace(0.3, 0.95, len(patches)))
        for patch, color in zip(patches, cmap_colors): patch.set_facecolor(color); patch.set_alpha(0.9)
        ax.set_title("Age Distribution", fontsize=13, fontweight='bold'); ax.set_xlabel("Age"); done = True
    elif key == "gender" and gender_col:
        plt.close(fig); fig, ax = plt.subplots(figsize=(6, 4.5)); dark_style(fig, ax)
        gc = df[gender_col].dropna().value_counts(); colors_pie = ["#2DD4BF","#8B5CF6","#F59E0B"][:len(gc)]
        ax.pie(gc.values, labels=gc.index, autopct='%1.1f%%', colors=colors_pie, startangle=90, wedgeprops=dict(width=0.6))
        ax.set_title("Gender Split", fontsize=13); done = True
    elif key == "city" and city_col:
        top = df[city_col].value_counts().head(10); colors_city = plt.cm.turbo(np.linspace(0.1, 0.9, len(top)))
        bars = ax.barh(top.index[::-1], top.values[::-1], color=colors_city[::-1], alpha=0.88, height=0.6)
        for b, v in zip(bars, top.values[::-1]): ax.text(b.get_width()+0.2, b.get_y()+b.get_height()/2, str(v), va='center', fontsize=9, fontweight='bold')
        ax.set_title("Top 10 Cities", fontsize=13); done = True
    elif key == "scatter" and income_col and order_col:
        sc = ax.scatter(df[income_col], df[order_col], c=df[order_col], cmap='cool', alpha=0.65, s=50, edgecolors='none')
        plt.colorbar(sc, ax=ax, label='Avg Order Value')
        ax.set_title("Income vs Avg Order Value", fontsize=13); ax.set_xlabel("Annual Income (INR)"); ax.set_ylabel("Avg Order Value (INR)"); done = True
    elif key == "segment" and income_col:
        bins_=[0,300000,600000,900000,1200000,float('inf')]; lbls=["<3L","3-6L","6-9L","9-12L","12L+"]
        seg = pd.cut(df[income_col], bins=bins_, labels=lbls); cnt = seg.value_counts().reindex(lbls)
        colors = ["#94A3B8","#34D399","#2DD4BF","#6366F1","#F59E0B"]
        bars = ax.bar(cnt.index, cnt.values, color=colors, alpha=0.92, width=0.55, edgecolor='none')
        for b, v in zip(bars, cnt.values): ax.text(b.get_x()+b.get_width()/2, b.get_height()+0.5, str(v), ha='center', fontsize=10, fontweight='bold')
        ax.set_title("Customer Income Segments", fontsize=13); done = True
    elif key == "heatmap":
        plt.close(fig); fig, ax = plt.subplots(figsize=(11, 4.5)); dark_style(fig, ax)
        num_cols = df.select_dtypes(include=np.number).columns.tolist()
        if num_cols:
            corr = df[num_cols].corr()
            sns.heatmap(corr, ax=ax, cmap="coolwarm", annot=True, fmt=".2f", linewidths=0.5, annot_kws={"size":9})
            ax.set_title("Feature Correlation Heatmap", fontsize=13); done = True
    elif key == "gbuy" and gender_col and order_col:
        gdata = df.groupby(gender_col)[order_col].mean().sort_values(); colors_g = ["#2DD4BF","#8B5CF6","#F59E0B"][:len(gdata)]
        bars = ax.bar(gdata.index, gdata.values, color=colors_g, alpha=0.9, width=0.5)
        for b, v in zip(bars, gdata.values): ax.text(b.get_x()+b.get_width()/2, b.get_height()+200, f"₹{int(v):,}", ha='center', fontsize=10, fontweight='bold')
        ax.set_title("Gender-wise Avg Order Value", fontsize=13); done = True
    elif key == "tier" and order_col:
        high = len(df[df[order_col]>=7000]); medium = len(df[(df[order_col]>=3500)&(df[order_col]<7000)]); low = len(df[df[order_col]<3500])
        bars = ax.bar(["💎 High\n(≥₹7000)","⭐ Medium\n(₹3500-7000)","📦 Low\n(<₹3500)"], [high,medium,low], color=["#2DD4BF","#F59E0B","#94A3B8"], alpha=0.9, width=0.5)
        for b, v in zip(bars, [high,medium,low]): ax.text(b.get_x()+b.get_width()/2, b.get_height()+0.5, str(v), ha='center', fontsize=11, fontweight='bold')
        ax.set_title("Spending Tier Distribution", fontsize=13); done = True
    if not done: ax.text(0.5, 0.5, "Column not available in dataset", transform=ax.transAxes, ha='center', fontsize=13)
    plt.tight_layout(); st.pyplot(fig, use_container_width=True); plt.close(fig)

def pg_cluster():
    st.markdown("## 🧠 AI Clustering Engine")
    df = get_df()
    if df is None: st.warning("No data loaded."); return
    income_col = get_col(df,'income'); order_col = get_col(df,'order'); age_col = get_col(df,'age')
    if not income_col or not order_col: st.error("Income and Order Value columns are needed."); return
    col1, col2, col3 = st.columns([2,1,1])
    with col1: k = st.slider("Number of Clusters (K)", 2, 8, 4)
    with col2: elbow_btn = st.button("📈 Elbow Method", use_container_width=True)
    with col3: use_3d = st.toggle("3-Feature Mode", value=False)
    req_cols = [income_col, order_col]
    if use_3d and age_col: req_cols.append(age_col)
    X_raw = df[req_cols].dropna(); scaler = StandardScaler(); X_scaled = scaler.fit_transform(X_raw)
    km = KMeans(n_clusters=k, n_init=10, random_state=42); km.fit(X_scaled)
    df2 = df.copy(); df2.loc[X_raw.index,'Cluster'] = km.labels_
    cluster_avg_order = df2.groupby('Cluster')[order_col].mean()
    sorted_clusters = cluster_avg_order.sort_values(ascending=False)
    tier_map = {}
    n = len(sorted_clusters)
    for i, ci in enumerate(sorted_clusters.index):
        if i < n // 3: tier_map[ci] = "💎 High Spender"
        elif i < 2 * n // 3: tier_map[ci] = "⭐ Medium Spender"
        else: tier_map[ci] = "📦 Low Spender"
    df2['Cluster_Name'] = df2['Cluster'].apply(lambda x: tier_map.get(int(x), f"Segment {int(x)}") if pd.notna(x) else "")
    st.session_state.df = df2
    palette = ["#2DD4BF","#6366F1","#F59E0B","#34D399","#F87171","#A78BFA","#FB923C","#38BDF8"]
    fig, axes = plt.subplots(1, 2, figsize=(14, 5)); dark_style(fig)
    theme = get_theme()
    for ax in axes:
        ax.set_facecolor('#1E293B' if theme=='dark' else '#FFFFFF')
        ax.tick_params(colors='#94A3B8' if theme=='dark' else '#64748B')
        for sp in ax.spines.values(): sp.set_color('#334155' if theme=='dark' else '#E2E8F0')
    ax1 = axes[0]
    for i in range(k):
        mask = df2['Cluster']==i; sub = df2[mask]; seg_name = tier_map.get(i, f"Segment {i}")
        ax1.scatter(sub[income_col], sub[order_col], label=seg_name, color=palette[i%len(palette)], alpha=0.75, s=60, edgecolors='none')
    centroids_orig = scaler.inverse_transform(km.cluster_centers_)
    for i, c in enumerate(centroids_orig): ax1.scatter(c[0], c[1], marker='*', s=280, color=palette[i%len(palette)], edgecolors='white', linewidths=1, zorder=5)
    ax1.set_title(f"K-Means Clusters (K={k})", fontsize=11); ax1.set_xlabel("Annual Income (INR)"); ax1.set_ylabel("Avg Order Value (INR)")
    ax1.legend(loc='upper left', facecolor='#1E293B', edgecolor='#334155', fontsize=7)
    ax2 = axes[1]; cluster_counts = df2['Cluster'].value_counts().sort_index()
    bars = ax2.barh(range(len(cluster_counts)), cluster_counts.values, color=[palette[int(i)%len(palette)] for i in cluster_counts.index], alpha=0.85, height=0.6)
    ax2.set_yticks(range(len(cluster_counts))); ax2.set_yticklabels([tier_map.get(int(i), f"Seg {i}") for i in cluster_counts.index], fontsize=8)
    for b, v in zip(bars, cluster_counts.values): ax2.text(b.get_width()+0.5, b.get_y()+b.get_height()/2, str(v), va='center', fontsize=9)
    ax2.set_title("Cluster Size Distribution", fontsize=11); ax2.set_xlabel("Number of Customers")
    plt.tight_layout(pad=2); st.pyplot(fig, use_container_width=True); plt.close(fig)
    st.markdown("### 🎯 Cluster Segment Profiles")
    grp_cols = [c for c in [income_col, order_col, age_col] if c]
    summary = df2.groupby('Cluster')[grp_cols].mean().round(0); summary['Size'] = df2['Cluster'].value_counts().sort_index(); summary['Segment'] = [tier_map.get(int(i), f"Segment {i}") for i in summary.index]
    cols = st.columns(min(k, 4))
    for idx, (ci, row) in enumerate(summary.iterrows()):
        with cols[idx % len(cols)]:
            clr = palette[int(ci)%len(palette)]; inc_v = int(row[income_col]) if income_col in row else 0; ord_v = int(row[order_col]) if order_col in row else 0
            age_v = int(row[age_col]) if age_col and age_col in row else 0; size_v = int(row['Size']); seg_nm = row['Segment']
            st.markdown(f"""
            <div style="background:var(--card);border:1.5px solid {clr};border-radius:12px;padding:16px;margin-bottom:10px;">
                <div style="font-family:'Orbitron',sans-serif;font-size:11px;color:{clr};letter-spacing:2px;margin-bottom:6px;">CLUSTER {int(ci)}</div>
                <div style="font-size:13px;color:var(--text);font-weight:700;margin-bottom:10px;">{seg_nm}</div>
                <div style="display:grid;grid-template-columns:1fr 1fr;gap:6px;">
                    <div style="background:var(--card2);border-radius:8px;padding:8px;text-align:center;"><div style="font-size:9px;color:var(--sub-text);letter-spacing:1px;">CUSTOMERS</div><div style="font-size:16px;color:{clr};font-weight:900;font-family:'Orbitron',sans-serif;">{size_v}</div></div>
                    <div style="background:var(--card2);border-radius:8px;padding:8px;text-align:center;"><div style="font-size:9px;color:var(--sub-text);letter-spacing:1px;">AVG AGE</div><div style="font-size:16px;color:#A78BFA;font-weight:900;font-family:'Orbitron',sans-serif;">{age_v if age_v else 'N/A'}</div></div>
                    <div style="background:var(--card2);border-radius:8px;padding:8px;text-align:center;"><div style="font-size:9px;color:var(--sub-text);letter-spacing:1px;">AVG INCOME</div><div style="font-size:12px;color:#2DD4BF;font-weight:700;font-family:'Space Mono',monospace;">₹{inc_v:,}</div></div>
                    <div style="background:var(--card2);border-radius:8px;padding:8px;text-align:center;"><div style="font-size:9px;color:var(--sub-text);letter-spacing:1px;">AVG ORDER</div><div style="font-size:12px;color:#34D399;font-weight:700;font-family:'Space Mono',monospace;">₹{ord_v:,}</div></div>
                </div>
            </div>""", unsafe_allow_html=True)
    if elbow_btn:
        st.markdown("### 📈 Elbow Method")
        inertias = [KMeans(n_clusters=kv, n_init=10, random_state=42).fit(X_scaled).inertia_ for kv in range(2, 11)]
        fig2, ax2 = plt.subplots(figsize=(8, 3.5)); dark_style(fig2, ax2)
        ax2.plot(range(2, 11), inertias, marker='o', color='#2DD4BF', linewidth=2, markersize=8); ax2.fill_between(range(2, 11), inertias, alpha=0.1, color='#2DD4BF')
        ax2.set_xlabel("K"); ax2.set_ylabel("Inertia"); ax2.set_title("Elbow Method — Optimal K at the bend", fontsize=12)
        plt.tight_layout(); st.pyplot(fig2, use_container_width=True); plt.close(fig2)

# ═══════════════════════════════════════════════════════════
# CAMPAIGN PAGE — Email ONLY, no WhatsApp
# ═══════════════════════════════════════════════════════════
def pg_campaign():
    st.markdown("## 🎯 AI Campaign Generator")
    st.markdown("""
    <div style="background:var(--chat-ai);border-left:3px solid var(--purple);border-radius:0 10px 10px 0;padding:12px 16px;margin-bottom:20px;font-size:13px;color:var(--sub);">
    🤖 <strong style="color:var(--purple);">Smart Campaign Engine</strong> — Generate email campaigns and send directly to your customers!
    </div>""", unsafe_allow_html=True)

    email_configured = bool(st.session_state.get("sender_email") and st.session_state.get("sender_app_password"))

    if email_configured:
        st.markdown(f"""<div style="background:rgba(52,211,153,0.1);border:1px solid #34D399;border-radius:8px;padding:8px 14px;font-size:12px;color:#34D399;margin-bottom:16px;">✅ Email ready — {st.session_state.sender_email}</div>""", unsafe_allow_html=True)
    else:
        st.markdown("""<div style="background:rgba(249,115,22,0.1);border:1px solid #F97316;border-radius:8px;padding:8px 14px;font-size:12px;color:#F97316;margin-bottom:16px;">⚠️ Email not configured — go to ✉️ Email Settings to set up Gmail</div>""", unsafe_allow_html=True)

    df = get_df()
    if df is None: st.warning("No data loaded."); return
    order_col = get_col(df,'order'); income_col = get_col(df,'income'); age_col = get_col(df,'age'); city_col = get_col(df,'city')

    col1, col2 = st.columns(2)
    with col1:
        segment = st.selectbox("🎯 Target Segment", ["💎 High Spenders (≥₹7,000)", "⭐ Medium Spenders (₹3,500-7,000)", "📦 Low Spenders (<₹3,500)", "🔥 Young Customers (Age<30)", "🌟 Senior Customers (Age>50)", "💰 High Income (>₹10L)"])
    with col2:
        campaign_goal = st.selectbox("🎪 Campaign Goal", ["Boost Sales", "Reduce Churn", "Re-engagement", "New Product Launch", "Festival Offer", "Loyalty Reward", "Referral Program"])

    brand_name    = st.text_input("🏷️ Brand Name (optional)", placeholder="e.g. ShopEasy, StyleHub...")
    special_offer = st.text_input("💸 Special Offer / Discount (optional)", placeholder="e.g. 30% off, Buy 2 Get 1, Free shipping...")

    if st.button("⚡ GENERATE CAMPAIGN", use_container_width=True):
        seg_stats = {}
        if order_col:
            if "High Spenders" in segment:      seg_df = df[df[order_col]>=7000]
            elif "Medium Spenders" in segment:   seg_df = df[(df[order_col]>=3500)&(df[order_col]<7000)]
            elif "Low Spenders" in segment:      seg_df = df[df[order_col]<3500]
            elif "Young" in segment and age_col: seg_df = df[df[age_col]<30] if age_col else df
            elif "Senior" in segment and age_col:seg_df = df[df[age_col]>50] if age_col else df
            elif "High Income" in segment and income_col: seg_df = df[df[income_col]>1000000] if income_col else df
            else: seg_df = df
            seg_stats['count'] = len(seg_df)
            if income_col and len(seg_df): seg_stats['avg_income'] = int(seg_df[income_col].mean())
            if order_col and len(seg_df):  seg_stats['avg_order']  = int(seg_df[order_col].mean())
            if age_col and len(seg_df):    seg_stats['avg_age']    = int(seg_df[age_col].mean())
            if city_col and len(seg_df):   seg_stats['top_city']   = seg_df[city_col].mode()[0]

        with st.spinner("✍️ Generating your email campaign..."):
            time.sleep(0.8)
            campaign_text = generate_campaign(segment, campaign_goal, brand_name, special_offer, seg_stats)

        st.session_state['last_campaign_text']    = campaign_text
        st.session_state['last_campaign_segment'] = segment
        st.session_state['last_campaign_brand']   = brand_name

        st.markdown("### 📋 Generated Campaign")
        st.markdown(f'<div class="campaign-card">{campaign_text}</div>', unsafe_allow_html=True)
        st.download_button("⬇ Download Campaign", campaign_text.encode('utf-8'),
            f"campaign_{segment[:10].strip()}.txt", "text/plain")
        if seg_stats:
            st.markdown(f"""
            <div style="background:var(--card);border:1px solid var(--border);border-radius:10px;padding:12px;margin-top:12px;display:flex;gap:20px;flex-wrap:wrap;">
                <span style="font-size:12px;color:var(--sub);">📊 Segment Size: <strong style="color:#2DD4BF;">{seg_stats.get('count',0)} customers</strong></span>
                {'<span style="font-size:12px;color:var(--sub);">💰 Avg Income: <strong style="color:#2DD4BF;">₹' + f"{seg_stats.get('avg_income',0):,}" + '</strong></span>' if 'avg_income' in seg_stats else ''}
                {'<span style="font-size:12px;color:var(--sub);">🛒 Avg Order: <strong style="color:#34D399;">₹' + f"{seg_stats.get('avg_order',0):,}" + '</strong></span>' if 'avg_order' in seg_stats else ''}
            </div>""", unsafe_allow_html=True)

    # ── EMAIL SEND SECTION ────────────────────────────────────
    if st.session_state.get('last_campaign_text'):
        st.markdown("""<div class="email-section"><div class="email-section-title">📧 SEND THIS CAMPAIGN VIA EMAIL</div></div>""", unsafe_allow_html=True)
        with st.container():
            st.markdown("#### 📧 Send Campaign Email")
            send_mode = st.radio("Send to:", ["Single recipient", "Multiple recipients (comma-separated)", "All customers in dataset (uses Email column)"], horizontal=True)
            valid_recipients = []

            if send_mode == "Single recipient":
                ri = st.text_input("📬 Recipient Email", placeholder="customer@gmail.com")
                if ri and is_valid_email(ri): valid_recipients = [ri.strip()]
                elif ri: st.warning("⚠️ Invalid email address.")

            elif send_mode == "Multiple recipients (comma-separated)":
                ri = st.text_area("📬 Emails (comma or newline separated)", placeholder="a@gmail.com, b@gmail.com", height=100)
                if ri:
                    raw = [e.strip() for e in ri.replace('\n',',').split(',') if e.strip()]
                    valid_recipients = [e for e in raw if is_valid_email(e)]
                    invalid = [e for e in raw if not is_valid_email(e)]
                    if valid_recipients: st.success(f"✅ {len(valid_recipients)} valid email(s) found.")
                    if invalid: st.warning(f"⚠️ Skipping {len(invalid)} invalid: {', '.join(invalid[:5])}")

            else:
                df2 = get_df()
                email_col = get_col(df2,'email','gmail','mail') if df2 is not None else None
                if df2 is not None and email_col:
                    emails_from_db = df2[email_col].dropna().astype(str).tolist()
                    valid_recipients = [e.strip() for e in emails_from_db if is_valid_email(e.strip())]
                    st.info(f"📊 Found **{len(valid_recipients)}** valid emails in column: `{email_col}`")
                else:
                    st.error("❌ No email column found in your dataset.")

            default_subject = f"🎯 {st.session_state.get('last_campaign_brand','') or 'Exclusive'} — Special Offer for You!"
            email_subject = st.text_input("✉️ Email Subject", value=default_subject)
            send_as_html  = st.checkbox("Send as beautiful HTML email (recommended)", value=True)

            col_send, col_preview = st.columns(2)
            with col_preview:
                if st.button("👁️ Preview Email", use_container_width=True):
                    html_prev = build_html_email(email_subject, st.session_state.get('last_campaign_text',''), st.session_state.get('last_campaign_brand','Brand'), st.session_state.get('last_campaign_segment',''), st.session_state.get('username','Admin'))
                    st.components.v1.html(html_prev, height=500, scrolling=True)

            with col_send:
                send_clicked = st.button(f"📤 SEND TO {len(valid_recipients)} RECIPIENT(S)" if valid_recipients else "📤 SEND EMAIL", use_container_width=True, disabled=(not valid_recipients or not email_configured))

            if send_clicked:
                progress_bar = st.progress(0, text="Preparing to send...")
                success_count = 0; fail_count = 0; fail_list = []
                campaign_body = st.session_state.get('last_campaign_text','')
                html_body = build_html_email(email_subject, campaign_body, st.session_state.get('last_campaign_brand','Brand'), st.session_state.get('last_campaign_segment',''), st.session_state.get('username','Admin')) if send_as_html else None
                for i, recipient in enumerate(valid_recipients):
                    progress_bar.progress(int((i/len(valid_recipients))*100), text=f"Sending to {recipient} ({i+1}/{len(valid_recipients)})...")
                    ok, msg = send_email_smtp(st.session_state.sender_email, st.session_state.sender_app_password, recipient, email_subject, campaign_body, html_body)
                    if ok: success_count += 1
                    else: fail_count += 1; fail_list.append(f"{recipient}: {msg}")
                    time.sleep(0.3)
                progress_bar.progress(100, text="Done!")
                if success_count > 0: st.success(f"✅ Successfully sent to **{success_count}** recipient(s)!")
                if fail_count > 0:
                    st.error(f"❌ Failed to send to {fail_count} recipient(s):")
                    for fl in fail_list: st.caption(f"• {fl}")

    # ── Campaign Ideas ────────────────────────────────────────
    st.markdown("---")
    st.markdown("### 💡 Campaign Ideas by Segment")
    ideas = [
        ("💎 High Spenders", "#2DD4BF", "VIP early access → Luxury bundles → Personal account manager → Invite-only events"),
        ("⭐ Medium Spenders", "#F59E0B", "Loyalty points boost → Mid-season sale → Upgrade nudge → Referral bonus"),
        ("📦 Low Spenders", "#94A3B8", "First purchase discount → Cashback deals → Budget combos → Free shipping threshold"),
        ("🔥 Young Customers", "#EC4899", "Social media contests → Flash sales → Trend drops → Influencer collabs"),
        ("🌟 Senior Customers", "#A78BFA", "Easy returns → Health bundles → Convenience delivery → Festive gifting"),
    ]
    idea_cols = st.columns(len(ideas))
    for col, (seg, clr, idea) in zip(idea_cols, ideas):
        with col:
            st.markdown(f"""<div style="background:var(--card);border:1px solid {clr}44;border-radius:10px;padding:14px;">
            <div style="font-size:12px;color:{clr};font-weight:700;margin-bottom:8px;">{seg}</div>
            <div style="font-size:11px;color:var(--sub);line-height:1.6;">{idea}</div></div>""", unsafe_allow_html=True)

def pg_lookalike():
    st.markdown("## 🎯 Lookalike Customer Finder")
    st.markdown("""
    <div style="background:rgba(249,115,22,0.08);border-left:3px solid #F97316;border-radius:0 10px 10px 0;padding:12px 16px;margin-bottom:20px;font-size:13px;color:var(--sub);">
    🔍 Pick your best customer → AI finds the <strong style="color:#F97316;">10 most similar customers</strong> using ML similarity scoring.
    </div>""", unsafe_allow_html=True)
    df = get_df()
    if df is None: st.warning("No data loaded."); return
    income_col = get_col(df,'income'); order_col = get_col(df,'order'); age_col = get_col(df,'age')
    name_col   = get_col(df,'name','customer_name'); city_col = get_col(df,'city')
    if not income_col or not order_col: st.error("Need Income and Order Value columns."); return
    search = st.text_input("🔍 Search your champion customer", placeholder="Type name or ID...")
    if not search.strip(): st.info("👆 Type a customer name or ID above."); return
    mask = df.apply(lambda r: search.lower() in r.astype(str).str.lower().str.cat(sep=' '), axis=1)
    results = df[mask]
    if results.empty: st.warning("No customer found."); return
    if len(results) > 1 and name_col:
        sel = st.selectbox("Multiple matches:", results[name_col].tolist())
        seed_row = results[results[name_col]==sel].iloc[0]
    else:
        seed_row = results.iloc[0]
    nm = str(seed_row.get(name_col,'Unknown')) if name_col else "Selected Customer"
    inc = float(seed_row.get(income_col,0) or 0); ord_v = float(seed_row.get(order_col,0) or 0)
    bg_c, txt_c = get_avatar_color(nm); initials = "".join([p[0].upper() for p in nm.split()[:2]])
    tier_nm, tier_clr = spending_tier(ord_v)
    st.markdown(f"""
    <div style="background:var(--card);border:2px solid {tier_clr};border-radius:14px;padding:20px;margin-bottom:20px;display:flex;align-items:center;gap:16px;">
        <div style="width:56px;height:56px;border-radius:50%;background:{bg_c};color:{txt_c};display:flex;align-items:center;justify-content:center;font-family:'Orbitron',sans-serif;font-size:16px;font-weight:900;">{initials}</div>
        <div>
            <div style="font-family:'Orbitron',sans-serif;font-size:14px;color:var(--text);">🎯 SEED: {nm}</div>
            <div style="font-size:12px;color:var(--sub-text);margin-top:4px;">Income: ₹{int(inc):,} · Avg Order: ₹{int(ord_v):,} · Tier: {tier_nm}</div>
        </div>
    </div>""", unsafe_allow_html=True)
    n_results = st.slider("Number of lookalikes", 5, 20, 10)
    if st.button("🔍 FIND LOOKALIKES", use_container_width=True):
        feat_cols = [c for c in [income_col, order_col, age_col] if c]
        df_feat = df[feat_cols].fillna(df[feat_cols].mean())
        scaler = StandardScaler(); scaled = scaler.fit_transform(df_feat)
        seed_idx = seed_row.name
        seed_scaled = scaled[df.index.get_loc(seed_idx)] if seed_idx in df.index else scaled[0]
        from numpy.linalg import norm
        similarities = []
        for i, row_scaled in enumerate(scaled):
            if df.index[i] == seed_idx: continue
            cos_sim = np.dot(seed_scaled, row_scaled) / (norm(seed_scaled) * norm(row_scaled) + 1e-9)
            similarities.append((i, cos_sim))
        similarities.sort(key=lambda x: -x[1])
        top_indices = [df.index[i] for i, _ in similarities[:n_results]]
        top_scores  = [s for _, s in similarities[:n_results]]
        st.markdown(f"### 🏆 Top {n_results} Lookalikes")
        cols = st.columns(2)
        for idx_pos, (row_idx, score) in enumerate(zip(top_indices, top_scores)):
            row = df.loc[row_idx]
            with cols[idx_pos % 2]:
                rnm   = str(row.get(name_col,'N/A')) if name_col else f"Customer {row_idx}"
                rinc  = float(row.get(income_col,0) or 0); rord = float(row.get(order_col,0) or 0)
                rcity = str(row.get(city_col,'N/A')) if city_col else 'N/A'
                rbg, rtxt = get_avatar_color(rnm); rinitials = "".join([p[0].upper() for p in rnm.split()[:2]])
                rtier_nm, rtier_clr = spending_tier(rord); match_pct = int(score * 100)
                st.markdown(f"""
                <div style="background:var(--card);border:1px solid {rtier_clr}44;border-radius:10px;padding:14px;margin-bottom:10px;">
                    <div style="display:flex;align-items:center;gap:10px;">
                        <div style="width:36px;height:36px;border-radius:50%;background:{rbg};color:{rtxt};display:flex;align-items:center;justify-content:center;font-size:11px;font-weight:900;">{rinitials}</div>
                        <div style="flex:1;">
                            <div style="font-size:14px;color:var(--text);font-weight:700;">{rnm}</div>
                            <div style="font-size:11px;color:var(--sub-text);">📍 {rcity} · {rtier_nm}</div>
                        </div>
                        <div style="text-align:right;">
                            <div style="font-family:'Orbitron',sans-serif;font-size:16px;color:#2DD4BF;font-weight:900;">{match_pct}%</div>
                            <div style="font-size:9px;color:var(--sub-text);">MATCH</div>
                        </div>
                    </div>
                    <div style="margin-top:10px;height:4px;background:var(--border);border-radius:99px;overflow:hidden;">
                        <div style="height:100%;width:{match_pct}%;background:linear-gradient(90deg,#2DD4BF,#8B5CF6);border-radius:99px;"></div>
                    </div>
                </div>""", unsafe_allow_html=True)

def pg_whatif():
    st.markdown("## 🎛️ Customer Prediction Simulator")
    col1, col2 = st.columns([1.2, 1])
    with col1:
        st.markdown(f'<div style="background:var(--side);border:1px solid var(--border);border-radius:14px;padding:20px;margin-bottom:12px;"><div style="font-family:Orbitron,sans-serif;font-size:12px;color:var(--accent);letter-spacing:2px;margin-bottom:16px;">⚙️ INPUT PARAMETERS</div>', unsafe_allow_html=True)
        sim_income  = st.slider("💰 Annual Income (INR)", 100000, 3000000, 800000, step=50000)
        sim_age     = st.slider("🎂 Age", 18, 70, 30)
        sim_score   = st.slider("🛒 Spending Score (1-100)", 1, 100, 60)
        sim_orders  = st.slider("📦 Orders / Year", 1, 100, 20)
        sim_tenure  = st.slider("📅 Customer Tenure (months)", 1, 120, 24)
        st.markdown("</div>", unsafe_allow_html=True)
    with col2:
        sim_order_val = sim_score * 100
        tier_name, tier_color = spending_tier(sim_order_val)
        if sim_order_val >= 7000: emoji="💎"; seg_desc="Top-tier, high-spending customer"
        elif sim_order_val >= 3500: emoji="⭐"; seg_desc="Mid-range spending customer"
        else: emoji="📦"; seg_desc="Budget-conscious, lower spending customer"
        est_ltv    = int((sim_income * 0.04) + (sim_score * sim_orders * 80) + (sim_tenure * 200))
        churn_risk = max(5, min(95, 100 - sim_score - (sim_tenure // 4)))
        rec_dummy  = {"Annual_Income_INR": sim_income, "Avg_Order_Value_INR": sim_order_val, "Age": sim_age}
        rec_text   = recommend(rec_dummy)
        churn_color = "#F87171" if churn_risk > 60 else "#34D399"
        bar_grad    = "#F87171" if churn_risk > 60 else "#F59E0B"
        st.markdown(f"""
        <div style="background:var(--card);border:1.5px solid {tier_color};border-radius:16px;padding:24px;">
            <div style="text-align:center;margin-bottom:16px;">
                <div style="font-size:44px;margin-bottom:6px;">{emoji}</div>
                <div style="font-family:Orbitron,sans-serif;font-size:18px;font-weight:900;color:{tier_color};">{tier_name}</div>
                <div style="font-family:Rajdhani,sans-serif;font-size:12px;color:var(--sub-text);margin-top:4px;">{seg_desc}</div>
            </div>
            <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-bottom:16px;">
                <div class="whatif-metric"><div style="font-size:9px;color:var(--sub-text);letter-spacing:1.5px;">PREDICTED LTV</div><div style="font-size:16px;color:#2DD4BF;font-weight:700;font-family:Space Mono,monospace;">&#8377;{est_ltv:,}</div></div>
                <div class="whatif-metric"><div style="font-size:9px;color:var(--sub-text);letter-spacing:1.5px;">CHURN RISK</div><div style="font-size:16px;color:{churn_color};font-weight:700;font-family:Space Mono,monospace;">{churn_risk}%</div></div>
                <div class="whatif-metric"><div style="font-size:9px;color:var(--sub-text);letter-spacing:1.5px;">EST. ORDERS/YR</div><div style="font-size:16px;color:#F59E0B;font-weight:700;font-family:Space Mono,monospace;">{sim_orders}</div></div>
                <div class="whatif-metric"><div style="font-size:9px;color:var(--sub-text);letter-spacing:1.5px;">TENURE</div><div style="font-size:16px;color:#A78BFA;font-weight:700;font-family:Space Mono,monospace;">{sim_tenure}mo</div></div>
            </div>
            <div style="margin-bottom:14px;">
                <div style="font-size:9px;color:var(--sub-text);letter-spacing:1.5px;margin-bottom:5px;">CHURN RISK METER</div>
                <div style="height:8px;background:var(--border);border-radius:99px;overflow:hidden;"><div style="height:100%;border-radius:99px;width:{churn_risk}%;background:linear-gradient(90deg,#34D399,{bar_grad});"></div></div>
            </div>
            <div class="nasee-rec">💡 {rec_text}</div>
        </div>""", unsafe_allow_html=True)

def pg_recommendations():
    st.markdown("## 💡 Recommendation Engine")
    df = get_df()
    if df is None: st.warning("No data loaded."); return
    income_col = get_col(df,'income'); order_col = get_col(df,'order'); age_col = get_col(df,'age')
    name_col = get_col(df,'name','customer_name','cust_name'); gender_col = get_col(df,'gender'); city_col = get_col(df,'city')
    col_s, col_f = st.columns([2, 1])
    with col_s: search_query = st.text_input("🔍 Search customer", placeholder="Type to search...", label_visibility="collapsed")
    with col_f: tier_filter = st.selectbox("🏷️ Filter", ["All","💎 High Spenders","⭐ Medium Spenders","📦 Low Spenders"], label_visibility="collapsed")
    show_df = df.copy()
    if order_col and tier_filter != "All":
        if "High" in tier_filter:    show_df = show_df[show_df[order_col] >= 7000]
        elif "Medium" in tier_filter: show_df = show_df[(show_df[order_col] >= 3500) & (show_df[order_col] < 7000)]
        else:                         show_df = show_df[show_df[order_col] < 3500]
    if search_query.strip():
        mask = show_df.apply(lambda r: search_query.lower() in r.astype(str).str.lower().str.cat(sep=' '), axis=1)
        show_df = show_df[mask]
    total_found = len(show_df)
    st.caption(f"🔎 Showing **{total_found}** customer(s)")
    if total_found == 0:
        st.markdown("""<div style="text-align:center;padding:40px;color:var(--sub);font-size:16px;">😔 No customers found.</div>""", unsafe_allow_html=True)
        return
    page_size = 12; total_pages = max(1, (total_found + page_size - 1) // page_size)
    if 'rec_page' not in st.session_state: st.session_state.rec_page = 0
    if st.session_state.get('_last_rec_query') != (search_query, tier_filter):
        st.session_state.rec_page = 0; st.session_state._last_rec_query = (search_query, tier_filter)
    page = st.session_state.rec_page; start = page * page_size; page_df = show_df.iloc[start:start+page_size]
    cols = st.columns(2)
    for i, (_, row) in enumerate(page_df.iterrows()):
        with cols[i % 2]:
            nm    = str(row.get(name_col, f"Customer {i+1}")) if name_col else f"Customer {i+1}"
            inc   = row.get(income_col, 0) if income_col else 0
            ord_v = row.get(order_col, 0) if order_col else 0
            age   = row.get(age_col, 'N/A') if age_col else 'N/A'
            city  = row.get(city_col, 'N/A') if city_col else 'N/A'
            gender = row.get(gender_col, '') if gender_col else ''
            try: inc = float(inc)
            except: inc = 0
            try: ord_v = float(ord_v)
            except: ord_v = 0
            tier_nm, tier_clr = spending_tier(ord_v)
            rec = recommend({'Annual_Income_INR': inc, 'Avg_Order_Value_INR': ord_v, 'Age': age if isinstance(age, (int, float)) else 0})
            initials = "".join([p[0].upper() for p in nm.split()[:2]]); bg_c, txt_c = get_avatar_color(nm)
            st.markdown(f"""
            <div style="background:var(--card);border:1px solid {tier_clr}33;border-radius:12px;padding:16px;margin-bottom:12px;">
                <div style="display:flex;align-items:center;gap:12px;margin-bottom:10px;">
                    <div style="width:44px;height:44px;border-radius:50%;background:{bg_c};color:{txt_c};display:flex;align-items:center;justify-content:center;font-family:'Orbitron',sans-serif;font-size:13px;font-weight:900;flex-shrink:0;">{initials}</div>
                    <div style="flex:1;">
                        <div style="font-size:15px;font-weight:700;color:var(--text);">{nm}</div>
                        <div style="font-size:11px;color:var(--sub-text);">📍 {city} · {gender} · 🎂 {age}</div>
                    </div>
                    <span style="background:{tier_clr}22;border:1px solid {tier_clr};color:{tier_clr};padding:3px 10px;border-radius:20px;font-size:10px;font-weight:700;">{tier_nm}</span>
                </div>
                <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-bottom:10px;">
                    <div style="background:var(--card2);border-radius:8px;padding:8px;"><div style="font-size:9px;color:var(--sub-text);letter-spacing:1px;">INCOME</div><div style="font-size:13px;color:#2DD4BF;font-weight:700;font-family:'Space Mono',monospace;">₹{int(inc):,}</div></div>
                    <div style="background:var(--card2);border-radius:8px;padding:8px;"><div style="font-size:9px;color:var(--sub-text);letter-spacing:1px;">AVG ORDER</div><div style="font-size:13px;color:#34D399;font-weight:700;font-family:'Space Mono',monospace;">₹{int(ord_v):,}</div></div>
                </div>
                <div class="nasee-rec">💡 <strong>{nm}:</strong> {rec}</div>
            </div>""", unsafe_allow_html=True)
    if total_pages > 1:
        pc1, pc2, pc3 = st.columns([1, 3, 1])
        with pc1:
            if st.button("◀ Prev", disabled=(page == 0), use_container_width=True): st.session_state.rec_page -= 1; st.rerun()
        with pc2:
            st.markdown(f"<div style='text-align:center;color:var(--sub);font-family:Rajdhani;padding:10px;font-size:13px;'>Page {page+1} of {total_pages}</div>", unsafe_allow_html=True)
        with pc3:
            if st.button("Next ▶", disabled=(page >= total_pages-1), use_container_width=True): st.session_state.rec_page += 1; st.rerun()

def pg_customer360():
    st.markdown("## 👤 Customer 360 Profile")
    df = get_df()
    if df is None: st.warning("No data loaded."); return
    income_col = get_col(df,'income'); order_col = get_col(df,'order'); age_col = get_col(df,'age')
    name_col   = get_col(df,'name','customer_name'); gender_col = get_col(df,'gender'); city_col = get_col(df,'city'); id_col = get_col(df,'id','customer_id')
    search = st.text_input("🔍 Search customer by name or ID", placeholder="Type name or ID...")
    if not search.strip(): st.info("👆 Type a customer name or ID above."); return
    mask = df.apply(lambda r: search.lower() in r.astype(str).str.lower().str.cat(sep=' '), axis=1)
    results = df[mask]
    if results.empty: st.warning("No customer found."); return
    if len(results) > 1:
        options = results[name_col].tolist() if name_col else [f"Row {i}" for i in results.index]
        selected = st.selectbox("Multiple matches:", options)
        row = results[results[name_col] == selected].iloc[0] if name_col else results.iloc[0]
    else: row = results.iloc[0]
    nm = str(row.get(name_col,"Unknown")) if name_col else "Unknown"
    inc = float(row.get(income_col,0) or 0) if income_col else 0
    ord_v = float(row.get(order_col,0) or 0) if order_col else 0
    age = row.get(age_col,'N/A') if age_col else 'N/A'
    city = row.get(city_col,'N/A') if city_col else 'N/A'
    gender = row.get(gender_col,'N/A') if gender_col else 'N/A'
    cid = row.get(id_col,'N/A') if id_col else 'N/A'
    tier_nm, tier_clr = spending_tier(ord_v)
    rec_text = recommend({'Annual_Income_INR':inc,'Avg_Order_Value_INR':ord_v,'Age':age if isinstance(age,(int,float)) else 0})
    initials = "".join([p[0].upper() for p in nm.split()[:2]]); bg_c, txt_c = get_avatar_color(nm)
    try: age_int = int(age)
    except: age_int = 35
    churn_risk    = max(5, min(95, 100 - int(ord_v/100) - (age_int // 5)))
    loyalty_score = min(100, int((inc / 30000) + (ord_v / 100) + (100 - churn_risk)))
    ltv_est       = int((inc * 0.04) + (ord_v * 12) + (age_int * 500))
    churn_color   = "#F87171" if churn_risk > 60 else ("#F59E0B" if churn_risk > 35 else "#34D399")
    col1, col2 = st.columns([1, 2])
    with col1:
        st.markdown(f"""
        <div style="background:var(--card);border:2px solid {tier_clr};border-radius:16px;padding:24px;text-align:center;">
            <div style="width:72px;height:72px;border-radius:50%;background:{bg_c};color:{txt_c};display:flex;align-items:center;justify-content:center;font-family:'Orbitron',sans-serif;font-size:22px;font-weight:900;margin:0 auto 12px;">{initials}</div>
            <div style="font-family:'Orbitron',sans-serif;font-size:16px;font-weight:900;color:var(--text);">{nm}</div>
            <div style="font-size:11px;color:var(--sub-text);margin-top:4px;">ID: {cid}</div>
            <div style="margin-top:12px;"><span style="background:{tier_clr}22;border:1px solid {tier_clr};color:{tier_clr};padding:4px 14px;border-radius:20px;font-size:11px;font-weight:700;">{tier_nm}</span></div>
            <div style="margin-top:16px;display:grid;gap:8px;">
                <div style="background:var(--card2);border-radius:8px;padding:10px;"><div style="font-size:9px;color:var(--sub-text);letter-spacing:1px;">GENDER</div><div style="font-size:14px;color:#EC4899;font-weight:700;">{gender}</div></div>
                <div style="background:var(--card2);border-radius:8px;padding:10px;"><div style="font-size:9px;color:var(--sub-text);letter-spacing:1px;">AGE</div><div style="font-size:14px;color:#A78BFA;font-weight:700;">{age}</div></div>
                <div style="background:var(--card2);border-radius:8px;padding:10px;"><div style="font-size:9px;color:var(--sub-text);letter-spacing:1px;">CITY</div><div style="font-size:14px;color:#F59E0B;font-weight:700;">{city}</div></div>
            </div>
        </div>""", unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-bottom:14px;">
            <div style="background:var(--card);border:1px solid var(--border);border-radius:12px;padding:16px;"><div style="font-size:9px;color:var(--sub-text);letter-spacing:1.5px;">ANNUAL INCOME</div><div style="font-size:22px;color:#2DD4BF;font-weight:900;font-family:'Orbitron',sans-serif;margin-top:4px;">₹{int(inc):,}</div></div>
            <div style="background:var(--card);border:1px solid var(--border);border-radius:12px;padding:16px;"><div style="font-size:9px;color:var(--sub-text);letter-spacing:1.5px;">AVG ORDER VALUE</div><div style="font-size:22px;color:#34D399;font-weight:900;font-family:'Orbitron',sans-serif;margin-top:4px;">₹{int(ord_v):,}</div></div>
            <div style="background:var(--card);border:1px solid var(--border);border-radius:12px;padding:16px;"><div style="font-size:9px;color:var(--sub-text);letter-spacing:1.5px;">EST. LIFETIME VALUE</div><div style="font-size:22px;color:#8B5CF6;font-weight:900;font-family:'Orbitron',sans-serif;margin-top:4px;">₹{ltv_est:,}</div></div>
            <div style="background:var(--card);border:1px solid var(--border);border-radius:12px;padding:16px;"><div style="font-size:9px;color:var(--sub-text);letter-spacing:1.5px;">LOYALTY SCORE</div><div style="font-size:22px;color:#F59E0B;font-weight:900;font-family:'Orbitron',sans-serif;margin-top:4px;">{loyalty_score}/100</div></div>
        </div>
        <div style="background:var(--card);border:1px solid var(--border);border-radius:12px;padding:16px;margin-bottom:14px;">
            <div style="font-size:9px;color:var(--sub-text);letter-spacing:1.5px;margin-bottom:8px;">CHURN RISK — {churn_risk}%</div>
            <div style="height:10px;background:var(--border);border-radius:99px;overflow:hidden;"><div style="height:100%;width:{churn_risk}%;background:linear-gradient(90deg,#34D399,{churn_color});border-radius:99px;"></div></div>
            <div style="font-size:11px;color:{churn_color};margin-top:6px;">{'🔴 High Risk — Needs immediate retention action' if churn_risk>60 else ('🟡 Medium Risk — Monitor closely' if churn_risk>35 else '🟢 Low Risk — Stable customer')}</div>
        </div>
        <div class="nasee-rec">💡 <strong>Personalized Strategy:</strong> {rec_text}</div>""", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════
# RFM — super visual overhaul
# ═══════════════════════════════════════════════════════════
def pg_rfm():
    st.markdown("## 📐 RFM Scoring — Customer Value Analysis")
    df = get_df()
    if df is None: st.warning("No data loaded."); return
    income_col = get_col(df,'income'); order_col = get_col(df,'order'); age_col = get_col(df,'age'); name_col = get_col(df,'name','customer_name')
    if not order_col: st.error("Order Value column not found."); return

    # ── What is RFM explainer ──────────────────────────────
    st.markdown("""
    <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:12px;margin-bottom:20px;">
      <div style="background:linear-gradient(135deg,rgba(45,212,191,0.12),rgba(45,212,191,0.03));border:1px solid #2DD4BF44;border-radius:12px;padding:16px;text-align:center;">
        <div style="font-size:28px;margin-bottom:6px;">⏱️</div>
        <div style="font-family:'Orbitron',sans-serif;font-size:13px;color:#2DD4BF;font-weight:900;letter-spacing:2px;">RECENCY</div>
        <div style="font-size:11px;color:#94A3B8;margin-top:6px;">How recently did the customer buy? Higher score = more recent activity.</div>
      </div>
      <div style="background:linear-gradient(135deg,rgba(139,92,246,0.12),rgba(139,92,246,0.03));border:1px solid #8B5CF644;border-radius:12px;padding:16px;text-align:center;">
        <div style="font-size:28px;margin-bottom:6px;">🔁</div>
        <div style="font-family:'Orbitron',sans-serif;font-size:13px;color:#8B5CF6;font-weight:900;letter-spacing:2px;">FREQUENCY</div>
        <div style="font-size:11px;color:#94A3B8;margin-top:6px;">How often do they buy? Higher score = more repeat purchases.</div>
      </div>
      <div style="background:linear-gradient(135deg,rgba(249,115,22,0.12),rgba(249,115,22,0.03));border:1px solid #F9731644;border-radius:12px;padding:16px;text-align:center;">
        <div style="font-size:28px;margin-bottom:6px;">💸</div>
        <div style="font-family:'Orbitron',sans-serif;font-size:13px;color:#F97316;font-weight:900;letter-spacing:2px;">MONETARY</div>
        <div style="font-size:11px;color:#94A3B8;margin-top:6px;">How much do they spend? Higher score = higher order values.</div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Compute RFM ────────────────────────────────────────
    rfm = df.copy()
    rfm['M_Score'] = pd.qcut(rfm[order_col].rank(method='first'), q=5, labels=[1,2,3,4,5]).astype(int)
    rfm['F_Score'] = pd.qcut(rfm[income_col].rank(method='first'), q=5, labels=[1,2,3,4,5]).astype(int) if income_col else 3
    rfm['R_Score'] = pd.qcut(rfm[age_col].rank(method='first', ascending=False), q=5, labels=[1,2,3,4,5]).astype(int) if age_col else 3
    rfm['RFM_Score'] = rfm['R_Score'] + rfm['F_Score'] + rfm['M_Score']

    def rfm_segment(score):
        if score >= 13:   return "🏆 Champions",       "#2DD4BF", "Best customers. Buy often, spend most, active recently.", 95
        elif score >= 11: return "💎 Loyal Customers",  "#8B5CF6", "Frequent buyers with strong engagement.", 80
        elif score >= 9:  return "⭐ Potential Loyals", "#F59E0B", "Promising customers with growth potential.", 60
        elif score >= 7:  return "🔄 At Risk",          "#F97316", "Once good buyers, now declining activity.", 40
        else:             return "❄️ Lost Customers",   "#94A3B8", "Dormant — need win-back campaigns urgently.", 20

    rfm[['RFM_Segment','RFM_Color','RFM_Desc','RFM_Health']] = rfm['RFM_Score'].apply(
        lambda s: pd.Series(rfm_segment(s))
    )
    seg_counts = rfm['RFM_Segment'].value_counts()
    total = len(rfm)

    # ── Segment cards with animated fill bars ─────────────
    st.markdown("### 🎯 Segment Distribution")
    seg_info = {
        "🏆 Champions":       ("#2DD4BF", "Best customers. Buy often, spend most.", "🏆", 95),
        "💎 Loyal Customers":  ("#8B5CF6", "Frequent buyers with strong engagement.", "💎", 80),
        "⭐ Potential Loyals": ("#F59E0B", "Promising, growing customers.", "⭐", 60),
        "🔄 At Risk":          ("#F97316", "Declining activity — needs attention.", "🔄", 40),
        "❄️ Lost Customers":   ("#94A3B8", "Dormant — win-back needed urgently.", "❄️", 20),
    }
    cols = st.columns(5)
    for i, (seg, (clr, desc, icon, health)) in enumerate(seg_info.items()):
        cnt = seg_counts.get(seg, 0)
        pct = int(cnt / total * 100) if total > 0 else 0
        with cols[i]:
            st.markdown(f"""
            <div style="
                background:linear-gradient(160deg,{clr}18 0%,var(--card) 60%);
                border:1.5px solid {clr}55;
                border-radius:16px;padding:18px 14px;text-align:center;
                position:relative;overflow:hidden;
                box-shadow:0 4px 20px {clr}22;
                transition:transform 0.2s;">
              <!-- top accent bar -->
              <div style="position:absolute;top:0;left:0;right:0;height:3px;background:linear-gradient(90deg,{clr},{clr}44);"></div>
              <!-- big icon -->
              <div style="font-size:34px;margin-bottom:8px;filter:drop-shadow(0 0 8px {clr});">{icon}</div>
              <!-- count -->
              <div style="font-family:'Orbitron',sans-serif;font-size:30px;font-weight:900;color:{clr};line-height:1;">{cnt}</div>
              <!-- pct -->
              <div style="font-size:11px;color:{clr};opacity:0.7;margin-top:2px;font-weight:700;">{pct}% of base</div>
              <!-- label -->
              <div style="font-family:'Rajdhani',sans-serif;font-size:10px;color:#94A3B8;letter-spacing:1.5px;margin:6px 0 4px;text-transform:uppercase;">{seg.split(' ',1)[1]}</div>
              <!-- progress bar -->
              <div style="height:6px;background:rgba(255,255,255,0.06);border-radius:99px;overflow:hidden;margin-top:8px;">
                <div style="height:100%;width:{pct}%;background:linear-gradient(90deg,{clr},{clr}88);border-radius:99px;transition:width 1s ease;"></div>
              </div>
              <!-- health score -->
              <div style="margin-top:10px;font-size:10px;color:#64748B;">Health Score</div>
              <div style="font-family:'Space Mono',monospace;font-size:14px;color:{clr};font-weight:700;">{health}/100</div>
            </div>""", unsafe_allow_html=True)

    # ── RFM Score Distribution chart ──────────────────────
    st.markdown("### 📊 RFM Score Distribution")
    fig, axes = plt.subplots(1, 3, figsize=(14, 4))
    dark_style(fig)
    theme = get_theme()
    card_bg = '#1E293B' if theme == 'dark' else '#FFFFFF'
    tick_c  = '#94A3B8' if theme == 'dark' else '#64748B'
    spine_c = '#334155' if theme == 'dark' else '#E2E8F0'
    for ax in axes:
        ax.set_facecolor(card_bg)
        ax.tick_params(colors=tick_c)
        for sp in ax.spines.values(): sp.set_color(spine_c)

    score_data = [('R_Score','#2DD4BF','Recency'), ('F_Score','#8B5CF6','Frequency'), ('M_Score','#F97316','Monetary')]
    for ax, (col, clr, lbl) in zip(axes, score_data):
        counts = rfm[col].value_counts().sort_index()
        bars = ax.bar(counts.index, counts.values, color=clr, alpha=0.85, width=0.65, edgecolor='none')
        for b, v in zip(bars, counts.values):
            ax.text(b.get_x()+b.get_width()/2, b.get_height()+0.3, str(v), ha='center', fontsize=9, fontweight='bold', color=clr)
        ax.set_title(f"{lbl} Score", fontsize=11, fontweight='bold', color='white' if theme=='dark' else '#0F172A')
        ax.set_xlabel("Score (1-5)", color=tick_c, fontsize=9)
        ax.set_ylabel("Customers", color=tick_c, fontsize=9)
        ax.set_xticks([1,2,3,4,5])

    plt.tight_layout(pad=2)
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)

    # ── Champion & At-Risk spotlight ──────────────────────
    st.markdown("### 🔦 Segment Spotlight")
    col_champ, col_risk = st.columns(2)

    with col_champ:
        champions = rfm[rfm['RFM_Segment']=='🏆 Champions']
        st.markdown(f"""
        <div style="background:linear-gradient(135deg,rgba(45,212,191,0.15),rgba(45,212,191,0.03));
            border:1.5px solid #2DD4BF;border-radius:14px;padding:18px;">
          <div style="font-family:'Orbitron',sans-serif;font-size:11px;color:#2DD4BF;letter-spacing:2px;margin-bottom:12px;">🏆 CHAMPION CUSTOMERS — {len(champions)}</div>
          {''.join([
            f'<div style="display:flex;align-items:center;justify-content:space-between;padding:8px 0;border-bottom:1px solid rgba(45,212,191,0.1);">'
            f'<span style="font-size:13px;color:#E2E8F0;font-family:Rajdhani,sans-serif;">{str(row.get(name_col,"—")) if name_col else "—"}</span>'
            f'<span style="font-family:Space Mono,monospace;font-size:12px;color:#2DD4BF;font-weight:700;">₹{int(float(row.get(order_col,0) or 0)):,}</span>'
            f'</div>'
            for _, row in champions.head(6).iterrows()
          ])}
        </div>""", unsafe_allow_html=True)

    with col_risk:
        at_risk = rfm[rfm['RFM_Segment']=='🔄 At Risk']
        st.markdown(f"""
        <div style="background:linear-gradient(135deg,rgba(249,115,22,0.15),rgba(249,115,22,0.03));
            border:1.5px solid #F97316;border-radius:14px;padding:18px;">
          <div style="font-family:'Orbitron',sans-serif;font-size:11px;color:#F97316;letter-spacing:2px;margin-bottom:12px;">🔄 AT-RISK CUSTOMERS — {len(at_risk)}</div>
          {''.join([
            f'<div style="display:flex;align-items:center;justify-content:space-between;padding:8px 0;border-bottom:1px solid rgba(249,115,22,0.1);">'
            f'<span style="font-size:13px;color:#E2E8F0;font-family:Rajdhani,sans-serif;">{str(row.get(name_col,"—")) if name_col else "—"}</span>'
            f'<span style="font-family:Space Mono,monospace;font-size:12px;color:#F97316;font-weight:700;">Score {int(row["RFM_Score"])}</span>'
            f'</div>'
            for _, row in at_risk.head(6).iterrows()
          ])}
        </div>""", unsafe_allow_html=True)

    # ── Action Playbook ───────────────────────────────────
    st.markdown("### 📋 Action Playbook")
    playbook = [
        ("🏆 Champions",       "#2DD4BF", "Reward them! Offer early access, VIP loyalty program, referral bonuses. Make them brand ambassadors."),
        ("💎 Loyal Customers",  "#8B5CF6", "Upsell higher-value products. Offer loyalty points multiplier. Invite to exclusive events."),
        ("⭐ Potential Loyals", "#F59E0B", "Nudge with limited-time offers. Show them premium options. Build habit with subscription deals."),
        ("🔄 At Risk",          "#F97316", "Send win-back campaign. Personalized 'we miss you' email. Offer significant one-time discount."),
        ("❄️ Lost Customers",   "#94A3B8", "Last-chance reactivation. Deep discount or gift. Survey to understand why they left."),
    ]
    for seg, clr, action in playbook:
        cnt = seg_counts.get(seg, 0)
        pct = int(cnt / total * 100) if total > 0 else 0
        st.markdown(f"""
        <div style="background:var(--card);border-left:4px solid {clr};border-radius:0 12px 12px 0;
            padding:14px 18px;margin-bottom:10px;display:flex;align-items:center;gap:16px;">
          <div style="min-width:120px;">
            <div style="font-size:13px;color:{clr};font-weight:700;">{seg}</div>
            <div style="font-family:'Orbitron',sans-serif;font-size:18px;color:{clr};font-weight:900;">{cnt} <span style="font-size:10px;opacity:0.6;">({pct}%)</span></div>
          </div>
          <div style="flex:1;font-size:13px;color:#94A3B8;line-height:1.5;">{action}</div>
          <div style="min-width:80px;">
            <div style="height:6px;background:rgba(255,255,255,0.07);border-radius:99px;overflow:hidden;">
              <div style="height:100%;width:{pct}%;background:{clr};border-radius:99px;"></div>
            </div>
            <div style="font-size:10px;color:{clr};text-align:right;margin-top:3px;">{pct}%</div>
          </div>
        </div>""", unsafe_allow_html=True)

    # ── Export ────────────────────────────────────────────
    disp_cols = [c for c in [name_col, income_col, order_col, age_col] if c] + ['R_Score','F_Score','M_Score','RFM_Score','RFM_Segment']
    st.download_button("⬇ Export Full RFM Data", rfm[disp_cols].to_csv(index=False).encode('utf-8'), "rfm_scores.csv", "text/csv")

def pg_insights():
    st.markdown("## 🔮 Overall Business Insights")
    df = get_df()
    if df is None: st.warning("No data loaded."); return
    income_col = get_col(df,'income'); order_col = get_col(df,'order'); age_col = get_col(df,'age'); gender_col = get_col(df,'gender'); city_col = get_col(df,'city')
    total = len(df); high_spenders = len(df[df[order_col]>=7000]) if order_col else 0
    avg_inc = int(df[income_col].mean()) if income_col else 0; avg_ord = int(df[order_col].mean()) if order_col else 0; avg_age = int(df[age_col].mean()) if age_col else 0
    st.markdown(f"""
    <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-bottom:24px;">
        <div class="insight-card" style="border-color:#2DD4BF;"><div class="insight-number" style="color:#2DD4BF;">{total}</div><div class="insight-label">TOTAL CUSTOMERS</div></div>
        <div class="insight-card" style="border-color:#F59E0B;"><div class="insight-number" style="color:#F59E0B;">{high_spenders}</div><div class="insight-label">HIGH SPENDERS</div></div>
        <div class="insight-card" style="border-color:#34D399;"><div class="insight-number" style="color:#34D399;">₹{avg_inc:,}</div><div class="insight-label">AVG ANNUAL INCOME</div></div>
        <div class="insight-card" style="border-color:#A78BFA;"><div class="insight-number" style="color:#A78BFA;">{avg_age}</div><div class="insight-label">AVG CUSTOMER AGE</div></div>
    </div>""", unsafe_allow_html=True)
    insights = []
    if order_col: insights.append(f"💎 **{int(high_spenders/total*100)}% of customers** are High Spenders — focus VIP campaigns here.")
    if age_col:
        young = len(df[df[age_col]<30]); insights.append(f"🔥 **{young} young customers** (Age < 30) — ideal for social media & flash sale campaigns.")
    if income_col:
        high_inc = len(df[df[income_col]>1000000]); insights.append(f"🌟 **{high_inc} customers** earn over ₹10 Lakhs — target with premium offerings.")
    if gender_col and order_col:
        top_gender = df.groupby(gender_col)[order_col].mean().idxmax(); insights.append(f"👤 **{top_gender}** customers have the highest avg order value.")
    for ins in insights:
        st.markdown(f'<div style="background:var(--chat-user);border-left:3px solid var(--accent);border-radius:0 10px 10px 0;padding:12px 16px;margin-bottom:8px;font-size:14px;color:var(--text);">{ins}</div>', unsafe_allow_html=True)

def show_sidebar():
    with st.sidebar:
        st.markdown(f"""
        <div style="text-align:center;padding:20px 0 10px 0;">
            <div style="font-size:28px;margin-bottom:6px;filter:drop-shadow(0 0 10px #8B5CF6);">🧠</div>
            <div style="font-family:'Orbitron',sans-serif;font-size:14px;color:var(--accent);font-weight:900;letter-spacing:3px;">NASEE AI</div>
            <div style="font-family:'Rajdhani',sans-serif;font-size:10px;color:var(--sub);letter-spacing:2px;">USER SEGMENTATION v3</div>
        </div>
        <hr style="border-color:var(--border);margin:10px 0 16px 0;">
        <div style="font-family:'Rajdhani',sans-serif;font-size:10px;color:var(--sub);letter-spacing:2px;padding:0 8px;margin-bottom:8px;">OPERATOR: {st.session_state.get('username','NASEEMA')}</div>
        """, unsafe_allow_html=True)

        theme = get_theme()
        theme_col1, theme_col2 = st.columns(2)
        with theme_col1:
            if st.button("🌙 Dark" if theme == "light" else "🌙 Dark ✓", use_container_width=True, key="btn_dark"):
                st.session_state.theme = "dark"; st.rerun()
        with theme_col2:
            if st.button("☀️ Light ✓" if theme == "light" else "☀️ Light", use_container_width=True, key="btn_light"):
                st.session_state.theme = "light"; st.rerun()

        st.markdown("<hr style='border-color:var(--border);margin:10px 0;'>", unsafe_allow_html=True)

        email_configured = bool(st.session_state.get("sender_email") and st.session_state.get("sender_app_password"))
        clr_e = "#34D399" if email_configured else "#F97316"
        st.markdown(f"""<div style="background:rgba(52,211,153,0.1);border:1px solid {clr_e};border-radius:8px;padding:5px;text-align:center;font-size:9px;color:{clr_e};margin-bottom:8px;">📧 Email {'Ready' if email_configured else 'Not Configured'}</div>""", unsafe_allow_html=True)

        st.markdown("<hr style='border-color:var(--border);margin:8px 0;'>", unsafe_allow_html=True)

        pages = {
            "📊   Statistical View":       "dash",
            "📂   Master Database":         "data",
            "📈   Visualization & EDA":     "viz",
            "🎛️   Prediction Simulator":    "whatif",
            "💡   Recommendations":         "recs",
            "🧠   AI Clustering":           "cluster",
            "🎯   AI Campaign Generator":   "campaign",
            "🔍   Lookalike Finder":        "lookalike",
            "👤   Customer 360 Profile":    "c360",
            "📐   RFM Scoring":             "rfm",
            "🔮   Overall Insights":        "insights",
            "✉️   Email Settings":          "email_settings",
        }
        for label, key in pages.items():
            if st.button(label, key=f"nav_{key}", use_container_width=True):
                st.session_state.page = key; st.rerun()

        st.markdown("<hr style='border-color:var(--border);margin:16px 0 10px 0;'>", unsafe_allow_html=True)
        if st.button("🚪   Logout", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.page = "dash"
            st.rerun()

def main():
    inject_css()
    if "logged_in" not in st.session_state: st.session_state.logged_in = False
    if "page" not in st.session_state: st.session_state.page = "dash"
    if "theme" not in st.session_state: st.session_state.theme = "dark"
    if not st.session_state.logged_in: show_login(); return
    if st.session_state.get("show_loading", False):
        st.session_state.show_loading = False; show_loading()
    if "df" not in st.session_state or st.session_state.df is None:
        st.session_state.df = load_data(DATA_PATH)
    show_sidebar()
    page_map = {
        "dash":          pg_dash,
        "data":          pg_data,
        "viz":           pg_viz,
        "cluster":       pg_cluster,
        "whatif":        pg_whatif,
        "recs":          pg_recommendations,
        "insights":      pg_insights,
        "c360":          pg_customer360,
        "rfm":           pg_rfm,
        "campaign":      pg_campaign,
        "lookalike":     pg_lookalike,
        "email_settings": pg_email_settings,
    }
    page_map.get(st.session_state.get("page","dash"), pg_dash)()

if __name__ == "__main__":
    main()
