# Latency Testing - Quick Reference

## What Was Implemented

All three systems now automatically log timestamps to their consoles:

### 1. Edge Device (`live_with_api.py`)
**Prints to Terminal/Console:**
```
[LATENCY_DATA]
T1_AUDIO_CAPTURE=1732723456.123456
T2_INFERENCE_START=1732723456.150000
T3_INFERENCE_END=1732723456.185000
T4_ACCUMULATION_START=1732723456.185100
T5_CONFIRMATION=1732723458.523456
T6_API_SEND=1732723458.573456
```

### 2. Backend (`detections.py`)
**Prints to Terminal/Console:**
```
[LATENCY_DATA]
T8_BACKEND_RECEIVE=1732723458.623456
T9_BACKEND_PROCESS_END=1732723458.673456
BACKEND_PROCESSING_MS=50.0

[LATENCY_DATA]
T10_SSE_BROADCAST=1732723458.723456
```

### 3. Frontend (`live-map.tsx`)
**Prints to Browser Console (F12):**
```
[LATENCY_DATA]
T8_BACKEND_RECEIVE=1732723458.623456
T9_BACKEND_PROCESS_END=1732723458.673456
T10_SSE_BROADCAST=1732723458.723456
T11_FRONTEND_RECEIVE=1732723458.773456

[LATENCY_DATA]
T12_DASHBOARD_RENDER=1732723458.873456

[FRONTEND] ✅ Detection displayed on dashboard
  Frontend Render Time: 100.0ms
  SSE Delivery Time: 50.0ms
```

---

## Testing Workflow (10 Chainsaw Audio Files)

### Step 1: Start All Systems
```bash
# Terminal 1: Backend
cd backend/FastAPI-Backend-Capstone
uvicorn app.main:app --reload --host 0.0.0.0

# Terminal 2: Edge Device
cd edge-device
python3 live_with_api.py

# Terminal 3: Frontend
cd frontend/React-Vite-Frontend-Capstone
npm run dev

# Browser: Open http://localhost:5173 and open Console (F12)
```

### Step 2: Start Latency Analyzer
```bash
# Terminal 4: Analyzer
cd testing
python3 latency_analyzer.py
```

### Step 3: For Each Audio Test (Repeat 10 Times)

1. **Play chainsaw audio** on edge device
2. **Wait for confirmation** (look for `[LATENCY_DATA]` in edge terminal)
3. **Copy timestamps** from each console:

**From Edge Terminal (Terminal 2):**
```
T1_AUDIO_CAPTURE=1732723456.123456
T2_INFERENCE_START=1732723456.150000
T3_INFERENCE_END=1732723456.185000
T4_ACCUMULATION_START=1732723456.185100
T5_CONFIRMATION=1732723458.523456
T6_API_SEND=1732723458.573456
```

**From Backend Terminal (Terminal 1):**
```
T8_BACKEND_RECEIVE=1732723458.623456
T9_BACKEND_PROCESS_END=1732723458.673456
T10_SSE_BROADCAST=1732723458.723456
```

**From Browser Console:**
```
T11_FRONTEND_RECEIVE=1732723458.773456
T12_DASHBOARD_RENDER=1732723458.873456
```

4. **Enter in Analyzer** (Terminal 4):
   - Select option "1"
   - Paste each timestamp when prompted
   - Press Enter to calculate automatically or skip optional fields

### Step 4: View Results
After 10 tests, in analyzer:
- Select option "2" to view statistics
- Get mean, min, max, stdev for all components

---

## Example Flow

### Edge Device Console (Terminal 2):
```
[INFERENCE] 🚨 CHAINSAW | Conf: 0.8234 | Progress: [████████░░░] 2.1/2.5

[LATENCY_DATA]
T1_AUDIO_CAPTURE=1732723456.123456
T2_INFERENCE_START=1732723456.150000
T3_INFERENCE_END=1732723456.185000
T4_ACCUMULATION_START=1732723456.185100
T5_CONFIRMATION=1732723458.523456
T6_API_SEND=1732723458.573456

======================================================================
[DETECTION] ✅ CHAINSAW CONFIRMED - SENDING TO API
======================================================================
  Accumulated Energy: 2.75/2.5
  Avg Confidence: 0.7823 (Max: 0.8945, Min: 0.6102)
```

### Backend Console (Terminal 1):
```
[LATENCY_DATA]
T8_BACKEND_RECEIVE=1732723458.623456
T9_BACKEND_PROCESS_END=1732723458.673456
BACKEND_PROCESSING_MS=50.0

[BACKEND] ✅ Detection received from EDGE-001
  Confidence: 0.7823
  Backend Processing Time: 50.0ms

[LATENCY_DATA]
T10_SSE_BROADCAST=1732723458.723456
✅ Detection #42 broadcast complete
```

### Browser Console (F12):
```
[SSE DETECTION RECEIVED] 10:30:58:773
Detection ID: 42
Device ID: EDGE-001

[LATENCY_DATA]
T8_BACKEND_RECEIVE=1732723458.623456
T9_BACKEND_PROCESS_END=1732723458.673456
T10_SSE_BROADCAST=1732723458.723456
T11_FRONTEND_RECEIVE=1732723458.773456

[LATENCY_DATA]
T12_DASHBOARD_RENDER=1732723458.873456

[FRONTEND] ✅ Detection displayed on dashboard
  Frontend Render Time: 100.0ms
  SSE Delivery Time: 50.0ms
```

### Analyzer (Terminal 4):
```
======================================================================
TEST #1 - COLLECTING LATENCY DATA
======================================================================

[EDGE DEVICE TIMESTAMPS]
T1 Audio Capture: 1732723456.123456
T2 Inference Start: 1732723456.150000
...

======================================================================
TEST #1 - LATENCY SUMMARY
======================================================================
Inference:                35.0 ms
Accumulation:          2338.0 ms
Edge Total:            2400.0 ms
Network:                 50.0 ms
Backend Processing:      50.0 ms
SSE Delivery:            50.0 ms
Frontend Render:        100.0 ms
----------------------------------------------------------------------
TOTAL (with frontend):  2650.0 ms (2.65s)
======================================================================
```

---

## Quick Tips

### Edge Device Not Showing Timestamps?
- Make sure you're using the updated `live_with_api.py`
- Audio must trigger actual confirmation (2+ seconds of chainsaw sound)
- Look for `[DETECTION] ✅ CHAINSAW CONFIRMED` message

### Backend Not Showing Timestamps?
- Backend must be running with latest `detections.py`
- Check that edge device successfully sent API request
- Look for `[BACKEND] ✅ Detection received` message

### Frontend Not Showing Timestamps?
- Open browser console (F12 → Console tab)
- Make sure frontend is connected to backend SSE
- Look for `[SSE DETECTION RECEIVED]` messages

### Analyzer Prompts Too Many Fields?
- You can skip frontend timestamps (press Enter)
- Minimum needed: T1, T5, T6, T8, T9
- Analyzer will calculate what it can

---

## Files Modified

✅ **Edge Device**: `edge-device/live_with_api.py`
✅ **Backend**: `backend/FastAPI-Backend-Capstone/app/routers/detections.py`
✅ **Frontend**: `frontend/React-Vite-Frontend-Capstone/src/components/live-map.tsx`
✅ **Analyzer**: `testing/latency_analyzer.py`

---

## Success Criteria

After 10 tests, you should have:
- ✅ Mean total latency (audio → dashboard)
- ✅ Component breakdown (edge, network, backend, frontend)
- ✅ Min/max/stdev for each component
- ✅ Percentage contribution of each stage
- ✅ Data saved in `latency_measurements.json`

