import os
import re
import smtplib
from email.message import EmailMessage
from pathlib import Path

import pandas as pd
import streamlit as st


# ============================================================
# OPTIONAL PROJECT MODULES
# ============================================================

try:
    from search_agent import hunt_leads
except Exception:
    hunt_leads = None

try:
    from extractor_agent import extract_client_details
except Exception:
    extract_client_details = None

try:
    from extractor_agent import generate_cold_email_content
except Exception:
    generate_cold_email_content = None

try:
    from mailer_agent import send_email as project_send_email
except Exception:
    project_send_email = None


# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="Auto Lead Generator",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ============================================================
# LOAD .ENV
# ============================================================

try:
    from dotenv import load_dotenv

    project_dir = Path(__file__).resolve().parent
    load_dotenv(project_dir / ".env")
    load_dotenv()
except Exception:
    pass


# ============================================================
# EMAIL CONFIGURATION
# ============================================================

SENDER_EMAIL = os.getenv("SENDER_EMAIL", "").strip()
SENDER_PASSWORD = os.getenv("SENDER_PASSWORD", "").strip()


def email_configured():
    return bool(SENDER_EMAIL and SENDER_PASSWORD)


# ============================================================
# SAFE EMAIL SENDER
# ============================================================

def send_email_direct(
    recipient,
    subject,
    body
):
    """
    Fallback email sender.
    Uses Gmail SMTP when SENDER_EMAIL and
    SENDER_PASSWORD are available.
    """

    if not email_configured():
        return False, "Email configuration is missing."

    try:

        msg = EmailMessage()

        msg["From"] = SENDER_EMAIL
        msg["To"] = recipient
        msg["Subject"] = subject

        msg.set_content(body)

        with smtplib.SMTP(
            "smtp.gmail.com",
            587,
            timeout=30
        ) as server:

            server.starttls()

            server.login(
                SENDER_EMAIL,
                SENDER_PASSWORD
            )

            server.send_message(msg)

        return True, "Email sent successfully."

    except Exception as e:

        return False, str(e)


# ============================================================
# EMAIL SENDER WRAPPER
# ============================================================

def send_email_safe(
    recipient,
    subject,
    body
):

    # Try existing project mailer first
    if project_send_email:

        try:

            result = project_send_email(
                recipient,
                subject,
                body
            )

            if isinstance(result, tuple):

                if len(result) >= 2:
                    return bool(result[0]), str(result[1])

                if len(result) == 1:
                    return bool(result[0]), ""

            if isinstance(result, bool):

                return result, (
                    "Email sent."
                    if result
                    else "Email could not be sent."
                )

            return True, str(result)

        except Exception:
            pass

    # Fallback SMTP sender
    return send_email_direct(
        recipient,
        subject,
        body
    )


# ============================================================
# EMAIL EXTRACTION HELPERS
# ============================================================

EMAIL_REGEX = re.compile(
    r"\b[A-Z0-9._%+\-]+@[A-Z0-9.\-]+\.[A-Z]{2,}\b",
    re.IGNORECASE
)


def clean_email(value):

    if not value:
        return ""

    match = EMAIL_REGEX.search(
        str(value)
    )

    if match:
        return match.group(0).lower().strip()

    return ""


def is_valid_public_email(email):

    if not email:
        return False

    email = email.lower().strip()

    if "@" not in email:
        return False

    blocked = [
        "example.com",
        "example.org",
        "example.net",
        "test.com",
        "domain.com",
        "email.com",
    ]

    if any(
        item in email
        for item in blocked
    ):
        return False

    return bool(
        EMAIL_REGEX.fullmatch(email)
    )


# ============================================================
# GENERIC VALUE HELPER
# ============================================================

def first_value(
    data,
    keys,
    default=""
):

    if not isinstance(data, dict):
        return default

    for key in keys:

        value = data.get(key)

        if value is not None:

            value = str(value).strip()

            if value:
                return value

    return default


# ============================================================
# NORMALIZE SEARCH RESULTS
# ============================================================

def normalize_lead(raw):

    if isinstance(raw, str):

        return {
            "title": raw,
            "url": "",
            "snippet": "",
            "email": ""
        }

    if not isinstance(raw, dict):

        return {
            "title": "Unknown Business",
            "url": "",
            "snippet": "",
            "email": ""
        }

    title = first_value(
        raw,
        [
            "title",
            "name",
            "business_name",
            "company_name"
        ],
        "Unknown Business"
    )

    url = first_value(
        raw,
        [
            "url",
            "href",
            "link",
            "website"
        ],
        ""
    )

    snippet = first_value(
        raw,
        [
            "snippet",
            "description",
            "summary",
            "text"
        ],
        ""
    )

    email = clean_email(
        first_value(
            raw,
            [
                "email",
                "email_address",
                "contact_email"
            ],
            ""
        )
    )

    return {
        "title": title,
        "url": url,
        "snippet": snippet,
        "email": email
    }


# ============================================================
# EXTRACT DETAILS
# ============================================================

def extract_details(raw):

    normalized = normalize_lead(raw)

    title = normalized["title"]
    url = normalized["url"]
    snippet = normalized["snippet"]

    details = {}

    if extract_client_details:

        try:

            result = extract_client_details(
                raw
            )

            if isinstance(result, dict):
                details = result

        except Exception:
            details = {}

    business_name = first_value(
        details,
        [
            "business_name",
            "company_name",
            "name",
            "title"
        ],
        title
    )

    website = first_value(
        details,
        [
            "website",
            "url",
            "href",
            "link"
        ],
        url
    )

    summary = first_value(
        details,
        [
            "summary",
            "description",
            "about",
            "business_description"
        ],
        snippet
    )

    email = clean_email(
        first_value(
            details,
            [
                "email",
                "email_address",
                "contact_email"
            ],
            normalized["email"]
        )
    )

    # Search all dictionary values as fallback
    if not email:

        for value in details.values():

            found = clean_email(value)

            if found:

                email = found
                break

    return {
        "Business Name": business_name,
        "Website": website,
        "Email": email,
        "Summary": summary
    }


# ============================================================
# EMAIL CONTENT
# ============================================================

def create_email(
    business_name,
    offer,
    summary
):

    if generate_cold_email_content:

        try:

            result = generate_cold_email_content(
                business_name,
                offer,
                summary
            )

            if isinstance(result, str) and result.strip():

                return result.strip()

        except Exception:
            pass

    return f"""Hello,

I came across {business_name} while researching businesses in your industry.

I help businesses with {offer}.

I noticed that your company is active in this space and I thought our services may be useful for your business.

If you are interested, I would be happy to share a few ideas and discuss how we could help.

Best regards,
{SENDER_EMAIL or "Your Name"}
"""


# ============================================================
# CUSTOM CSS
# ============================================================

st.markdown(
    """
    <style>

    /* ======================================================
       APP BACKGROUND
       ====================================================== */

    .stApp {
        background:
            radial-gradient(
                circle at 15% 10%,
                rgba(37, 99, 235, 0.16),
                transparent 30%
            ),
            radial-gradient(
                circle at 85% 15%,
                rgba(124, 58, 237, 0.14),
                transparent 30%
            ),
            linear-gradient(
                135deg,
                #050914 0%,
                #0b1220 50%,
                #050914 100%
            );
    }


    /* ======================================================
       MAIN WIDTH
       ====================================================== */

    .block-container {
        max-width: 1450px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }


    /* ======================================================
       SIDEBAR
       ====================================================== */

    section[data-testid="stSidebar"] {
        background:
            linear-gradient(
                180deg,
                #07101f 0%,
                #040913 100%
            );

        border-right:
            1px solid
            rgba(148, 163, 184, 0.13);

        box-shadow:
            15px 0 45px
            rgba(0, 0, 0, 0.30);
    }


    /* ======================================================
       SIDEBAR BRAND
       ====================================================== */

    .brand {
        padding:
            10px 5px 25px;

        text-align:
            center;

        font-size:
            24px;

        font-weight:
            800;

        color:
            #ffffff;
    }


    .brand-blue {
        color:
            #60a5fa;
    }


    /* ======================================================
       3D HERO
       IMPORTANT:
       This is NOT HTML.
       It uses normal Streamlit containers.
       ====================================================== */

    .hero-box {
        padding:
            38px 42px;

        border-radius:
            28px;

        background:
            linear-gradient(
                145deg,
                #17243b 0%,
                #0c1424 55%,
                #080e19 100%
            );

        border:
            1px solid
            rgba(148, 163, 184, 0.17);

        box-shadow:
            0 30px 70px
            rgba(0, 0, 0, 0.42),

            inset 0 1px 0
            rgba(255, 255, 255, 0.08),

            inset 0 -12px 30px
            rgba(0, 0, 0, 0.15);

        margin-bottom:
            24px;
    }


    .hero-small {
        color:
            #60a5fa;

        font-size:
            12px;

        font-weight:
            800;

        letter-spacing:
            1.5px;
    }


    .hero-main {
        color:
            #f8fafc;

        font-size:
            42px;

        font-weight:
            850;

        line-height:
            1.15;

        margin-top:
            10px;
    }


    .hero-desc {
        color:
            #94a3b8;

        font-size:
            15px;

        margin-top:
            12px;

        line-height:
            1.7;
    }


    /* ======================================================
       CARDS
       ====================================================== */

    .metric-card {
        padding:
            22px;

        border-radius:
            20px;

        background:
            linear-gradient(
                145deg,
                #172338,
                #0c1422
            );

        border:
            1px solid
            rgba(148, 163, 184, 0.13);

        box-shadow:
            0 20px 45px
            rgba(0, 0, 0, 0.30),

            inset 0 1px 0
            rgba(255, 255, 255, 0.06);
    }


    .metric-label {
        color:
            #94a3b8;

        font-size:
            12px;

        text-transform:
            uppercase;

        font-weight:
            700;

        letter-spacing:
            1px;
    }


    .metric-number {
        color:
            #ffffff;

        font-size:
            32px;

        font-weight:
            850;

        margin-top:
            5px;
    }


    /* ======================================================
       BUTTONS
       ====================================================== */

    div.stButton > button {

        min-height:
            52px;

        border-radius:
            14px;

        border:
            1px solid
            rgba(147, 197, 253, 0.30);

        background:
            linear-gradient(
                135deg,
                #2563eb,
                #4f46e5
            );

        color:
            #ffffff;

        font-weight:
            800;

        box-shadow:
            0 14px 30px
            rgba(37, 99, 235, 0.30),

            inset 0 1px 0
            rgba(255, 255, 255, 0.20);
    }


    div.stButton > button:hover {

        transform:
            translateY(-2px);

        box-shadow:
            0 20px 40px
            rgba(37, 99, 235, 0.40);
    }


    /* ======================================================
       INPUTS
       ====================================================== */

    div[data-baseweb="input"],
    div[data-baseweb="textarea"] {

        border-radius:
            12px;
    }


    /* ======================================================
       DATAFRAME
       ====================================================== */

    div[data-testid="stDataFrame"] {

        border-radius:
            16px;

        overflow:
            hidden;

        border:
            1px solid
            rgba(148, 163, 184, 0.13);
    }


    /* ======================================================
       FOOTER
       ====================================================== */

    .footer {
        text-align:
            center;

        color:
            #64748b;

        font-size:
            12px;

        margin-top:
            35px;

        padding-top:
            20px;

        border-top:
            1px solid
            rgba(148, 163, 184, 0.08);
    }

    </style>
    """,
    unsafe_allow_html=True
)


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.markdown(
        '<div class="brand">⚡ <span class="brand-blue">Lead</span> Generator</div>',
        unsafe_allow_html=True
    )

    st.subheader("Campaign Settings")

    category = st.text_input(
        "Target Category",
        value="Software House",
        placeholder="e.g. Software House"
    )

    location = st.text_input(
        "Location",
        value="Lahore",
        placeholder="e.g. Lahore"
    )

    offer = st.text_area(
        "Your Offer",
        value="AI Development Services",
        height=100
    )

    max_leads = st.slider(
        "Maximum Leads",
        min_value=1,
        max_value=20,
        value=3
    )

    st.divider()

    # ========================================================
    # EMAIL FILTER
    # Kept as requested.
    # No Gmail-only checkbox.
    # ========================================================

    st.subheader("📧 Email Filter")

    st.caption(
        "Leads with publicly available business email "
        "addresses will be included."
    )

    st.divider()

    # ========================================================
    # OPTIONAL EMAIL
    # ========================================================

    st.subheader("✉️ Optional Actions")

    send_emails = st.checkbox(
        "Send emails automatically",
        value=False
    )

    if send_emails:

        if email_configured():

            st.success(
                "Email configuration detected."
            )

        else:

            st.error(
                "Email configuration missing. "
                "Check SENDER_EMAIL and SENDER_PASSWORD "
                "in your .env file."
            )


# ============================================================
# HERO
# ============================================================

# IMPORTANT:
# No <div>, no hero HTML and no textwrap.
# Streamlit's native containers are used here.

with st.container():

    st.markdown(
        '<div class="hero-box">',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="hero-small">AI POWERED LEAD GENERATION</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="hero-main">🤖 Auto Lead Generator</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="hero-desc">Discover businesses • Extract public contact data • Generate personalized outreach</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '</div>',
        unsafe_allow_html=True
    )


# ============================================================
# LAUNCH
# ============================================================

launch = st.button(
    "🚀  Launch Lead Generation",
    use_container_width=True,
    type="primary"
)


# ============================================================
# SESSION STATE
# ============================================================

if "leads" not in st.session_state:

    st.session_state.leads = []


# ============================================================
# LEAD GENERATION
# ============================================================

if launch:

    if not category.strip():

        st.error(
            "Please enter a target category."
        )

        st.stop()


    if not location.strip():

        st.error(
            "Please enter a location."
        )

        st.stop()


    if not offer.strip():

        st.error(
            "Please enter your offer."
        )

        st.stop()


    if hunt_leads is None:

        st.error(
            "search_agent.py could not be loaded. "
            "Make sure it is in the same folder as app.py."
        )

        st.stop()


    # --------------------------------------------------------
    # RESET
    # --------------------------------------------------------

    st.session_state.leads = []


    # --------------------------------------------------------
    # STATUS
    # --------------------------------------------------------

    status = st.empty()

    progress = st.progress(0)


    status.info(
        "🔎 Searching for potential businesses..."
    )


    # --------------------------------------------------------
    # SEARCH
    # --------------------------------------------------------

    raw_results = None


    try:

        # Try the most common parameter styles
        try:

            raw_results = hunt_leads(
                category=category.strip(),
                location=location.strip(),
                max_results=max_leads * 12
            )

        except TypeError:

            try:

                raw_results = hunt_leads(
                    category.strip(),
                    location.strip(),
                    max_leads * 12
                )

            except TypeError:

                raw_results = hunt_leads(
                    category.strip(),
                    location.strip()
                )

    except Exception as e:

        status.error(
            f"Search error: {e}"
        )

        st.stop()


    if raw_results is None:

        raw_results = []


    if not isinstance(
        raw_results,
        list
    ):

        try:
            raw_results = list(raw_results)
        except Exception:
            raw_results = []


    status.info(
        f"🔎 {len(raw_results)} potential businesses found. "
        "Extracting public emails..."
    )


    # --------------------------------------------------------
    # PROCESS
    # --------------------------------------------------------

    for index, raw in enumerate(
        raw_results
    ):

        if len(
            st.session_state.leads
        ) >= max_leads:

            break


        percentage = int(
            ((index + 1) /
             max(1, len(raw_results)))
            * 100
        )

        progress.progress(
            min(percentage, 100)
        )


        lead = extract_details(
            raw
        )


        business_name = lead[
            "Business Name"
        ]

        email = clean_email(
            lead["Email"]
        )


        # ----------------------------------------------------
        # EMAIL FILTER
        #
        # IMPORTANT:
        # We accept public business emails.
        # We do NOT restrict to Gmail.
        # ----------------------------------------------------

        if not is_valid_public_email(
            email
        ):

            continue


        # ----------------------------------------------------
        # EMAIL
        # ----------------------------------------------------

        email_status = "Not Sent"


        if send_emails:

            status.info(
                f"✉️ Sending email to {email}..."
            )


            email_body = create_email(
                business_name,
                offer,
                lead["Summary"]
            )


            success, message = send_email_safe(

                email,

                f"Business Inquiry — {business_name}",

                email_body
            )


            if success:

                email_status = "Sent"

            else:

                email_status = (
                    f"Failed: {message}"
                )


        # ----------------------------------------------------
        # SAVE LEAD
        # ----------------------------------------------------

        st.session_state.leads.append(

            {
                "Business Name":
                    business_name,

                "Email":
                    email,

                "Website":
                    lead["Website"],

                "Summary":
                    lead["Summary"],

                "Email Status":
                    email_status
            }
        )


    # --------------------------------------------------------
    # FINISHED
    # --------------------------------------------------------

    progress.progress(100)


    total = len(
        st.session_state.leads
    )


    if total:

        status.success(
            f"✅ Completed. {total} verified lead(s) found."
        )

    else:

        status.warning(
            "Businesses were found, but no public "
            "business email addresses passed the filter."
        )


# ============================================================
# RESULTS
# ============================================================

if st.session_state.leads:

    st.divider()

    st.subheader(
        "📋 Verified Leads"
    )

    df = pd.DataFrame(
        st.session_state.leads
    )


    # --------------------------------------------------------
    # METRICS
    # --------------------------------------------------------

    col1, col2, col3 = st.columns(3)


    with col1:

        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-label">
                    Verified Leads
                </div>
                <div class="metric-number">
                    {len(df)}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )


    with col2:

        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-label">
                    Public Emails
                </div>
                <div class="metric-number">
                    {df["Email"].notna().sum()}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )


    with col3:

        if "Email Status" in df.columns:

            sent = (
                df["Email Status"]
                .astype(str)
                .str.lower()
                .str.startswith("sent")
                .sum()
            )

        else:

            sent = 0


        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-label">
                    Emails Sent
                </div>
                <div class="metric-number">
                    {sent}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )


    st.write("")


    # --------------------------------------------------------
    # TABLE
    # --------------------------------------------------------

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True,
        height=380
    )


    # --------------------------------------------------------
    # CSV
    # --------------------------------------------------------

    csv = df.to_csv(
        index=False
    ).encode("utf-8")


    st.download_button(
        "⬇️ Download Leads CSV",
        data=csv,
        file_name="verified_leads.csv",
        mime="text/csv",
        use_container_width=True
    )


    # --------------------------------------------------------
    # EMAIL PREVIEW
    # --------------------------------------------------------

    if not send_emails:

        st.divider()

        st.subheader(
            "✉️ Email Preview"
        )


        preview = st.session_state.leads[0]


        email_preview = create_email(
            preview["Business Name"],
            offer,
            preview["Summary"]
        )


        with st.expander(
            "Preview Personalized Email"
        ):

            st.text_area(
                "Email",
                value=email_preview,
                height=260
            )


# ============================================================
# FOOTER
# ============================================================

st.markdown(
    '<div class="footer">Auto Lead Generator • AI-Powered Business Prospecting</div>',
    unsafe_allow_html=True
)