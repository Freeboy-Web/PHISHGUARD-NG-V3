
from urllib.parse import urlparse


SENSITIVE_WORDS = [
    "confirm",
    "account",
    "secure",
    "webscr",
    "banking",
    "login",
    "signin",
]


def extract_features(url):
    """
    Extract the 13 URL features expected by the trained model.

    Important:
    The dataset's original valid_url generation method is unknown.
    This function uses a syntax-based approximation, not a live
    website availability check. Predictions may differ from the
    original dataset's feature-generation process.
    """

    url = (url or "").strip()

    if not url:
        raise ValueError("Please enter a URL to scan.")

    # Normalize URLs without a scheme for feature extraction.
    normalized_url = url

    if not normalized_url.startswith(("http://", "https://")):
        normalized_url = "https://" + normalized_url

    parsed = urlparse(normalized_url)
    lower_url = normalized_url.lower()

    # 1. Total URL length
    url_length = len(normalized_url)

    # 2. Approximate URL syntax validity.
    # This does NOT check whether the website is live.
    hostname = parsed.hostname or ""
    valid_url = int(
        parsed.scheme in ("http", "https")
        and bool(hostname)
        and "." in hostname
        and " " not in normalized_url
    )

    # 3. Number of @ symbols
    at_symbol = normalized_url.count("@")

    # 4. Number of occurrences of sensitive words
    sensitive_words_count = sum(
        lower_url.count(word) for word in SENSITIVE_WORDS
    )

    # 5. Number of characters in the URL path
    path_length = len(parsed.path)

    # 6. HTTPS indicator
    isHttps = int(parsed.scheme.lower() == "https")

    # 7–13. Character/string occurrence counts
    nb_dots = normalized_url.count(".")
    nb_hyphens = normalized_url.count("-")
    nb_and = lower_url.count("and")
    nb_or = lower_url.count("or")
    nb_www = lower_url.count("www")
    nb_com = lower_url.count("com")
    nb_underscore = normalized_url.count("_")

    return [
        url_length,
        valid_url,
        at_symbol,
        sensitive_words_count,
        path_length,
        isHttps,
        nb_dots,
        nb_hyphens,
        nb_and,
        nb_or,
        nb_www,
        nb_com,
        nb_underscore,
    ]
