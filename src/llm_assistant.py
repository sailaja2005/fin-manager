import streamlit as st
import pandas as pd

def build_context(df, months=3, top_n=5):
    df = df.copy()
    df['date'] = pd.to_datetime(df['date'])
    cutoff = pd.Timestamp.now() - pd.DateOffset(months=months)
    recent = df[df['date'] >= cutoff].sort_values('date', ascending=False).head(top_n)
    monthly_summary = df.groupby(pd.Grouper(key='date', freq='M')).agg({'amount': ['sum']}).tail(months)
    recent_txt = "\n".join([f"{r['date'].strftime('%Y-%m-%d')}: {r['description']} — ₹{r['amount']} ({r['category']})" for _,r in recent.iterrows()])
    return {
        'recent_transactions': recent_txt,
        'monthly_summary': monthly_summary.to_string()
    }

def call_llm_api(prompt, api_key=None):
    # Placeholder - implement actual LLM call here (Gemini/OpenAI)
    return "LLM response placeholder. Replace call_llm_api with a real API call."

def ask_assistant(df, user_query):
    ctx = build_context(df)
    prompt = f"""You are a helpful personal finance assistant. Use the context below to answer the user's question.

Context:\nRecent transactions:\n{ctx['recent_transactions']}\n\nUser question: {user_query}"""
    return call_llm_api(prompt)
