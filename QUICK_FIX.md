# 🚀 QUICK START - AI Avatar Application

## Current Issue Fix

The "no companion found" error is caused by frontend-backend connection issues. Here's the fix:

### ✅ Solution 1: Use the Fixed Startup Script

**Double-click: `FIX_AND_START.bat`**

This will:
1. Stop any running servers
2. Install required dependencies  
3. Start backend on port 8001
4. Start frontend on port 3000
5. Auto-open browser after 10 seconds

### ✅ Solution 2: Manual Fix

#### Step 1: Verify Backend is Running
```powershell
# Open PowerShell and test:
Invoke-RestMethod -Uri "http://localhost:8001/api/companions"
```

**Expected output:** 3 companions (Suheb, Rohit, Arif)

If this fails:
```powershell
cd backend
python run_server.py
```

#### Step 2: Check Frontend Environment
```powershell
cd frontend
cat .env.local
```

**Should contain:**
```
NEXT_PUBLIC_API_URL=http://localhost:8001
```

If missing, create it:
```powershell
echo "NEXT_PUBLIC_API_URL=http://localhost:8001" > .env.local
```

#### Step 3: Restart Frontend
```powershell
# Stop frontend (Ctrl+C), then:
npm run dev
```

#### Step 4: Clear Browser Cache
- Open: http://localhost:3000
- Press: **Ctrl + Shift + R** (hard refresh)
- Or open DevTools (F12) → Network tab → Check "Disable cache"

### 🔍 Debugging

If still not working, check browser console (F12):

1. **Network Tab**: Look for `/api/companions` request
   - Status should be 200
   - Response should show 3 companions
   
2. **Console Tab**: Look for errors
   - CORS errors → Check backend CORS settings
   - 404 errors → Check API URL in .env.local
   - Connection refused → Backend not running

### 🎯 Expected Behavior

**Working State:**
- Backend: http://localhost:8001/api/companions → Returns JSON with 3 companions
- Frontend: http://localhost:3000 → Shows 3 companion cards
- Each card has: Name, Avatar, Description, Video Call & Chat buttons

### 📊 Verification Checklist

- [ ] Backend running on port 8001
- [ ] Frontend running on port 3000  
- [ ] .env.local contains correct API URL
- [ ] API test returns 3 companions
- [ ] Browser shows companion cards
- [ ] No CORS errors in console

### 🚨 Common Issues

**Issue:** "Failed to fetch"
- **Fix:** Check if backend is running: `http://localhost:8001/health`

**Issue:** CORS error
- **Fix:** Backend CORS is configured for "*" - restart backend server

**Issue:** "No companions available"
- **Fix:** Check browser console for actual error, verify API response

**Issue:** Blank page
- **Fix:** Hard refresh (Ctrl+Shift+R) or clear cache

### 💼 Production Deployment

Once working locally, see `PRODUCTION_DEPLOYMENT.md` for:
- Docker deployment
- Cloud deployment (AWS, Google Cloud, Azure)
- Railway/Vercel deployment (easiest)
- Security configuration
- Environment variable management
- Monitoring and scaling

### 🔄 Quick Restart

```powershell
# Stop all
taskkill /F /IM node.exe
taskkill /F /IM python.exe

# Start backend
cd backend
start python run_server.py

# Wait 5 seconds...

# Start frontend
cd frontend
start npm run dev
```

### 📞 Support

If issues persist:
1. Check logs in backend terminal
2. Check Network tab in browser DevTools
3. Verify both servers are running
4. Test API directly: http://localhost:8001/docs

---

**The application is production-ready once this connection issue is resolved!**

All production features are implemented:
- ✅ Error handling & logging
- ✅ Rate limiting
- ✅ CORS configuration
- ✅ Health checks
- ✅ Docker support
- ✅ Environment management
- ✅ API documentation
- ✅ Security headers
