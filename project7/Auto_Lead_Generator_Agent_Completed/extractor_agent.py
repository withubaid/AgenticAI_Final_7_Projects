import os
import re
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup
from ddgs import DDGS
from dotenv import load_dotenv
from google import genai


load_dotenv()


EMAIL_RE = re.compile(
    r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
    re.IGNORECASE
)


HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 "
        "(KHTML, like Gecko) "
        "Chrome/151.0 Safari/537.36"
    )
}


# =========================================================
# CLEAN EMAIL
# =========================================================

def clean_email(email):

    email = email.strip().lower()

    email = re.sub(
        r"^(mailto:|email:)\s*",
        "",
        email
    )

    return email.rstrip(
        ".,;:)]}>\"'"
    )


# =========================================================
# FIND EMAILS
# =========================================================

def find_emails(text):

    if not text:
        return []

    emails = EMAIL_RE.findall(text)

    cleaned = []

    for email in emails:

        email = clean_email(email)

        if email not in cleaned:

            # Ignore image/file extensions
            if not email.endswith(
                (
                    ".png",
                    ".jpg",
                    ".jpeg",
                    ".gif",
                    ".webp",
                    ".svg"
                )
            ):
                cleaned.append(email)

    return cleaned


# =========================================================
# FETCH WEBSITE
# =========================================================

def fetch_page(url):

    if not url:
        return "", url

    if not url.startswith(
        ("http://", "https://")
    ):
        return "", url

    try:

        response = requests.get(
            url,
            headers=HEADERS,
            timeout=15,
            allow_redirects=True
        )

        response.raise_for_status()

        content_type = response.headers.get(
            "content-type",
            ""
        )

        if "text/html" not in content_type:

            return "", response.url

        return (
            response.text[:2000000],
            response.url
        )

    except requests.RequestException as e:

        print(
            f"Website fetch failed: {url}"
        )

        print(e)

        return "", url


# =========================================================
# FIND CONTACT PAGES
# =========================================================

def find_contact_pages(
    base_url,
    html
):

    if not html:
        return []

    soup = BeautifulSoup(
        html,
        "html.parser"
    )

    base_domain = urlparse(
        base_url
    ).netloc

    pages = []

    for link in soup.find_all(
        "a",
        href=True
    ):

        href = link.get(
            "href",
            ""
        )

        text = " ".join(
            link.stripped_strings
        ).lower()

        full_url = urljoin(
            base_url,
            href
        )

        domain = urlparse(
            full_url
        ).netloc

        if domain != base_domain:
            continue

        search_text = (
            text
            + " "
            + href.lower()
        )

        keywords = [
            "contact",
            "about",
            "team",
            "get-in-touch",
            "reach-us",
            "contact-us"
        ]

        if any(
            word in search_text
            for word in keywords
        ):

            if full_url not in pages:

                pages.append(
                    full_url
                )

    return pages[:5]


# =========================================================
# SEARCH EMAIL AGAIN
# =========================================================

def search_email_fallback(
    business_name,
    website=""
):

    queries = [
        f'"{business_name}" email',
        f'"{business_name}" contact email',
        f'"{business_name}" gmail.com',
    ]

    emails = []

    if website:

        domain = urlparse(
            website
        ).netloc

        domain = domain.replace(
            "www.",
            ""
        )

        if domain:

            queries.insert(
                0,
                f'site:{domain} "@{domain}"'
            )

    try:

        with DDGS() as ddgs:

            for query in queries:

                try:

                    results = ddgs.text(
                        query,
                        region="wt-wt",
                        safesearch="moderate",
                        max_results=5
                    )

                    for result in results or []:

                        text = (
                            result.get(
                                "title",
                                ""
                            )
                            + " "
                            +
                            result.get(
                                "body",
                                ""
                            )
                            + " "
                            +
                            result.get(
                                "href",
                                ""
                            )
                        )

                        emails.extend(
                            find_emails(text)
                        )

                except Exception as e:

                    print(
                        "Fallback search error:",
                        e
                    )

    except Exception as e:

        print(
            "DDGS fallback error:",
            e
        )

    # Remove duplicates
    return list(
        dict.fromkeys(
            emails
        )
    )


# =========================================================
# GEMINI CLIENT
# =========================================================

def get_gemini_client():

    api_key = os.getenv(
        "GEMINI_API_KEY",
        ""
    ).strip()

    if not api_key:

        return None

    if api_key.lower() in [
        "your_key_here",
        "key available",
        "key availbal"
    ]:

        return None

    try:

        return genai.Client(
            api_key=api_key
        )

    except Exception as e:

        print(
            "Gemini error:",
            e
        )

        return None


# =========================================================
# BUSINESS SUMMARY
# =========================================================

def generate_business_summary(
    business_name,
    text
):

    client = get_gemini_client()

    if not client:

        return (
            "Business information "
            "was extracted from public "
            "web content."
        )

    prompt = f"""
Business Name:
{business_name}

Public Website Content:
{text[:12000]}

Write ONE short factual sentence
about what this business does.

Do NOT invent information.
Do NOT add fake claims.
"""

    try:

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )

        result = (
            response.text
            or ""
        ).strip()

        if result:

            return result

    except Exception as e:

        print(
            "Gemini summary error:",
            e
        )

    return (
        "Business information "
        "was extracted from public "
        "web content."
    )


# =========================================================
# MAIN EXTRACTION FUNCTION
# =========================================================

def extract_client_details(
    search_result
):

    title = (
        search_result.get(
            "title",
            ""
        )
        or ""
    ).strip()

    snippet = (
        search_result.get(
            "body",
            ""
        )
        or ""
    ).strip()

    source_url = (
        search_result.get(
            "href",
            ""
        )
        or ""
    ).strip()


    # -----------------------------------------------------
    # STEP 1
    # Check search result itself
    # -----------------------------------------------------

    emails = find_emails(
        f"""
        {title}
        {snippet}
        {source_url}
        """
    )


    # -----------------------------------------------------
    # STEP 2
    # Open website
    # -----------------------------------------------------

    html, final_url = fetch_page(
        source_url
    )


    # -----------------------------------------------------
    # STEP 3
    # Search entire website
    # -----------------------------------------------------

    if html:

        emails.extend(
            find_emails(
                html
            )
        )


    # -----------------------------------------------------
    # STEP 4
    # Search Contact / About pages
    # -----------------------------------------------------

    if html:

        contact_pages = (
            find_contact_pages(
                final_url or source_url,
                html
            )
        )

        for contact_url in contact_pages:

            contact_html, _ = fetch_page(
                contact_url
            )

            if contact_html:

                contact_emails = (
                    find_emails(
                        contact_html
                    )
                )

                emails.extend(
                    contact_emails
                )

                if contact_emails:

                    break


    # Remove duplicates
    emails = list(
        dict.fromkeys(
            emails
        )
    )


    # -----------------------------------------------------
    # STEP 5
    # Public search fallback
    # -----------------------------------------------------

    business_name = (
        title
        if title
        else "Unknown Business"
    )


    # Clean business name
    if " | " in business_name:

        business_name = (
            business_name
            .split(" | ")[0]
            .strip()
        )

    if " - " in business_name:

        business_name = (
            business_name
            .split(" - ")[0]
            .strip()
        )


    if not emails:

        fallback_emails = (
            search_email_fallback(
                business_name,
                final_url or source_url
            )
        )

        emails.extend(
            fallback_emails
        )


    # Remove duplicates again
    emails = list(
        dict.fromkeys(
            emails
        )
    )


    # -----------------------------------------------------
    # STEP 6
    # Select best email
    # -----------------------------------------------------

    preferred_prefixes = (
        "info@",
        "contact@",
        "hello@",
        "sales@",
        "admin@",
        "office@",
        "support@",
        "inquiries@",
        "enquiries@"
    )


    preferred_emails = []

    for email in emails:

        if email.startswith(
            preferred_prefixes
        ):

            preferred_emails.append(
                email
            )


    if preferred_emails:

        selected_email = (
            preferred_emails[0]
        )

    elif emails:

        selected_email = emails[0]

    else:

        selected_email = "Not Found"


    # -----------------------------------------------------
    # STEP 7
    # Business text
    # -----------------------------------------------------

    if html:

        soup = BeautifulSoup(
            html,
            "html.parser"
        )

        page_text = " ".join(
            soup.stripped_strings
        )

        page_text = page_text[:15000]

    else:

        page_text = snippet


    # -----------------------------------------------------
    # STEP 8
    # Gemini summary
    # -----------------------------------------------------

    summary = (
        generate_business_summary(
            business_name,
            page_text
        )
    )


    return {

        "business_name":
            business_name,

        "email":
            selected_email,

        "summary":
            summary,

        "website":
            final_url or source_url,

    }


# =========================================================
# COLD EMAIL GENERATOR
# =========================================================

def generate_cold_email_content(
    business_name,
    offer,
    summary=""
):

    client = get_gemini_client()


    if not client:

        return f"""Hi {business_name} Team,

I came across your business online and wanted to introduce our {offer}.

{summary}

If you're interested, I'd be happy to share a few ideas that could help your business.

Best regards
"""


    prompt = f"""
Write a short professional B2B cold email.

Business:
{business_name}

Service:
{offer}

Business Summary:
{summary}

Rules:

- Maximum 90 words.
- Professional tone.
- No fake claims.
- No guaranteed results.
- Do not mention AI.
- Include one clear call to action.
- Return ONLY the email body.
"""


    try:

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )

        email = (
            response.text
            or ""
        ).strip()

        if email:

            return email

    except Exception as e:

        print(
            "Gemini email error:",
            e
        )


    return f"""Hi {business_name} Team,

I'd like to introduce our {offer}.

Would you be open to a quick conversation about how we could help your business?

Best regards
"""