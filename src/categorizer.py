import streamlit as st
import yaml
import re
import os

def load_keywords(path=None):
    path = path or os.path.join(os.path.dirname(__file__), '..', 'keywords.yaml')
    try:
        with open(path, 'r') as f:
            return yaml.safe_load(f)
    except FileNotFoundError:
        return {}

KEYWORDS = load_keywords()

def keyword_fallback(description):
    desc = str(description).lower()
    for cat, kw_list in (KEYWORDS or {}).items():
        for kw in kw_list:
            if re.search(r'\b' + re.escape(kw.lower()) + r'\b', desc):
                return cat
    return "Uncategorized"

def call_llm_categorize(description, amount, context_summary=None):
    # Placeholder: implement actual LLM API call (Gemini/OpenAI) here.
    desc = str(description).lower()
    if 'salary' in desc:
        return ('Salary', 0.95)
    if 'rent' in desc:
        return ('Rent', 0.9)
    return (None, 0.0)

def categorize_transaction(description, amount, confidence_threshold=0.7, context_summary=None):
    cat, conf = call_llm_categorize(description, amount, context_summary)
    if cat and conf >= confidence_threshold:
        return cat, conf, 'llm'
    else:
        fallback = keyword_fallback(description)
        return fallback, 0.0, 'keywords'
