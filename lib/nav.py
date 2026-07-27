import streamlit as st

_PAGES: dict[str, object] = {}
_PREFIX = "nav_"


def register(key: str, page):
    _PAGES[key] = page


def go(key: str, **params):
    """Clear prior nav params, stash new ones in session_state, then switch page.

    (st.query_params does not reliably survive st.switch_page, so routing
    state lives in session_state instead — the Streamlit-idiomatic
    equivalent of URL path params in the React version.)
    """
    for k in [k for k in st.session_state if k.startswith(_PREFIX)]:
        del st.session_state[k]
    for k, v in params.items():
        st.session_state[_PREFIX + k] = v
    st.switch_page(_PAGES[key])


def qp(name: str, default=None):
    return st.session_state.get(_PREFIX + name, default)
