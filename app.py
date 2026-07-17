!pip install -q google-genai gradio SpeechRecognition gTTS
import gradio as gr
from google import genai
import speech_recognition as sr
from gtts import gTTS
import tempfile

# Gemini Client
client = genai.Client(api_key="YOUR_GEMINI_API_KEY")


# Speech to Text
def speech_to_text(audio_path):
    recognizer = sr.Recognizer()

    try:
        with sr.AudioFile(audio_path) as source:
            audio_data = recognizer.record(source)

        text = recognizer.recognize_google(audio_data)
        return text

    except sr.UnknownValueError:
        return "Sorry, I could not understand your voice."

    except Exception as e:
        return f"Speech Recognition Error: {e}"


# Ask Gemini
def ask_gemini(text):

    if text.strip() == "":
        return "Please speak something."

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=text
        )

        return response.text

    except Exception as e:
        return f"Gemini Error: {e}"


# Text to Speech
def text_to_speech(text):

    try:
        tts = gTTS(text=text, lang="en")

        temp_audio = tempfile.NamedTemporaryFile(
            delete=False,
            suffix=".mp3"
        )

        tts.save(temp_audio.name)

        return temp_audio.name

    except Exception as e:
        print(e)
        return None


# Main Function
def voice_assistant(audio):

    if audio is None:
        return "No audio received.", "", None

    user_text = speech_to_text(audio)

    ai_reply = ask_gemini(user_text)

    voice = text_to_speech(ai_reply)

    return user_text, ai_reply, voice


# Gradio UI
demo = gr.Interface(
    fn=voice_assistant,

    inputs=gr.Audio(
        type="filepath",
        label="🎤 Speak Here"
    ),

    outputs=[
        gr.Textbox(label="🗣 You Said"),
        gr.Textbox(label="🤖 Gemini Response"),
        gr.Audio(label="🔊 AI Voice")
    ],

    title="🎙 AI Voice Assistant",
    description="Speak to Gemini AI and receive both text and spoken responses.",

    theme=gr.themes.Soft()
)

demo.launch(debug=True, share=True)
