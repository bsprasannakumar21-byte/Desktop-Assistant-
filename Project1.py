import os
import sys
import time
import datetime
import webbrowser
import subprocess
import random
import threading
import json

# Try to import modules with error handling
try:
    import pyttsx3
except ImportError:
    print("❌ pyttsx3 not installed. Install with: pip install pyttsx3")
    pyttsx3 = None

try:
    import speech_recognition as sr
except ImportError:
    print("❌ SpeechRecognition not installed. Install with: pip install SpeechRecognition")
    sr = None

try:
    import pywhatkit
except ImportError:
    print("❌ pywhatkit not installed. Install with: pip install pywhatkit")
    pywhatkit = None

try:
    import pyautogui
except ImportError:
    print("❌ pyautogui not installed. Install with: pip install pyautogui")
    pyautogui = None

try:
    import requests
except ImportError:
    print("❌ requests not installed. Install with: pip install requests")
    requests = None

try:
    import wikipedia
except ImportError:
    print("❌ wikipedia not installed. Install with: pip install wikipedia")
    wikipedia = None

# Try to import optional modules
try:
    from plyer import notification
except ImportError:
    print("⚠️ plyer not installed (optional). Install with: pip install plyer")
    notification = None

try:
    from bs4 import BeautifulSoup
except ImportError:
    print("⚠️ BeautifulSoup not installed (optional). Install with: pip install beautifulsoup4")
    BeautifulSoup = None


# ==========================================
# CONFIGURATION SECTION
# ==========================================

class Config:
    """Configuration settings for the Assistant"""

    # Voice settings
    VOICE_RATE = 150
    VOICE_VOLUME = 1.0

    # API Keys (Replace with your actual keys)
    WEATHER_API_KEY = "your_openweather_api_key"  # Get from openweathermap.org
    NEWS_API_KEY = "your_news_api_key"  # Get from newsapi.org

    # System paths (Windows)
    SYSTEM_APPS = {
        'notepad': 'notepad.exe',
        'calculator': 'calc.exe',
        'paint': 'mspaint.exe',
        'cmd': 'cmd.exe',
        'explorer': 'explorer.exe',
        'task manager': 'taskmgr.exe'
    }


# ==========================================
# VOICE HANDLER
# ==========================================

class VoiceHandler:
    """Handles voice input and output"""

    def __init__(self):
        """Initialize voice handler"""
        self.engine = None
        self.recognizer = None
        self.microphone = None

        # Initialize TTS if available
        if pyttsx3:
            try:
                self.engine = pyttsx3.init()
                self.engine.setProperty('rate', Config.VOICE_RATE)
                self.engine.setProperty('volume', Config.VOICE_VOLUME)
                print("✅ Text-to-speech initialized")
            except Exception as e:
                print(f"⚠️ TTS initialization error: {e}")
        else:
            print("⚠️ Text-to-speech not available")

        # Initialize speech recognition if available
        if sr:
            try:
                self.recognizer = sr.Recognizer()
                self.microphone = sr.Microphone()
                self.recognizer.energy_threshold = 3000
                self.recognizer.dynamic_energy_threshold = True
                self.recognizer.pause_threshold = 0.8
                print("✅ Speech recognition initialized")
            except Exception as e:
                print(f"⚠️ Speech recognition error: {e}")
        else:
            print("⚠️ Speech recognition not available")

        self.command_history = []

    def speak(self, text, async_mode=False):
        """
        Convert text to speech

        Args:
            text: Text to speak
            async_mode: If True, speak in background
        """
        try:
            print(f"🤖 Assistant: {text}")

            if self.engine:
                if async_mode:
                    threading.Thread(target=self._speak_sync, args=(text,)).start()
                else:
                    self._speak_sync(text)
            else:
                print(f"🔊 (Voice disabled) {text}")

        except Exception as e:
            print(f"❌ Speech error: {e}")

    def _speak_sync(self, text):
        """Synchronous speech output"""
        if self.engine:
            self.engine.say(text)
            self.engine.runAndWait()

    def listen(self, timeout=5, phrase_time_limit=8):
        """
        Listen for voice input

        Returns:
            Recognized text or None if failed
        """
        if not self.recognizer or not self.microphone:
            print("⚠️ Speech recognition not available")
            return None

        try:
            print("🎤 Listening...")
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
                audio = self.recognizer.listen(
                    source,
                    timeout=timeout,
                    phrase_time_limit=phrase_time_limit
                )

            print("🔄 Processing speech...")
            text = self.recognizer.recognize_google(audio, language='en-US')
            text = text.lower()

            self.command_history.append({
                'text': text,
                'timestamp': datetime.datetime.now().isoformat()
            })

            print(f"🎤 You said: {text}")
            return text

        except sr.WaitTimeoutError:
            print("⏱️ No speech detected (timeout)")
            return None
        except sr.UnknownValueError:
            print("❌ Could not understand audio")
            return None
        except sr.RequestError as e:
            print(f"❌ Speech recognition service error: {e}")
            return None
        except Exception as e:
            print(f"❌ Unexpected listening error: {e}")
            return None


# ==========================================
# DESKTOP ASSISTANT (MAIN CLASS)
# ==========================================

class DesktopAssistant:
    """Main Desktop Assistant class"""

    def __init__(self):
        """Initialize the Desktop Assistant"""
        print("🚀 Initializing Desktop Assistant (Jarvis)...")

        self.voice = VoiceHandler()
        self.is_running = True
        self.user_name = "User"

        # Startup greeting
        self.startup_greeting()

    def startup_greeting(self):
        """Startup greeting with time-based greeting"""
        current_hour = datetime.datetime.now().hour
        greeting = "Good Morning! " if current_hour < 12 else "Good Afternoon! " if current_hour < 17 else "Good Evening! "

        greeting += "I am Jarvis, your desktop assistant. How can I help you today?"
        self.voice.speak(greeting)

    def process_command(self, command_text):
        """Process and execute user commands"""
        if not command_text:
            return

        # Exit commands
        if any(word in command_text for word in ['exit', 'quit', 'goodbye', 'bye', 'sleep']):
            self.shutdown()
            return

        # Name commands
        if 'my name is' in command_text:
            name = command_text.split('my name is')[-1].strip()
            self.user_name = name
            self.voice.speak(f"Nice to meet you, {name}!")
            return

        # Greeting commands
        if any(greet in command_text for greet in ['hello', 'hi', 'hey']):
            self.voice.speak(f"Hello {self.user_name}! How can I help?")
            return

        # Time and Date
        if 'time' in command_text:
            self.get_time()
            return

        if 'date' in command_text:
            self.get_date()
            return

        # Open applications
        if 'open' in command_text:
            self.open_application(command_text)
            return

        # Web search
        if 'search' in command_text:
            self.search_web(command_text)
            return

        # YouTube
        if 'play' in command_text and ('youtube' in command_text or 'song' in command_text):
            self.play_youtube(command_text)
            return

        # Weather
        if 'weather' in command_text:
            self.get_weather(command_text)
            return

        # News
        if 'news' in command_text:
            self.get_news()
            return

        # Wikipedia
        if 'wikipedia' in command_text:
            self.search_wikipedia(command_text)
            return

        # Calculator
        if 'calculate' in command_text or 'math' in command_text:
            self.calculate(command_text)
            return

        # Help
        if 'help' in command_text or 'what can you do' in command_text:
            self.show_help()
            return

        # Default response
        self.voice.speak(f"I didn't understand that, {self.user_name}. Say 'help' to see what I can do.")

    def show_help(self):
        """Show help information"""
        help_text = """
        I can help you with:
        1. Opening apps: "open notepad"
        2. Web search: "search for cats"
        3. YouTube: "play songs"
        4. Weather: "weather in London"
        5. News: "get news"
        6. Time: "what time is it?"
        7. Date: "today's date"
        8. Wikipedia: "wikipedia Python"
        9. Calculations: "calculate 5*10"
        10. Exit: "goodbye"
        """
        self.voice.speak(help_text)

    def shutdown(self):
        """Shut down the assistant"""
        self.voice.speak(f"Goodbye {self.user_name}! Have a great day!")
        self.is_running = False
        sys.exit(0)

    def open_application(self, command_text):
        """Open applications"""
        app_name = command_text.replace('open', '').strip()

        if app_name in Config.SYSTEM_APPS:
            try:
                subprocess.Popen(Config.SYSTEM_APPS[app_name])
                self.voice.speak(f"Opening {app_name}")
            except Exception as e:
                self.voice.speak(f"Sorry, couldn't open {app_name}")
        else:
            self.voice.speak(f"I don't know how to open {app_name}")

    def search_web(self, command_text):
        """Search the web"""
        query = command_text.replace('search', '').replace('google', '').replace('for', '').strip()
        if query:
            webbrowser.open(f"https://www.google.com/search?q={query}")
            self.voice.speak(f"Searching for {query} on Google")
        else:
            self.voice.speak("What would you like to search for?")

    def play_youtube(self, command_text):
        """Play YouTube videos"""
        if not pywhatkit:
            self.voice.speak("YouTube feature is not available. Please install pywhatkit.")
            return

        query = command_text.replace('play', '').replace('youtube', '').replace('song', '').strip()
        if query:
            try:
                pywhatkit.playonyt(query)
                self.voice.speak(f"Playing {query} on YouTube")
            except Exception as e:
                self.voice.speak(f"Couldn't play {query} on YouTube")
        else:
            self.voice.speak("What would you like to play?")

    def get_weather(self, command_text):
        """Get weather information"""
        if not requests:
            self.voice.speak("Weather feature is not available. Please install requests.")
            return

        city = command_text.replace('weather', '').replace('in', '').strip()
        if not city:
            city = "London"

        if Config.WEATHER_API_KEY == "your_openweather_api_key":
            self.voice.speak(f"Please configure your Weather API key first.")
            return

        try:
            url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={Config.WEATHER_API_KEY}&units=metric"
            response = requests.get(url, timeout=10)

            if response.status_code == 200:
                data = response.json()
                temp = data['main']['temp']
                desc = data['weather'][0]['description']
                humidity = data['main']['humidity']

                weather_text = f"Weather in {city}: {temp}°C, {desc}. Humidity: {humidity}%"
                self.voice.speak(weather_text)
            else:
                self.voice.speak(f"Couldn't find weather for {city}")

        except Exception as e:
            self.voice.speak(f"Couldn't get weather information: {e}")

    def get_news(self):
        """Get news headlines"""
        if not requests:
            self.voice.speak("News feature is not available. Please install requests.")
            return

        if Config.NEWS_API_KEY == "your_news_api_key":
            self.voice.speak("Please configure your News API key first.")
            return

        try:
            url = f"https://newsapi.org/v2/top-headlines?country=us&apiKey={Config.NEWS_API_KEY}&pageSize=5"
            response = requests.get(url, timeout=10)

            if response.status_code == 200:
                data = response.json()
                articles = data.get('articles', [])

                if articles:
                    news_text = "Here are the top news headlines:\n"
                    for i, article in enumerate(articles[:3], 1):
                        title = article.get('title', 'No title')
                        news_text += f"{i}. {title}\n"
                    self.voice.speak(news_text)
                else:
                    self.voice.speak("No news available right now.")
            else:
                self.voice.speak("Couldn't fetch the news.")

        except Exception as e:
            self.voice.speak(f"Couldn't get news: {e}")

    def search_wikipedia(self, command_text):
        """Search Wikipedia"""
        if not wikipedia:
            self.voice.speak("Wikipedia feature is not available. Please install wikipedia.")
            return

        query = command_text.replace('wikipedia', '').strip()
        if query:
            try:
                summary = wikipedia.summary(query, sentences=2)
                self.voice.speak(summary)
            except Exception as e:
                self.voice.speak(f"Couldn't find information about {query}")
        else:
            self.voice.speak("What would you like to search on Wikipedia?")

    def calculate(self, command_text):
        """Perform calculations"""
        expression = command_text.replace('calculate', '').replace('math', '').replace('solve', '').strip()

        # Clean the expression
        import re
        expression = re.sub(r'[^0-9+\-*/(). ]', '', expression)

        try:
            result = eval(expression)
            self.voice.speak(f"The answer is {result}")
        except:
            self.voice.speak("I couldn't calculate that. Please make sure it's a valid expression.")

    def get_time(self):
        """Get current time"""
        current_time = datetime.datetime.now().strftime("%I:%M %p")
        self.voice.speak(f"The current time is {current_time}")

    def get_date(self):
        """Get current date"""
        current_date = datetime.datetime.now().strftime("%B %d, %Y")
        self.voice.speak(f"Today is {current_date}")

    def run(self):
        """Main loop for the assistant"""
        self.voice.speak(f"Hello {self.user_name}! I'm ready. Say 'help' to see what I can do.")

        while self.is_running:
            try:
                command = self.voice.listen(timeout=5)
                if command:
                    self.process_command(command)
            except KeyboardInterrupt:
                self.shutdown()
            except Exception as e:
                print(f"❌ Error in main loop: {e}")
                time.sleep(1)


# ==========================================
# MAIN ENTRY POINT
# ==========================================

def check_dependencies():
    """Check if required modules are installed"""
    required = ['pyttsx3', 'SpeechRecognition']
    missing = []

    for module in required:
        try:
            __import__(module)
        except ImportError:
            missing.append(module)

    if missing:
        print("\n⚠️ Missing required modules. Please install:")
        print(f"pip install {' '.join(missing)}")
        print("\nOptional modules:")
        print("pip install requests pywhatkit pyautogui wikipedia")
        return False

    return True


def main():
    """Main function to start the Desktop Assistant"""
    print("=" * 50)
    print("    DESKTOP ASSISTANT (JARVIS) 🚀")
    print("=" * 50)

    if not check_dependencies():
        print("\n❌ Please install missing dependencies and try again.")
        input("\nPress Enter to exit...")
        return

    try:
        # Create data directory if needed
        os.makedirs("data", exist_ok=True)

        # Start the assistant
        assistant = DesktopAssistant()
        assistant.run()

    except KeyboardInterrupt:
        print("\n👋 Assistant stopped by user")
    except Exception as e:
        print(f"❌ Error starting assistant: {e}")
        input("\nPress Enter to exit...")


if __name__ == "__main__":
    main()