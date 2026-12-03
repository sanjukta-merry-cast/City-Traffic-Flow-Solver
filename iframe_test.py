import streamlit as st
import streamlit.components.v1 as components

st.title("HTML Component Test")

components.html("""
<div style="background:#222;color:white;padding:30px;border-radius:12px;text-align:center;">
    <h1>HTML IS WORKING!</h1>
    <p>If you can see this, Streamlit can render HTML.</p>
</div>
""", height=180)
