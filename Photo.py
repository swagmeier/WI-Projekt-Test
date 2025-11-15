import streamlit as st

col1, col2, col3 = st.columns([1, 2, 1])

col1.markdown("Welcome")
col2.markdown("Hello")

uploaded_pic = col2.file_uploader("Upload")  # also corrected function name
camera_photo = col2.camera_input("Take a pic")
