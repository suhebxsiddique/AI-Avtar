# Gemini API Integration Setup Guide

This guide will help you set up the Gemini API integration for your AI Companion Video Call application.

## 🚀 Quick Start

### Step 1: Get Your Gemini API Key

1. **Visit Google AI Studio**
   - Go to [https://aistudio.google.com/](https://aistudio.google.com/)
   - Sign in with your Google account

2. **Create API Key**
   - Click "Get API key" button
   - Choose "Create API key in new project" or select existing project
   - Copy the generated API key (starts with `AIza...`)

3. **Set Usage Limits (Recommended)**
   - Go to [Google Cloud Console](https://console.cloud.google.com/)
   - Navigate to "APIs & Services" > "Quotas"
   - Set daily request limits to control costs

### Step 2: Configure Your Environment

1. **Create Environment File**
   ```bash
   cd backend
   cp env.example .env
   ```

2. **Add Your API Key**
   Open `backend/.env` and replace the placeholder:
   ```env
   GEMINI_API_KEY=your_actual_api_key_here
   ```

### Step 3: Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### Step 4: Start the Application

```bash
# Start backend
cd backend
python main.py

# Start frontend (in new terminal)
cd frontend
npm run dev
```

## 🎯 Features Added

### 1. **AI Chat Responses**
- Intelligent responses from Gemini AI
- Different personalities for each companion
- Context-aware conversations

### 2. **Video Call AI Integration**
- Real-time AI responses during video calls
- Personalized greetings when calls start
- Enhanced conversation flow

### 3. **Companion Personalities**
- **Alex**: Friendly, casual, and enthusiastic
- **Sarah**: Professional, helpful, and knowledgeable  
- **Marcus**: Tech-savvy, innovative, and analytical
- **Luna**: Creative, artistic, and imaginative
- **Dr. Chen**: Wise, thoughtful, and philosophical

## 🔧 API Endpoints

### Chat Endpoints
- `POST /api/chat/messages` - Send message and get AI response
- `GET /api/chat/messages/{room_id}` - Get chat history

### AI Endpoints
- `POST /api/ai/video-response` - Get AI response for video calls
- `GET /api/ai/greeting/{companion_id}` - Get personalized greeting

## 🎨 Frontend Features

### Chat Page (`/chat`)
- Dedicated chat interface
- Real-time AI responses
- Typing indicators
- Message history

### Video Call Integration
- AI responses during video calls
- Automatic greetings
- Enhanced chat panel

## 🛠️ Configuration Options

### Environment Variables
```env
# Required
GEMINI_API_KEY=your_gemini_api_key

# Optional
REDIS_URL=redis://localhost:6379
HOST=0.0.0.0
PORT=8000
```

### Customizing Personalities
Edit `backend/gemini_service.py` to modify companion personalities:

```python
self.companion_personalities = {
    "1": {
        "name": "Alex",
        "personality": "friendly, casual, and enthusiastic",
        "system_prompt": "Your custom prompt here..."
    }
}
```

## 🧪 Testing the Integration

### Test Script
Run the provided test script:
```bash
python test_gemini_ai.py
```

### Manual Testing
1. Start the application
2. Go to `/chat` page
3. Select a companion
4. Send messages and verify AI responses
5. Test video calls with AI integration

## 🔍 Troubleshooting

### Common Issues

1. **"GEMINI_API_KEY environment variable is required"**
   - Ensure `.env` file exists in backend directory
   - Check API key is correctly set
   - Restart the backend server

2. **"Error generating AI response"**
   - Verify API key is valid
   - Check internet connection
   - Review API quota limits

3. **Slow AI responses**
   - Normal for first request (cold start)
   - Consider implementing response caching
   - Check network latency

### Debug Mode
Enable debug logging by setting:
```env
DEBUG=true
```

## 💰 Cost Management

### Free Tier Limits
- 15 requests per minute
- 1 million tokens per day
- 32,000 tokens per request

### Monitoring Usage
1. Visit [Google AI Studio](https://aistudio.google.com/)
2. Check usage dashboard
3. Set up billing alerts

### Optimization Tips
- Keep responses concise
- Implement response caching
- Use appropriate model (gemini-pro vs gemini-pro-vision)

## 🔒 Security Best Practices

1. **Never commit API keys to version control**
2. **Use environment variables**
3. **Set up API key restrictions in Google Cloud Console**
4. **Monitor usage regularly**
5. **Implement rate limiting**

## 📚 Additional Resources

- [Gemini API Documentation](https://ai.google.dev/docs)
- [Google AI Studio](https://aistudio.google.com/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Next.js Documentation](https://nextjs.org/docs)

## 🆘 Support

If you encounter issues:
1. Check the troubleshooting section
2. Review error logs in the console
3. Verify API key and network connectivity
4. Test with the provided test script

---

**Happy coding! 🚀 Your AI companions are ready to chat!**
