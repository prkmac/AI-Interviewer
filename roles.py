"""Central configuration of supported interview roles, aliases, and core subjects."""

from utils import clean_one_line

ROLE_CONFIG: dict[str, list[str]] = {
    "AI Engineer": [
        "LLMs and prompt engineering",
        "RAG pipelines and vector databases",
        "Python and AI API integration",
        "Model evaluation and hallucination mitigation",
    ],
    "Software Developer": [
        "Data structures and algorithms",
        "Object-oriented programming and design",
        "Databases, indexing, and SQL",
        "REST APIs and error handling",
    ],
    "Data Scientist": [
        "Probability, statistics, and hypothesis testing",
        "Exploratory data analysis and feature engineering",
        "Supervised and unsupervised ML modeling",
        "Python (Pandas, Scikit-learn) and SQL",
    ],
    "ML Engineer": [
        "Machine learning and deep learning architectures",
        "Model training, hyperparameter tuning, and validation",
        "MLOps, model deployment, and inference latency",
        "Feature pipelines and monitoring data drift",
    ],
    "Data Analyst": [
        "SQL queries, joins, and window functions",
        "Data cleaning with Python or spreadsheets",
        "Descriptive statistics and A/B testing",
        "Dashboard design and business KPIs",
    ],
    "Backend Developer": [
        "RESTful API design and authentication",
        "Relational databases, transactions, and SQL",
        "Caching, concurrency, and error handling",
        "Scalability and system design fundamentals",
    ],
}

# Support exact names (case-insensitive) plus common student/HR shorthand inputs.
ROLE_ALIASES: dict[str, str] = {
    **{role.lower(): role for role in ROLE_CONFIG},
    "ai engg": "AI Engineer",
    "ai dev": "AI Engineer",
    "software dev": "Software Developer",
    "sde": "Software Developer",
    "ds": "Data Scientist",
    "ml engg": "ML Engineer",
    "machine learning engineer": "ML Engineer",
    "machine learning engg": "ML Engineer",
    "da": "Data Analyst",
    "backend dev": "Backend Developer",
    "backend engineer": "Backend Developer",
}


def resolve_role(raw_input: str) -> str | None:
    """Return the canonical role name if allowed, or None otherwise."""
    cleaned = clean_one_line(raw_input, 60)
    if not cleaned:
        return None
    return ROLE_ALIASES.get(cleaned.lower())


def get_role_subjects(role: str) -> list[str]:
    """Return the configured core subjects for a role."""
    canonical = resolve_role(role) or role
    return list(ROLE_CONFIG.get(canonical, []))


def format_allowed_roles() -> str:
    """Return a readable comma-separated list of all supported roles."""
    return ", ".join(ROLE_CONFIG.keys())
