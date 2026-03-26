"""
Demo mode utilities — tooltips, badges, feature gating.
"""

import re
import streamlit as st
from pakfindata.config import DEMO_MODE, LLM_PROVIDER, LLM_API_KEY, LLM_MODEL

# ── Sync button keywords (auto-disabled in demo mode) ────────────────────
_SYNC_KEYWORDS = re.compile(
    r"sync|seed|scrape|fetch|migrate|backfill|start collector|start service"
    r"|start background|run full|stop sync|stop scrape|batch scrape"
    r"|deep scrape|download|csv →|fresh sync|resume|refresh ranking"
    r"|load.*data|start.*load",
    re.IGNORECASE,
)

_original_button = st.button


def _demo_button(label, *args, **kwargs):
    """Wrapper that auto-disables sync/scrape buttons in demo mode."""
    if DEMO_MODE and _SYNC_KEYWORDS.search(str(label)):
        kwargs["disabled"] = True
    return _original_button(label, *args, **kwargs)


if DEMO_MODE:
    st.button = _demo_button


def demo_badge():
    """Show demo badge in sidebar."""
    if DEMO_MODE:
        st.sidebar.markdown("""
        <div style="background:#1E2530;border:1px solid #C8A96E;border-radius:8px;
                    padding:8px 12px;margin-bottom:16px;text-align:center;">
            <span style="color:#C8A96E;font-weight:bold;font-size:14px;">DEMO MODE</span><br>
            <span style="color:#888;font-size:11px;">Top 50 symbols | 30 days history</span>
        </div>
        """, unsafe_allow_html=True)


def demo_tooltip(feature: str, description: str):
    """Show tooltip explaining a demo feature."""
    if DEMO_MODE:
        with st.expander(f"Info: {feature}", expanded=False):
            st.caption(description)


def gate_live_feature(feature_name: str) -> bool:
    """Block live/scraping features in demo mode."""
    if DEMO_MODE:
        st.info(f"**{feature_name}** is disabled in demo mode. "
                f"Live data requires PSX API access.")
        return False
    return True


def llm_available() -> bool:
    """Check if LLM is configured."""
    return LLM_PROVIDER != "none" and LLM_API_KEY != ""


def get_llm_response(prompt: str, system: str = "") -> str:
    """Get LLM response using configured provider."""
    if not llm_available():
        return "AI commentary requires an API key. Set LLM_API_KEY in docker-compose.yml"

    try:
        if LLM_PROVIDER == "openai":
            import openai
            client = openai.OpenAI(api_key=LLM_API_KEY)
            messages = []
            if system:
                messages.append({"role": "system", "content": system})
            messages.append({"role": "user", "content": prompt})
            response = client.chat.completions.create(
                model=LLM_MODEL,
                messages=messages,
                max_tokens=500
            )
            return response.choices[0].message.content

        elif LLM_PROVIDER == "anthropic":
            import anthropic
            client = anthropic.Anthropic(api_key=LLM_API_KEY)
            response = client.messages.create(
                model=LLM_MODEL or "claude-sonnet-4-20250514",
                max_tokens=500,
                system=system,
                messages=[{"role": "user", "content": prompt}]
            )
            return response.content[0].text

        else:
            return "Unknown LLM provider. Use 'openai' or 'anthropic'."

    except Exception as e:
        return f"LLM error: {str(e)}"
