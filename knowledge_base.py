"""
Insurance knowledge base.

This simple knowledge base holds FAQ-style content used in reply generation.
In production, you'd replace this with a vector database (e.g., Pinecone, Weaviate)
or a document store (e.g., S3 + embeddings).
"""

# Simple in-memory knowledge base for insurance domain
INSURANCE_KB: dict[str, str] = {
    "term_life": (
        "Term Life: level premiums for the chosen term, death benefit paid to "
        "named beneficiaries, optional riders (e.g., accidental death) subject "
        "to underwriting."
    ),
    "health": (
        "Health: hospitalization and outpatient coverage per plan schedule; "
        "pre-existing conditions per policy wording; network providers for cashless."
    ),
    "pricing": (
        "Pricing depends on age, sum assured, term, health disclosures, and "
        "underwriting outcome; a personalized illustration can be shared after "
        "basic details are confirmed."
    ),
}
