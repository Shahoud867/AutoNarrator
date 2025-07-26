import pyttsx3
import os
from typing import Optional

def create_script(insights: str) -> str:
    """Format insights into narration script"""
    script = f"""
Welcome to your data story.

{insights}

This concludes your automated data analysis. Thank you for using AutoNarrator.
"""
    return script.strip()

def speak_text(text: str, output_file: str = "narration.wav", 
               voice_rate: int = 150, voice_id: int = 0) -> str:
    """Convert text to speech and save as audio file"""
    try:
        engine = pyttsx3.init()
        
        # Configure voice settings
        voices = engine.getProperty('voices')
        if voices and len(voices) > voice_id:
            engine.setProperty('voice', voices[voice_id].id)
        
        engine.setProperty('rate', voice_rate)
        engine.setProperty('volume', 0.9)
        
        # Save to file
        engine.save_to_file(text, output_file)
        engine.runAndWait()
        
        return output_file
    except Exception as e:
        print(f"TTS Error: {e}")
        return None

def create_narrated_story(insights: str, output_dir: str = "output") -> tuple:
    """Create complete narrated story"""
    os.makedirs(output_dir, exist_ok=True)
    
    script = create_script(insights)
    
    # Save script
    script_file = os.path.join(output_dir, "story_script.txt")
    with open(script_file, 'w', encoding='utf-8') as f:
        f.write(script)
    
    # Generate audio
    audio_file = os.path.join(output_dir, "narration.wav")
    audio_path = speak_text(script, audio_file)
    
    return script_file, audio_path