# Simple End-to-End Latency Testing Guide

## Quick Start (10 Chainsaw Audio Tests)

### Phase 1: Prepare Console
```bash
# Terminal 1: Start edge device
cd edge-device
python3 live_with_api.py

# Terminal 2: Run latency analyzer
cd testing
python3 latency_analyzer.py
```

---

## For Each of 10 Audio Tests:

### Step 1: Play Chainsaw Audio on Edge Device
```bash
# Terminal 1 (edge device running)
# Wait for [LATENCY_DATA] section to appear
```

### Step 2: Collect Timestamps in Analyzer
```bash
# Terminal 2 (analyzer running)
# Select option "1" to add new test
# Copy values from Terminal 1 console output

[LATENCY_DATA]
T1_AUDIO_CAPTURE=1732723456.123456
T2_INFERENCE_START=1732723456.150000
T3_INFERENCE_END=1732723456.185000
T4_ACCUMULATION_START=1732723456.185100
T5_CONFIRMATION=1732723458.523456
T6_API_SEND=1732723458.573456

# Enter each timestamp when prompted
```

### Step 3: Repeat for All 10 Audio Files
- Play audio → Copy timestamps → Enter in analyzer
- Repeat × 10

### Step 4: View Statistics
```bash
# In analyzer, select option "2" to view statistics
# Gets mean, min, max, stdev for all components
```

---

## Console Output Example

### Edge Device Logs (Terminal 1):
```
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
  Frames in Window: 6
  Avg Confidence: 0.7823 (Max: 0.8945, Min: 0.6102)
  Location: 4.123456, 2.654321 (GPS FIX)
  Status: Sending detection to backend API...
======================================================================
```

### Analyzer Menu:
```
======================================================================
END-TO-END LATENCY ANALYZER
======================================================================

Current measurements: 3/10

Options:
  1. Add new test measurement
  2. View statistics
  3. Clear all measurements
  4. Exit

Select option (1-4): 1
```

### Analyzer Data Entry:
```
======================================================================
TEST #1 - COLLECTING LATENCY DATA
======================================================================

⚠️  COPY VALUES FROM YOUR CONSOLE LOGS
   Example from [LATENCY DATA]:
   T1_AUDIO_CAPTURE=1732723456.123456
   Enter: 1732723456.123456

[EDGE DEVICE TIMESTAMPS]
T1 Audio Capture (e.g., 1732723456.123456): 1732723456.123456
T2 Inference Start: 1732723456.150000
T3 Inference End: 1732723456.185000
T4 Accumulation Start: 1732723456.185100
T5 Confirmation: 1732723458.523456

[EDGE DEVICE LATENCIES (from logs)]
Inference Time (ms) [or press Enter to calculate]: 
Accumulation Time (ms) [or press Enter to calculate]: 

[BACKEND TIMESTAMPS]
T6 API Send (from edge): 1732723458.573456
T8 Backend Receive: 1732723458.623456
T9 Backend Process End: 1732723458.673456

[FRONTEND TIMESTAMPS (optional, press Enter to skip)]
T10 SSE Broadcast [SKIP if frontend not measured]: (skip)
...
```

### Final Statistics (After 10 Tests):
```
======================================================================
STATISTICS ACROSS 10 TESTS
======================================================================

Component              Count    Mean (ms)     Min          Max          Stdev
----------------------------------------------------------------------
inference_ms           10         35.2        33.1         37.5          1.4
accumulation_ms        10       2338.1      2100.0       2450.0        120.5
edge_total_ms          10       2373.3      2150.0       2490.0        122.1
network_ms             10         53.2        45.0         65.0           6.8
backend_processing_ms  10         47.8        40.0         55.0           5.2
total_e2e_ms           10       2474.3      2240.0       2610.0        128.7

======================================================================
SUMMARY
======================================================================

✅ Total E2E (audio → backend):
   Mean:   2474.3 ms (2.47s)
   Min:    2240.0 ms (2.24s)
   Max:    2610.0 ms (2.61s)
   Range:  370.0 ms
   Stdev:  128.7 ms

📊 Component Breakdown (% of total):
   Edge Device:  95.9%
   Network:      2.1%
   Backend:      1.9%
```

---

## What Each Timestamp Means

| Timestamp | Location | Meaning |
|-----------|----------|---------|
| T1 | Edge Device | Audio frame captured |
| T2 | Edge Device | Inference starts |
| T3 | Edge Device | Inference completes |
| T4 | Edge Device | Accumulation window starts |
| T5 | Edge Device | Confirmation threshold reached |
| T6 | Edge Device | API request sent |
| T8 | Backend | Request received |
| T9 | Backend | Detection processed |

---

## Files Modified

1. **`live_with_api.py`** - Added `[LATENCY_DATA]` logging
2. **`latency_analyzer.py`** - Interactive data collection and analysis

---

## Troubleshooting

### "Can't find timestamp in console"
- Make sure edge device has latest `live_with_api.py`
- Check that chainsaw audio actually triggered detection (look for `✅ CHAINSAW CONFIRMED`)
- May need to wait 2+ seconds after audio plays for confirmation

### "Invalid input" error
- Make sure you're copying the full timestamp (e.g., `1732723456.123456`)
- Don't include the variable name, just the number
- You can type `skip` to skip optional timestamps

### Missing frontend data
- Frontend latency is optional - just press Enter to skip those fields
- You'll get edge→backend latency either way

---

## Success Criteria

After 10 tests:
- ✅ All 10 measurements collected
- ✅ Mean latency visible (should be ~2.4-4.4s based on design)
- ✅ Statistics show consistent measurements (low stdev)
- ✅ Component breakdown shows where time goes
- ✅ Can export data for report/analysis

