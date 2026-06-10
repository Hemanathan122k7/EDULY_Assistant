# Eduly - College Guidance AI Assistant

## 🎓 About
Eduly is an AI-powered college guidance assistant that helps students make informed decisions about higher education. It provides personalized college recommendations, admission guidance, and career planning support.

## 🚀 Features
- AI-powered college recommendations
- Personalized admission guidance
- Career planning support
- Interactive chat interface
- Session management and conversation history
- Export functionality for chat history
- Profile tracking for better recommendations

## 📋 Requirements
- Python 3.7+
- Flask
- Modern web browser

## 🛠️ Installation

1. **Extract the project files** to your desired location

2. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables:**
   - The `.env` file contains necessary configuration
   - OpenRouter API key is pre-configured for testing

## 🚀 Running the Application

### Method 1: Using the Batch File (Windows)
1. Double-click `start_server.bat`
2. The server will start automatically
3. Your browser should open to the application

### Method 2: Manual Start
1. Open terminal/command prompt
2. Navigate to the project directory
3. Run: `python backend/app.py`
4. Open your browser to: `http://127.0.0.1:5000`

## 🌐 Access URLs
- **Primary**: http://127.0.0.1:5000
- **Alternative**: http://localhost:5000
- **Test Page**: Open `test.html` in browser to check connectivity

## 📁 Project Structure
```
eduly/
├── backend/
│   └── app.py              # Flask backend server
├── frontend/
│   └── index.html          # React frontend interface
├── requirements.txt        # Python dependencies
├── .env                   # Environment configuration
├── start_server.bat       # Easy server startup (Windows)
├── test.html             # Connection test page
└── README.md             # This file
```

## 🔧 Configuration
- **Port**: 5000 (configurable in .env)
- **Debug Mode**: Enabled by default
- **API Model**: Uses xAI Grok (free tier)

## 💡 Usage
1. Start the server using one of the methods above
2. Open the application in your browser
3. Begin chatting with Eduly about your college needs
4. Ask questions about:
   - College recommendations
   - Admission requirements
   - Scholarship opportunities
   - Career planning
   - Entrance exam preparation

## 🔄 Troubleshooting
- If port 5000 is busy, the server will try port 3000 automatically
- Use `test.html` to check server connectivity
- Ensure Python and all dependencies are installed
- Check that no other applications are using the same port

## 🆘 Support
For issues or questions:
1. Check the console/terminal for error messages
2. Ensure all dependencies are installed correctly
3. Verify the server is running on the correct port

## 📝 Notes
- This is a development server - not for production use
- The AI model used is xAI Grok (free tier)
- Conversation history is stored in browser sessions
- Export feature saves conversations as JSON files

---
**Eduly** - Your Personal College Admission Assistant 🎓