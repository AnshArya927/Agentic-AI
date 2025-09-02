🌦 Weather Agentic AI

Weather Agentic AI is a Gemini-powered real-time weather alert and recommendation system. It fetches current weather data for Indian cities, generates human-readable reports with actionable advice, and saves the reports automatically. It also includes a simple Flask web interface for user interaction.

🔹 Features

Real-time weather retrieval using Open-Meteo API

AI-powered weather summarization and actionable recommendations using Google Gemini

Generates human-readable weather reports

Automatically saves reports to disk (e.g., new_delhi_weather_report.txt)

Simple Flask frontend for easy user interaction

Handles invalid cities and missing data gracefully

💻 Technologies Used

Python 3.11+

Flask for web interface

Requests for API calls

Google Generative AI (Gemini) for natural language summarization

python-dotenv for managing API keys

Regex for parsing AI-generated text

🚀 Setup & Installation

Clone the repository

cd weather-agentic-ai
Create a Conda environment (optional but recommended)
conda create -n weather_env python=3.11
conda activate weather_env


Install dependencies
pip install -r requirements.txt

If you don’t have a requirements.txt, install manually:
pip install flask requests python-dotenv google-generativeai


Add your Gemini API key
Create a .env file in the project root:

GEMINI_API_KEY=your-gemini-api-key

🏃 Running the Application
CLI Version
python weather_agent.py


Enter a city when prompted.

The AI generates a weather report and saves it as <city>_weather_report.txt.

Web Version (Flask Frontend)
python app.py


Open your browser at http://127.0.0.1:5000

Enter a city and view the AI-generated weather report on the web page.

📝 Project Structure
weather-agentic-ai/
│
├── weather_agent.py        # Main AI logic & report generation
├── app.py                  # Flask frontend
├── templates/
│   └── index.html          # HTML template for web interface
├── .env                    # Environment variables (API keys)
├── requirements.txt        # Python dependencies
└── README.md
