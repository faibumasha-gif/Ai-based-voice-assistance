import datetime
import os
import subprocess
import webbrowser
import speech_recognition as sr
import pyttsx3
import wikipedia
def speak(text):
  """Convert text to speech reliably across multiple turns."""
  print(f"Assistant: {text}")
  try:
    engine = pyttsx3.init()
    voices = engine.getProperty("voices")
    if len(voices) > 1:
      engine.setProperty("voice", voices[1].id)
    elif voices:
      engine.setProperty("voice", voices[0].id)
    engine.setProperty("rate", 175)
    engine.say(text)
    engine.runAndWait()
    engine.stop()
  except Exception as e:
    print(f"[TTS Warning: {e}]")


def wish_me():
  """Greet the user based on the time of day."""
  hour = datetime.datetime.now().hour
  if hour < 12:
    speak("Good morning! How can I assist you today?")
  elif 12 <= hour < 18:
    speak("Good afternoon! How can I assist you today?")
  else:
    speak("Good evening! How can I assist you today?")


def take_command():
  """Listen to microphone input and convert speech to text."""
  recognizer = sr.Recognizer()
  with sr.Microphone() as source:
    print("\n🎤 Listening for your command...")
    recognizer.adjust_for_ambient_noise(source, duration=0.8)
    try:
      audio = recognizer.listen(source, timeout=6, phrase_time_limit=6)
      print("Processing speech...")
      query = recognizer.recognize_google(audio, language="en-IN")
      print(f"You said: {query}")
      return query.lower()
    except sr.WaitTimeoutError:
      return ""
    except sr.UnknownValueError:
      speak("Sorry, I could not understand what you said. Please try again.")
      return ""
    except sr.RequestError:
      speak("Network error connecting to the speech recognition service.")
      return ""
    except Exception as e:
      print(f"Microphone error: {e}")
      return ""


def open_application(query):
  """Open common desktop applications or websites."""
  if "youtube" in query:
    speak("Opening YouTube...")
    webbrowser.open("https://www.youtube.com")
    return True
  elif "google" in query:
    speak("Opening Google...")
    webbrowser.open("https://www.google.com")
    return True
  elif "github" in query:
    speak("Opening GitHub...")
    webbrowser.open("https://github.com")
    return True
  elif "notepad" in query:
    speak("Opening Notepad...")
    try:
      os.startfile("notepad.exe")
    except AttributeError:
      subprocess.Popen(["open", "-a", "TextEdit"])
    return True
  elif "calculator" in query:
    speak("Opening Calculator...")
    try:
      os.startfile("calc.exe")
    except AttributeError:
      subprocess.Popen(["open", "-a", "Calculator"])
    return True
  return False


def main_assistant():
  wish_me()
  while True:
    query = take_command()

    if not query:
      continue

    # Exit commands
    if any(word in query for word in ["exit", "quit", "stop", "bye", "goodbye"]):
      speak("Goodbye! Have a great day ahead.")
      break

    # Greetings & small talk
    elif any(
        phrase in query
        for phrase in ["hello", "hi", "hey", "how are you", "what's up"]
    ):
      speak(
          "Hey there! I am doing great and ready to help. You can ask me for"
          " the time, open a website or app, or search Wikipedia."
      )

    # Current time
    elif "time" in query:
      current_time = datetime.datetime.now().strftime("%I:%M %p")
      speak(f"The current time is {current_time}.")

    # Open applications or websites
    elif "open" in query:
      if not open_application(query):
        site_name = query.replace("open", "").strip()
        if site_name:
          speak(f"Opening {site_name} on Google...")
          webbrowser.open(f"https://www.google.com/search?q={site_name}")
        else:
          speak("Please tell me which application or website you want to open.")

    # Wikipedia search
    elif "wikipedia" in query or "search" in query or "who is" in query or "what is" in query:
      search_topic = (
          query.replace("wikipedia", "")
          .replace("search for", "")
          .replace("search", "")
          .replace("who is", "")
          .replace("what is", "")
          .strip()
      )
      if not search_topic:
        speak("What topic would you like me to search on Wikipedia?")
        continue
      speak(f"Searching Wikipedia for {search_topic}...")
      try:
        summary = wikipedia.summary(search_topic, sentences=2)
        speak("According to Wikipedia:")
        speak(summary)
      except wikipedia.exceptions.DisambiguationError:
        speak(
            f"There are multiple topics for {search_topic}. Please be a bit"
            " more specific."
        )
      except wikipedia.exceptions.PageError:
        speak(
            f"Sorry, I could not find a Wikipedia page for {search_topic}."
        )
      except Exception:
        speak("Sorry, something went wrong while searching Wikipedia.")

    # Fallback response
    else:
      speak(
          "I heard your command, but I can currently help you check the time,"
          " open apps or websites, or look up topics on Wikipedia."
      )


if __name__ == "__main__":
  main_assistant()