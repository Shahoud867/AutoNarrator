import streamlit as st
import pandas as pd
import os
from data_handler import load_csv, profile_data, detect_column_types
from visualizer import generate_charts
from insight_generator import generate_insights
from narrator import create_narrated_story

def main():
    st.set_page_config(
        page_title="AutoNarrator",
        page_icon="📊",
        layout="wide"
    )
    
    # Increase file upload limit
    st.config.set_option('server.maxUploadSize', 800)
    
    st.title("📊 AutoNarrator - Data Storytelling from CSV")
    st.markdown("*Transform your data into compelling narrated stories in seconds*")
    
    # Sidebar configuration
    st.sidebar.header("Configuration")
    openai_key = st.sidebar.text_input("OpenAI API Key (optional)", type="password")
    voice_rate = st.sidebar.slider("Narration Speed", 100, 300, 150)
    
    # File upload
    uploaded_file = st.file_uploader("Upload your CSV file (up to 800MB)", type=['csv'])
    
    if uploaded_file is not None:
        try:
            # Load and display data
            df = load_csv(uploaded_file)
            st.success(f"✅ Loaded dataset: {df.shape[0]} rows, {df.shape[1]} columns")
            
            # Show data preview
            with st.expander("📋 Data Preview"):
                st.dataframe(df.head())
            
            if st.button("🚀 Generate Story", type="primary"):
                with st.spinner("Analyzing data and generating story..."):
                    
                    # Data profiling
                    profile = profile_data(df)
                    column_types = detect_column_types(df)
                    
                    # Generate visualizations
                    st.subheader("📈 Data Visualizations")
                    chart_files = generate_charts(df)
                    
                    # Display charts
                    cols = st.columns(len(chart_files))
                    for i, chart_file in enumerate(chart_files):
                        with cols[i % len(cols)]:
                            st.image(chart_file, use_container_width=True)
                    
                    # Generate insights
                    st.subheader("🧠 AI-Generated Insights")
                    insights = generate_insights(profile, column_types, openai_key)
                    st.write(insights)
                    
                    # Create narration
                    st.subheader("🎙️ Narrated Story")
                    script_file, audio_file = create_narrated_story(insights)
                    
                    if audio_file and os.path.exists(audio_file):
                        st.audio(audio_file)
                        
                        # Download script
                        with open(script_file, 'r', encoding='utf-8') as f:
                            st.download_button(
                                "📄 Download Script",
                                f.read(),
                                file_name="story_script.txt",
                                mime="text/plain"
                            )
                    else:
                        st.info("Audio generation requires pyttsx3. Story script created successfully.")
                        with open(script_file, 'r', encoding='utf-8') as f:
                            st.text_area("Generated Script:", f.read(), height=200)
                        
        except Exception as e:
            st.error(f"Error processing file: {str(e)}")
    
    # Footer
    st.markdown("---")
    st.markdown("Built by Shahoud using Streamlit, pandas, and open-source AI tools")

if __name__ == "__main__":
    main()