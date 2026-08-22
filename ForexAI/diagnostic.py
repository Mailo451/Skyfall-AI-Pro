import streamlit as st
import sys
import os

st.title("🔍 Import Diagnostic")

st.markdown("### Current Working Directory")
st.code(os.getcwd())

st.markdown("### Python Path")
for p in sys.path:
    st.code(p)

st.markdown("### Files in Current Directory")
try:
    files = os.listdir(".")
    st.code("\n".join(files))
except Exception as e:
    st.error(str(e))

st.markdown("### Checking for data/ folder")
if os.path.exists("data"):
    st.success("data/ folder exists")
    st.code("\n".join(os.listdir("data")))
else:
    st.error("data/ folder NOT FOUND")

st.markdown("### Checking for data/__init__.py")
if os.path.exists("data/__init__.py"):
    st.success("data/__init__.py exists")
else:
    st.error("data/__init__.py NOT FOUND")

st.markdown("### Trying Import")
try:
    from data import mt5_client
    st.success("✅ from data import mt5_client — WORKS")
except Exception as e:
    st.error(f"❌ from data import mt5_client — FAILED: {e}")

try:
    import data.mt5_client
    st.success("✅ import data.mt5_client — WORKS")
except Exception as e:
    st.error(f"❌ import data.mt5_client — FAILED: {e}")

try:
    sys.path.insert(0, os.getcwd())
    from data import mt5_client
    st.success("✅ After sys.path.insert — WORKS")
except Exception as e:
    st.error(f"❌ After sys.path.insert — FAILED: {e}")
