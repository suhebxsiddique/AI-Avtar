# 🚀 How to Run the AI Avatar Application

## Quick Start (3 Easy Steps)

### Step 1: Start Backend Server
Open a **NEW** PowerShell/Terminal window and run:
```powershell
cd "c:\Users\Suheb\Desktop\New folder\backend"
.\venv\Scripts\Activate.ps1
python run_server.py
```

**Keep this window open!** You should see:
```
AI Avatar Backend Server
Companions: Suheb, Rohit, Arif
Gemini AI: Enabled ✓
Server: http://127.0.0.1:8001
```

### Step 2: Start Frontend
Open **ANOTHER NEW** PowerShell/Terminal window and run:
```powershell
cd "c:\Users\Suheb\Desktop\New folder\frontend"
npm run dev
```

**Keep this window open too!** You should see:
```
▲ Next.js 14.0.3
- Local:        http://localhost:3000
✓ Ready
```

### Step 3: Open in Browser
Open your browser and go to:
```
http://localhost:3000
```

You should see three AI companions:
- **Suheb** - Friendly tech enthusiast
- **Rohit** - Professional AI assistant  
- **Arif** - Tech-savvy innovator

---

## Features You Can Try

### 1. Chat Mode
1. Click the **"Chat"** button under any companion
2. Type a message
3. Get AI responses powered by Gemini
4. Toggle voice on/off with the speaker icon

### 2. Video Call Mode
1. Click the **"Video Call"** button
2. Allow camera/microphone access
3. Chat with AI during the video call
4. Use controls to mute/toggle camera

---

## Troubleshooting

### Backend won't start?
```powershell
# Make sure you're in the backend folder
cd "c:\Users\Suheb\Desktop\New folder\backend"

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Run the server
python run_server.py
```

### Frontend won't start?
```powershell
# Make sure you're in the frontend folder
cd "c:\Users\Suheb\Desktop\New folder\frontend"

# Install dependencies if needed
npm install

# Start the server
npm run dev
```

### Port already in use?
If you see "port already in use" error:

**For Backend (port 8001):**
```powershell
# Find and kill the process
Get-Process -Name python | Stop-Process -Force

# Then start again
python run_server.py
```

**For Frontend (port 3000):**
```powershell
# Find and kill the process
Get-Process -Name node | Stop-Process -Force

# Then start again
npm run dev
```

### Can't see Suheb, Rohit, Arif?
1. Make sure backend is running on port 8001
2. Check browser console for errors (F12)
3. Refresh the page (Ctrl+F5)

### Gemini AI not responding?
1. Check backend terminal for errors
2. Verify API key is set in `backend/.env`
3. Make sure you have internet connection

---

## File Structure

```
New folder/
├── backend/
│   ├── run_server.py       ← Start this first
│   ├── main.py             ← Main API code
│   ├── gemini_service.py   ← AI integration
│   └── .env                ← API key here
│
└── frontend/
    ├── package.json
    ├── app/
    │   ├── page.tsx        ← Home page (companion selection)
    │   ├── chat/           ← Chat interface
    │   └── call/           ← Video call interface
    └── .env.local          ← API URL configuration
```

---

## URLs to Remember

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8001
- **API Documentation**: http://localhost:8001/docs
- **API Test**: http://localhost:8001/api/companions

---

## Stopping the Application

1. In the **backend** terminal window: Press `Ctrl+C`
2. In the **frontend** terminal window: Press `Ctrl+C`

---

## Need Help?

1. Check both terminal windows for error messages
2. Make sure both servers are running
3. Try refreshing the browser
4. Restart both servers if needed

---

## What's Working ✓

✅ Three AI Companions (Suheb, Rohit, Arif)
✅ Google Gemini AI Integration  
✅ Live Chat with AI responses
✅ Voice Responses (Text-to-Speech)
✅ Video Call Support
✅ Real-time WebRTC
✅ Context-aware conversations

**Enjoy chatting with your AI companions!** 🎉
