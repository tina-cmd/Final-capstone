# End-to-End Latency Measurement Methodology

## Overview

This document describes the methods used to determine end-to-end latency in the Chainsaw Detection System, measuring the time from when chainsaw audio **first starts** to when the detection **appears on the map**.

---

## System Architecture

```
┌─────────────────┐      HTTP POST      ┌──────────────┐      SSE Stream      ┌──────────────┐
│  Edge Device    │ ──────────────────> │   Backend    │ ──────────────────> │   Frontend   │
│ (Raspberry Pi)  │                     │  (FastAPI)   │                     │    (React)   │
└─────────────────┘                     └──────────────┘                     └──────────────┘
```

---

## Latency Components Measured

### 1. **Edge Device Latencies** (Raspberry Pi 4)

#### A. Single Inference Time
**What it measures:** Time for TensorFlow Lite model to process one 1-second audio chunk.

**How it's calculated:**
```python
inference_ms = (t3_inference_end - t2_inference_start) * 1000

Where:
- t2_inference_start = timestamp before interpreter.invoke()
- t3_inference_end = timestamp after interpreter.invoke()
```

**Expected value:** 25-40ms  
**Significance:** Shows model inference performance on edge hardware.

---

#### B. Accumulation Time
**What it measures:** Time from **when energy first becomes non-zero** (chainsaw audio starts) to **confirmation threshold reached**.

**How it's calculated:**
```python
accumulation_ms = (t5_confirmation - t4_accumulation_start) * 1000

Where:
- t4_accumulation_start = timestamp when first confidence > 0.5 (energy becomes non-zero)
- t5_confirmation = timestamp when accumulated energy >= 1.0 threshold
```

**Important details:**
- `t4_accumulation_start` is set when **energy first becomes non-zero** (confidence > 0.5 baseline)
- This represents when chainsaw audio **actually starts being detected**
- Accumulation continues over a 2-second sliding window
- Typically requires 5-6 inferences at 0.5s hop rate
- Reset to `None` when:
  - Energy drops back to 0.0 (chainsaw sound fades before confirmation)
  - History becomes empty (sliding window cleanup)
  - Detection is confirmed and reset() is called

**Expected value:** 2500-3500ms (typically ~3 seconds for 6 inferences at 0.5s hop)  
**Significance:** This is the **true detection latency** - time from when chainsaw audio starts to confirmation.

---

#### C. Edge Total Time
**What it measures:** Complete edge device processing time.

**How it's calculated:**
```python
edge_total_ms = accumulation_ms

# Because accumulation already includes:
# - Multiple inferences (5-6 frames × 30ms each)
# - Time between inferences (0.5s hop rate)
# - Complete detection confirmation process
```

**Expected value:** 2500-3500ms  
**Significance:** Total time edge device takes from when chainsaw audio starts to sending API request.

---

### 2. **Backend Latencies** (FastAPI Server)

#### Backend Processing Time
**What it measures:** Time from receiving detection POST request to broadcasting SSE event.

**How it's calculated:**
```python
backend_processing_ms = (t_broadcast - t_receive) * 1000

Where:
- t_receive = timestamp when POST request handler starts
- t_broadcast = timestamp when SSE event is queued for broadcast
```

**Processing includes:**
1. Request validation
2. GPS coordinate validation
3. Database insertion (PostgreSQL)
4. Detection response creation
5. SSE event queuing

**Expected value:** 100-500ms  
**Significance:** Shows backend processing efficiency.

---

### 3. **Network + Frontend Latencies**

#### A. Backend to Display Time
**What it measures:** Time from backend SSE broadcast to map marker appearing.

**How it's calculated:**
```python
backend_to_display_ms = (frontend_receive_time - backend_broadcast_time) * 1000 + frontend_render_ms

Where:
- backend_broadcast_time = timestamp when backend sends SSE (from detection data)
- frontend_receive_time = (performance.now() + performance.timeOrigin) / 1000
- frontend_render_ms = time to update React state and render marker
```

**Includes:**
1. SSE network transmission (backend → frontend)
2. React state update
3. Leaflet map marker rendering

**Expected value:** 200-600ms  
**Significance:** Shows responsiveness of web interface.

---

#### B. Frontend Render Time (Subset)
**What it measures:** Time to update map UI after receiving SSE event.

**How it's calculated:**
```python
frontend_render_ms = t_display_complete - t_frontend_receive

Where:
- t_frontend_receive = performance.now() when SSE onmessage fires
- t_display_complete = performance.now() after detection added to state
```

**Expected value:** 50-200ms  
**Significance:** Shows React + Leaflet rendering performance.

---

## Total End-to-End Latency

### Formula
```python
total_e2e_ms = edge_total_ms + backend_processing_ms + backend_to_display_ms
```

### Breakdown
```
Total E2E = Edge Processing + Backend Processing + Network (Backend→Frontend) + Frontend Render

Where:
- Edge Processing = Accumulation (first detection → confirmation) = edge_total_ms
- Backend Processing = Receive → DB → SSE queue = backend_processing_ms
- Network (Backend→Frontend) = SSE transmission time (included in backend_to_display_ms)
- Frontend Render = React state update + map marker rendering = frontend_render_ms
- backend_to_display_ms = Network (Backend→Frontend) + Frontend Render
```

### Component Flow
```
┌──────────────┐
│ Edge Device  │  edge_total_ms (2500-3500ms)
│ Processing   │  • Audio starts (energy > 0)
└──────┬───────┘  • Accumulation builds (5-6 inferences)
       │          • Confirmation threshold reached
       ↓
   [Network: Edge → Backend via HTTP POST]
       ↓
┌──────────────┐
│   Backend    │  backend_processing_ms (100-500ms)
│  Processing  │  • Validate request
└──────┬───────┘  • Save to database
       │          • Queue SSE broadcast
       ↓
   [Network: Backend → Frontend via SSE]
       ↓
┌──────────────┐
│  Frontend    │  backend_to_display_ms (200-600ms)
│   Display    │  • Receive SSE event (network time)
└──────────────┘  • Update React state
                  • Render map marker (frontend_render_ms)
```

### Expected Total
**2800-4600ms (2.8-4.6 seconds)**

From when chainsaw audio **first starts** (energy > 0) to when detection **appears on map**.

---

## Measurement Method

### Data Collection Process

1. **Play Chainsaw Audio** on edge device
2. **Observe Console Logs** from all three components
3. **Record Latency Data** printed by each component:

```
[LATENCY_DATA - EDGE DEVICE]
INFERENCE_MS=34.50
ACCUMULATION_MS=2485.20
EDGE_TOTAL_MS=2485.20

[LATENCY_DATA - BACKEND]
BACKEND_PROCESSING_MS=287.45

[LATENCY_DATA - FRONTEND]
FRONTEND_RENDER_MS=156.30
BACKEND_TO_DISPLAY_MS=445.80
```

4. **Enter Values** into `latency_analyzer.py`
5. **Repeat** for 10 test samples
6. **Generate Statistics** (mean, median, std dev, min, max)

---

## Why Duration-Based Measurement?

### Challenge: Distributed System Clock Synchronization

The system spans **three different machines**:
- Edge Device (Raspberry Pi)
- Backend Server (Cloud/Local)
- Frontend (User's Browser)

**Problem:** Each has independent system clocks with different:
- Time zones
- Clock drift
- Millisecond precision

**Solution:** Use **duration measurements** instead of absolute timestamps:
- Each component measures its **own processing time** using local clock
- No cross-system timestamp comparison needed
- Durations are summed to get total latency
- Only exception: Backend sends broadcast timestamp to frontend (same as SSE transmission)

---

## Accuracy Considerations

### What We Measure Accurately:
✅ **Single inference time** (30ms resolution)  
✅ **Backend processing** (database operations)  
✅ **Frontend rendering** (React/Leaflet updates)  
✅ **Accumulation duration** (from first detection to confirmation)

### What Has Inherent Variability:
⚠️ **Network latency** (WiFi, HTTP POST, SSE transmission)  
⚠️ **Accumulation time** (varies based on chainsaw sound pattern, 5-6 inferences needed)  
⚠️ **Audio capture timing** (depends on when chainsaw starts within 0.5s hop window)

### Statistical Approach:
- **10 test samples** collected per measurement session
- **Mean, median, std deviation** calculated
- **Outliers** identified and analyzed
- **95th percentile** used for worst-case estimates

---

## Key Metrics Summary

| Metric | Component | Expected Range | What It Shows |
|--------|-----------|----------------|---------------|
| **Inference Time** | Edge | 25-40ms | Model performance on Pi 4 |
| **Accumulation Time** | Edge | 2000-3000ms | Detection confirmation latency |
| **Edge Total** | Edge | 2000-3000ms | Complete edge processing |
| **Backend Processing** | Backend | 100-500ms | Server responsiveness |
| **Backend→Display** | Network+Frontend | 200-600ms | Web interface latency |
| **Total E2E** | System | 2200-3600ms | First audio → Map display |

---

## Validation Methods

### 1. Manual Timing
- Use stopwatch to measure from audio start to map appearance
- Compare with calculated latency values
- Should match within ±500ms

### 2. Video Recording
- Record screen showing:
  - Audio player timestamp
  - Console logs
  - Map interface
- Frame-by-frame analysis for verification

### 3. Consistency Checks
- Edge Total ≈ Accumulation (within 100ms)
- Total E2E = Edge + Backend→Display
- Inference time should be stable across tests (~30ms ±10ms)
- Accumulation should correlate with number of inferences needed

### 4. Statistical Outlier Detection
- Values > 2 standard deviations from mean flagged
- Outliers investigated for:
  - Network issues
  - System load
  - Audio quality problems

---

## Conclusion

This methodology provides **reproducible, accurate measurements** of end-to-end latency by:
1. Using duration-based measurements (avoiding clock sync issues)
2. Breaking down latency into discrete, measurable components
3. Collecting statistical data (10 samples) for reliability
4. Validating results through multiple methods

**Primary Metric:** Time from **first chainsaw audio detection** to **map marker display** = 2.2-3.6 seconds on average.
