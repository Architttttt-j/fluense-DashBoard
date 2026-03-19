import streamlit as st
from data_mocking import load_mock_data
import views.overview as overview
import views.mr_profile as mr_profile
import views.user_management as user_management
import views.my_profile as my_profile

st.set_page_config(page_title="Fluense MR Dashboard", page_icon="💊", layout="wide")

# ── Design tokens ──────────────────────────────────────────────────────────────
LIGHT_CSS = """
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600;700&family=DM+Mono:wght@400;500&display=swap');

:root {
    --bg:          #F4F6FB;
    --surface:     #FFFFFF;
    --surface2:    #EEF1F8;
    --border:      #DDE2EF;
    --accent:      #2D5BE3;
    --accent-soft: #EBF0FF;
    --accent2:     #00C9A7;
    --danger:      #F04438;
    --text-pri:    #0F1626;
    --text-sec:    #5A6585;
    --text-muted:  #96A0BB;
    --nav-bg:      #FFFFFF;
    --nav-border:  #DDE2EF;
    --shadow-sm:   0 1px 3px rgba(15,22,38,.06), 0 1px 2px rgba(15,22,38,.04);
    --shadow-md:   0 4px 16px rgba(15,22,38,.08);
    --radius:      10px;
}

/* ── Base ── */
html, body, [data-testid="stAppViewContainer"] {
    font-family: 'DM Sans', sans-serif;
    background: var(--bg) !important;
    color: var(--text-pri) !important;
}
[data-testid="stHeader"] { display: none !important; }
[data-testid="stSidebar"] { display: none !important; }
.main .block-container {
    padding: 0 2.5rem 3rem !important;
    max-width: 1440px;
}

/* ── Typography ── */
h1 { font-size: 1.55rem !important; font-weight: 700 !important; letter-spacing: -.02em; color: var(--text-pri) !important; }
h2 { font-size: 1.1rem  !important; font-weight: 600 !important; color: var(--text-pri) !important; }
h3 { font-size: .95rem  !important; font-weight: 600 !important; color: var(--text-sec) !important; text-transform: uppercase; letter-spacing: .05em; }
p, span, label, div { color: var(--text-pri) !important; }

/* ── Top-nav strip ── */
.fluense-nav {
    position: sticky;
    top: 0;
    z-index: 999;
    background: var(--nav-bg);
    border-bottom: 1px solid var(--nav-border);
    padding: .75rem 2.5rem;
    display: flex;
    align-items: center;
    gap: 2rem;
    box-shadow: var(--shadow-sm);
    margin-bottom: 1.75rem;
}
.fluense-brand {
    font-size: 1.2rem;
    font-weight: 700;
    color: var(--accent) !important;
    letter-spacing: -.02em;
    display: flex;
    align-items: center;
    gap: .45rem;
    white-space: nowrap;
}
.fluense-brand span { color: var(--text-pri) !important; }

/* ── Radio nav pills ── */
[data-testid="stHorizontalBlock"] [data-testid="stRadio"] > div {
    display: flex;
    gap: .35rem;
    flex-wrap: wrap;
}
[data-testid="stRadio"] label {
    font-size: .82rem !important;
    font-weight: 500 !important;
    color: var(--text-sec) !important;
    background: transparent !important;
    border: 1px solid transparent !important;
    border-radius: 6px !important;
    padding: .3rem .85rem !important;
    cursor: pointer;
    transition: all .18s ease;
}
[data-testid="stRadio"] label:hover {
    color: var(--accent) !important;
    background: var(--accent-soft) !important;
}
[data-testid="stRadio"] label[data-selected="true"],
[data-testid="stRadio"] input:checked + label {
    color: var(--accent) !important;
    background: var(--accent-soft) !important;
    border-color: var(--accent) !important;
}
[data-testid="stRadio"] div[role="radiogroup"] {
    gap: .25rem !important;
}

/* ── Metric cards ── */
[data-testid="stMetric"] {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 1.2rem 1.4rem !important;
    box-shadow: var(--shadow-sm);
    transition: box-shadow .2s ease, transform .2s ease;
}
[data-testid="stMetric"]:hover {
    box-shadow: var(--shadow-md);
    transform: translateY(-1px);
}
[data-testid="stMetricLabel"] > div {
    font-size: .74rem !important;
    font-weight: 600 !important;
    text-transform: uppercase;
    letter-spacing: .06em;
    color: var(--text-muted) !important;
}
[data-testid="stMetricValue"] {
    font-size: 1.9rem !important;
    font-weight: 700 !important;
    letter-spacing: -.03em;
    color: var(--text-pri) !important;
}
[data-testid="stMetricDelta"] { font-size: .78rem !important; }

/* ── DataFrames ── */
[data-testid="stDataFrame"] {
    border: 1px solid var(--border) !important;
    border-radius: var(--radius) !important;
    overflow: hidden !important;
    box-shadow: var(--shadow-sm) !important;
}
[data-testid="stDataFrame"] thead th {
    background: var(--surface2) !important;
    color: var(--text-sec) !important;
    font-size: .74rem !important;
    font-weight: 600 !important;
    text-transform: uppercase;
    letter-spacing: .05em;
    border-bottom: 1px solid var(--border) !important;
}
[data-testid="stDataFrame"] tbody tr:hover td {
    background: var(--accent-soft) !important;
}

/* ── Buttons ── */
.stButton > button {
    font-family: 'DM Sans', sans-serif !important;
    font-size: .83rem !important;
    font-weight: 600 !important;
    border-radius: 7px !important;
    padding: .4rem 1.1rem !important;
    border: 1px solid var(--border) !important;
    background: var(--surface) !important;
    color: var(--text-pri) !important;
    box-shadow: var(--shadow-sm) !important;
    transition: all .15s ease !important;
    letter-spacing: .01em;
}
.stButton > button:hover {
    background: var(--accent-soft) !important;
    border-color: var(--accent) !important;
    color: var(--accent) !important;
    box-shadow: var(--shadow-md) !important;
}
.stButton > button[kind="primary"] {
    background: var(--accent) !important;
    color: #fff !important;
    border-color: var(--accent) !important;
}
.stButton > button[kind="primary"]:hover {
    background: #1e47c8 !important;
    color: #fff !important;
}

/* ── Inputs ── */
[data-testid="stTextInput"] input,
[data-testid="stSelectbox"] > div,
[data-testid="stTextArea"] textarea {
    font-family: 'DM Sans', sans-serif !important;
    border-radius: 7px !important;
    border: 1px solid var(--border) !important;
    background: var(--surface) !important;
    color: var(--text-pri) !important;
    font-size: .87rem !important;
    box-shadow: var(--shadow-sm) !important;
    transition: border-color .15s ease, box-shadow .15s ease !important;
}
[data-testid="stTextInput"] input:focus,
[data-testid="stTextArea"] textarea:focus {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 3px rgba(45,91,227,.12) !important;
}

/* ── Expander ── */
[data-testid="stExpander"] {
    border: 1px solid var(--border) !important;
    border-radius: var(--radius) !important;
    background: var(--surface) !important;
    box-shadow: var(--shadow-sm) !important;
}

/* ── Divider ── */
hr {
    border: none !important;
    border-top: 1px solid var(--border) !important;
    margin: 1rem 0 !important;
}

/* ── Alerts ── */
[data-testid="stAlert"] {
    border-radius: var(--radius) !important;
    font-size: .85rem !important;
}

/* ── Charts ── */
[data-testid="stVegaLiteChart"], [data-testid="stPlotlyChart"] {
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: .75rem;
    background: var(--surface);
    box-shadow: var(--shadow-sm);
}

/* ── Toggle ── */
[data-testid="stToggle"] label { font-size: .82rem !important; color: var(--text-sec) !important; }

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: var(--border); border-radius: 99px; }
::-webkit-scrollbar-thumb:hover { background: var(--text-muted); }

/* ── Login card ── */
.login-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 2.5rem;
    box-shadow: var(--shadow-md);
}

/* ── Impersonation banner ── */
[data-testid="stAlert"][kind="warning"] {
    background: #FFF9EC !important;
    border-left: 4px solid #F59E0B !important;
}

/* ── Tabs (if used) ── */
[data-testid="stTabs"] button {
    font-size: .83rem !important;
    font-weight: 500 !important;
}

/* ── Tag pill utility ── */
.pill {
    display: inline-block;
    padding: .15rem .6rem;
    border-radius: 99px;
    font-size: .72rem;
    font-weight: 600;
    letter-spacing: .03em;
}
.pill-blue  { background: var(--accent-soft); color: var(--accent); }
.pill-green { background: #E6FBF6; color: #00A88D; }
.pill-red   { background: #FEE9E9; color: var(--danger); }
"""

DARK_CSS = """
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600;700&family=DM+Mono:wght@400;500&display=swap');

:root {
    --bg:          #181A20;
    --surface:     #23262F;
    --surface2:    #2C2F3A;
    --border:      #353A45;
    --accent:      #4D7EFF;
    --accent-soft: #1A2848;
    --accent2:     #00E5B8;
    --danger:      #FF5B5B;
    --text-pri:    #F5F5F5;
    --text-sec:    #BDBDBD;
    --text-muted:  #888;
    --nav-bg:      #23262F;
    --nav-border:  #353A45;
    --shadow-sm:   0 1px 3px rgba(0,0,0,.4);
    --shadow-md:   0 4px 24px rgba(0,0,0,.5);
    --radius:      10px;
}

html, body, [data-testid="stAppViewContainer"] {
    font-family: 'DM Sans', sans-serif;
    background: var(--bg) !important;
    color: var(--text-pri) !important;
}
[data-testid="stHeader"] { display: none !important; }
[data-testid="stSidebar"] { display: none !important; }
.main .block-container { padding: 0 2.5rem 3rem !important; max-width: 1440px; }

h1, h2, h3, p, span, label, div { color: var(--text-pri) !important; }

/* Tables */
[data-testid="stDataFrame"] {
    border: 1px solid var(--border) !important;
    border-radius: var(--radius) !important;
    overflow: hidden !important;
    background: var(--surface2) !important;
    color: var(--text-pri) !important;
}
[data-testid="stDataFrame"] thead th {
    background: var(--surface) !important;
    color: var(--text-pri) !important;
    font-size: .74rem !important;
    font-weight: 600 !important;
    text-transform: uppercase;
    letter-spacing: .05em;
    border-bottom: 1px solid var(--border) !important;
}
[data-testid="stDataFrame"] tbody tr td {
    background: var(--surface2) !important;
    color: var(--text-pri) !important;
}
[data-testid="stDataFrame"] tbody tr:hover td {
    background: var(--accent-soft) !important;
    color: var(--accent) !important;
}

/* Select boxes and dropdowns */
[data-testid="stSelectbox"] > div {
    background: var(--surface2) !important;
    color: var(--text-pri) !important;
    border: 1px solid var(--border) !important;
}
[data-testid="stSelectbox"] label {
    color: var(--text-pri) !important;
}
.css-1wa3eu0-placeholder { color: var(--text-sec) !important; }
.css-1n76uvr { background: var(--surface2) !important; color: var(--text-pri) !important; }
.css-1pahdxg-control { background: var(--surface2) !important; color: var(--text-pri) !important; }
.css-1okebmr-indicatorSeparator { background: var(--border) !important; }
.css-1g6gooi { color: var(--accent) !important; }

/* Buttons */
.stButton > button {
    font-family: 'DM Sans', sans-serif !important;
    font-size: .83rem !important;
    font-weight: 600 !important;
    border-radius: 7px !important;
    padding: .4rem 1.1rem !important;
    border: 1px solid var(--border) !important;
    background: var(--surface) !important;
    color: var(--text-pri) !important;
    transition: all .15s ease !important;
}
.stButton > button:hover {
    background: var(--accent-soft) !important;
    border-color: var(--accent) !important;
    color: var(--accent) !important;
}
.stButton > button[kind="primary"] {
    background: var(--accent) !important;
    color: #fff !important;
    border-color: var(--accent) !important;
}

/* Inputs */
[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea {
    font-family: 'DM Sans', sans-serif !important;
    border-radius: 7px !important;
    border: 1px solid var(--border) !important;
    background: var(--surface2) !important;
    color: var(--text-pri) !important;
    font-size: .87rem !important;
}
[data-testid="stTextInput"] input:focus,
[data-testid="stTextArea"] textarea:focus {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 3px rgba(77,126,255,.15) !important;
}

/* Expander */
[data-testid="stExpander"] {
    border: 1px solid var(--border) !important;
    border-radius: var(--radius) !important;
    background: var(--surface) !important;
}

hr { border: none !important; border-top: 1px solid var(--border) !important; margin: 1rem 0 !important; }

/* Radio buttons */
[data-testid="stRadio"] label {
    font-size: .82rem !important;
    font-weight: 500 !important;
    color: var(--text-pri) !important;
    border-radius: 6px !important;
    padding: .3rem .85rem !important;
    transition: all .18s ease;
}
[data-testid="stRadio"] label:hover {
    color: var(--accent) !important;
    background: var(--accent-soft) !important;
}

/* Charts */
[data-testid="stVegaLiteChart"], [data-testid="stPlotlyChart"] {
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: .75rem;
    background: var(--surface);
}

/* Scrollbar */
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: var(--border); border-radius: 99px; }
"""

# ── Inject CSS ─────────────────────────────────────────────────────────────────
st.markdown(f"<style>{LIGHT_CSS}</style>", unsafe_allow_html=True)

# ── Data ───────────────────────────────────────────────────────────────────────
@st.cache_data
def get_data():
    return load_mock_data()

mrs_df, clients_df, attendance_df, visits_df = get_data()

# ── Session State Init ─────────────────────────────────────────────────────────
if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False
    st.session_state['user'] = None
    st.session_state['role'] = None
    st.session_state['region'] = None
    st.session_state['impersonator_user'] = None
    st.session_state['impersonator_role'] = None
    st.session_state['impersonator_region'] = None
    st.session_state['mrs_df'] = mrs_df.copy()

    creds = {
        "admin":      {"password": "123", "role": "Head-Admin",     "region": None,           "name": "Super Admin",   "gender": "Male",   "mobile": "9999999999", "email": "admin@fluense.com",   "doj": "2020-01-01"},
        "baner":      {"password": "123", "role": "Regional Admin",  "region": "Baner",        "name": "Baner Lead",    "gender": "Female", "mobile": "8888888881", "email": "baner@fluense.com",   "doj": "2021-05-15"},
        "kothrud":    {"password": "123", "role": "Regional Admin",  "region": "Kothrud",      "name": "Kothrud Lead",  "gender": "Male",   "mobile": "8888888882", "email": "kothrud@fluense.com", "doj": "2021-05-16"},
        "hinjewadi":  {"password": "123", "role": "Regional Admin",  "region": "Hinjewadi",    "name": "Hinjewadi Lead","gender": "Female", "mobile": "8888888883", "email": "hinje@fluense.com",   "doj": "2021-05-17"},
        "vimannagar": {"password": "123", "role": "Regional Admin",  "region": "Viman Nagar",  "name": "Viman Lead",    "gender": "Male",   "mobile": "8888888884", "email": "viman@fluense.com",   "doj": "2021-05-18"},
        "kalyani":    {"password": "123", "role": "Regional Admin",  "region": "Kalyani Nagar","name": "Kalyani Lead",  "gender": "Female", "mobile": "8888888885", "email": "kalyani@fluense.com", "doj": "2021-05-19"},
    }

    for _, mr in st.session_state['mrs_df'].iterrows():
        mr_id = mr['MR_ID'].lower()
        creds[mr_id] = {
            "password": "123", "role": "MR", "region": mr['Region'],
            "name": mr['Name'], "gender": "Select", "mobile": "0000000000",
            "email": f"{mr_id}@fluense.com", "doj": "2022-01-10", "mr_id_ref": mr['MR_ID']
        }
    st.session_state['credentials'] = creds

# ── Login Screen ───────────────────────────────────────────────────────────────
if not st.session_state['logged_in']:
    st.markdown("<br><br>", unsafe_allow_html=True)
    _, col, _ = st.columns([1.2, 1, 1.2])
    with col:
        st.markdown("""
        <div style='text-align:center; margin-bottom:1.5rem;'>
            <div style='font-size:2rem; margin-bottom:.35rem;'>💊</div>
            <div style='font-size:1.5rem; font-weight:700; letter-spacing:-.02em; color:#2D5BE3;'>Fluense</div>
            <div style='font-size:.82rem; color:#5A6585; margin-top:.25rem;'>Medical Representative Dashboard</div>
        </div>
        """, unsafe_allow_html=True)

        with st.form("login_form"):
            username = st.text_input("Username", placeholder="Enter your username")
            password = st.text_input("Password", type="password", placeholder="••••••••")
            st.markdown("<br>", unsafe_allow_html=True)
            submit = st.form_submit_button("Sign In →", use_container_width=True, type="primary")

            if submit:
                creds = st.session_state['credentials']
                if username in creds and creds[username]["password"] == password:
                    st.session_state['logged_in'] = True
                    st.session_state['user'] = username
                    st.session_state['role'] = creds[username]["role"]
                    st.session_state['region'] = creds[username]["region"]
                    st.rerun()
                else:
                    st.error("Invalid username or password. Please try again.")


# ── App Shell ──────────────────────────────────────────────────────────────────
else:
    role = st.session_state['role']
    selected_region = st.session_state['region']

    # ── Top nav ──
    with st.container():
        nc1, nc2, nc3 = st.columns([1.4, 5.5, 1.6])

        with nc1:
            st.markdown("""
            <div class='fluense-brand'>
                 <span>Fluense</span>
            </div>
            """, unsafe_allow_html=True)

        with nc2:
            current_mrs_df = st.session_state['mrs_df']
            if role == "Regional Admin":
                mrs_filtered = current_mrs_df[current_mrs_df['Region'] == selected_region]
                mr_ids       = mrs_filtered['MR_ID'].tolist()
                pages        = ["Dashboard Overview", "Individual MR Profile", "User Management", "My Profile"]
            elif role == "Head-Admin":
                mrs_filtered = current_mrs_df
                mr_ids       = mrs_filtered['MR_ID'].tolist()
                pages        = ["Dashboard Overview", "Individual MR Profile", "User Management", "My Profile"]
            else:  # MR
                mrs_filtered = current_mrs_df[current_mrs_df['Region'] == selected_region]
                mr_ids       = mrs_filtered['MR_ID'].tolist()
                pages        = ["Firm Overview", "My Profile"]

            page = st.radio("Nav", pages, label_visibility="collapsed", horizontal=True)

        with nc3:
            a, b, c = st.columns([1, 1, 2])
            with b:
                if st.button("🚪", help="Sign out"):
                    st.session_state['logged_in'] = False
                    st.rerun()
            with c:
                user_display = str(st.session_state['user']).capitalize()
                role_badge   = {"Head-Admin": "Admin", "Regional Admin": "Regional", "MR": "MR"}.get(role, role)
                st.markdown(f"""
                <div style='text-align:right; line-height:1.3;'>
                    <div style='font-size:.85rem; font-weight:600;'>{user_display}</div>
                    <div style='font-size:.7rem; color:#5A6585;'>{role_badge}</div>
                </div>
                """, unsafe_allow_html=True)

    st.markdown("<hr style='margin: 0 0 1.5rem 0;'>", unsafe_allow_html=True)

    # ── Impersonation banner ──
    if st.session_state.get('impersonator_user'):
        col_b1, col_b2 = st.columns([5, 1])
        with col_b1:
            st.warning(f"👀 You are currently impersonating **{st.session_state['user']}**. Actions will appear as this user.")
        with col_b2:
            if st.button("↩ Exit", use_container_width=True, type="primary"):
                st.session_state['user']   = st.session_state['impersonator_user']
                st.session_state['role']   = st.session_state['impersonator_role']
                st.session_state['region'] = st.session_state['impersonator_region']
                st.session_state['impersonator_user'] = None
                st.session_state['impersonator_role'] = None
                st.session_state['impersonator_region'] = None
                st.rerun()

    # ── Filtered data ──
    clients_filtered    = clients_df[clients_df['Region'].isin(mrs_filtered['Region'].unique())] if role == "Regional Admin" else clients_df
    attendance_filtered = attendance_df[attendance_df['MR_ID'].isin(mr_ids)]
    visits_filtered     = visits_df[visits_df['MR_ID'].isin(mr_ids)]

    # ── Route ──
    if page in ["Dashboard Overview", "Firm Overview"]:
        overview.render(mrs_filtered, clients_filtered, attendance_filtered, visits_filtered, role, selected_region)
    elif page == "Individual MR Profile":
        mr_profile.render(mrs_filtered, clients_filtered, attendance_filtered, visits_filtered)
    elif page == "User Management":
        user_management.render(st.session_state['mrs_df'], st.session_state['credentials'], role, selected_region)
    elif page == "My Profile":
        my_profile.render(st.session_state['user'], st.session_state['credentials'], st.session_state['mrs_df'], clients_filtered, attendance_filtered, visits_filtered)