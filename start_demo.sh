#!/bin/bash

echo "Starting AI Companion Video Call Demo..."
echo

# Start Redis in background
echo "Starting Redis server..."
redis-server &
REDIS_PID=$!

# Wait for Redis to start
sleep 3

# Start Backend
echo "Starting Backend Server..."
cd backend
python start.py &
BACKEND_PID=$!

# Wait for backend to start
sleep 5

# Start Frontend
echo "Starting Frontend Server..."
cd ../frontend
npm run dev &
FRONTEND_PID=$!

echo
echo "Demo is starting up..."
echo "Backend: http://localhost:8000"
echo "Frontend: http://localhost:3000"
echo "API Docs: http://localhost:8000/docs"
echo
echo "Press Ctrl+C to stop all services"

# Function to cleanup on exit
cleanup() {
    echo "Stopping services..."
    kill $FRONTEND_PID 2>/dev/null
    kill $BACKEND_PID 2>/dev/null
    kill $REDIS_PID 2>/dev/null
    exit
}

# Trap Ctrl+C
trap cleanup INT

# Wait for user to stop
wait


