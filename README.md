# 📊 AutoNarrator - Data Storytelling from CSV

Transform your CSV data into compelling narrated stories in seconds using AI and voice synthesis.

## 🚀 Quick Start

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the application:**
   ```bash
   streamlit run app.py
   ```

3. **Upload CSV and generate story!**

## 🏗️ Architecture

- **data_handler.py** - CSV parsing and data profiling
- **visualizer.py** - Automatic chart generation
- **insight_generator.py** - AI-powered insight generation
- **narrator.py** - Text-to-speech conversion
- **app.py** - Streamlit web interface

## 🧰 Features

✅ **Automatic Data Analysis** - Instant profiling and type detection  
✅ **Smart Visualizations** - Charts based on data types  
✅ **AI Insights** - OpenAI GPT or local fallback  
✅ **Voice Narration** - Text-to-speech with pyttsx3  
✅ **Web Interface** - Easy-to-use Streamlit app  
✅ **Export Options** - Download scripts and audio  

## 🔧 Configuration

- **OpenAI API Key** (optional) - For enhanced insights
- **Voice Settings** - Adjust narration speed
- **Output Directory** - Customize file locations

## 🌐 Deployment

### Streamlit Cloud
1. Push to GitHub
2. Connect to Streamlit Cloud
3. Deploy automatically

### Hugging Face Spaces
1. Create new Space
2. Upload files
3. Set to Streamlit app type

## 💡 Usage Tips

- Use clean, well-structured CSV files
- Provide OpenAI key for better insights
- Adjust voice speed for optimal narration
- Check audio output before downloading

## 🔮 Future Enhancements

- Custom voice profiles
- Video output generation
- Multi-language support
- Real-time data feeds
- Advanced chart types