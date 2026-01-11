# SSE Latency Testing Guide

## Overview
Enhanced console logging has been added to the frontend to help measure end-to-end system latency from audio detection to dashboard display.

## What Was Changed

### 1. Live Map Component (`src/components/live-map.tsx`)
Enhanced SSE event logging with millisecond timestamps for:
- Detection events (insert/update/delete)
- Device heartbeat events
- Processing time measurements
- Display latency calculations

### 2. Devices Page (`src/pages/devices.tsx`)
Enhanced SSE logging for device-specific updates with timestamps.

## Console Log Format

### Detection Event Logs

When a detection is received via SSE, you'll see:

```
================================================================================
[SSE DETECTION RECEIVED] 10:30:45:123
Timestamp (ms): 1732449045123
Detection ID: 123
Device ID: device_001
Action: insert
Status: not_addressed
Confidence: 0.85
Location: (14.5995, 120.9842)
Detected At: 2025-11-24T10:30:44.000Z
================================================================================

[SSE PROCESSING] Adding detection to map - Status: not_addressed
[SSE PROCESSED] Detection added to global state in 2ms
[SSE DISPLAY] 10:30:45:125 - Detection displayed on map (Total: 2ms)
```

**Time Format**: `HH:MM:SS:mmm` (Hours:Minutes:Seconds:Milliseconds)
- Example: `10:30:45:123` = 10 hours, 30 minutes, 45 seconds, 123 milliseconds

### Device Event Logs

When a device update is received:

```
================================================================================
[SSE DEVICE RECEIVED] 10:30:45:123
Timestamp (ms): 1732449045123
Device ID: device_001
Action: update
Status: online
Battery: 85%
Location: (14.5995, 120.9842)
Last Heartbeat: 2025-11-24T10:30:44.000Z
================================================================================

[SSE PROCESSING] Updating device in global state: device_001
[SSE PROCESSED] Device updated in 1ms
```

## Measuring End-to-End Latency

### Method 1: Manual Timestamp Comparison

1. **Record Audio Playback Time**
   - Note the exact time you start playing the chainsaw audio
   - Use a stopwatch or synchronized clock

2. **Check Backend Detection Time**
   - Backend logs show when detection is created with `detected_at` timestamp
   - Edge device also logs when it sends the detection

3. **Check Frontend Receive Time**
   - Look for `[SSE DETECTION RECEIVED]` log entry
   - The time is shown as `HH:MM:SS:mmm` format (e.g., `10:30:45:123`)
   - The `Timestamp (ms)` shows Unix epoch milliseconds for precise calculations

4. **Check Display Time**
   - Look for `[SSE DISPLAY]` log entry
   - This shows when the detection marker appears on the map

5. **Calculate Total Latency**
   ```
   Total Latency = Frontend Display Time - Audio Playback Start Time
   
   Example:
   Audio started at: 10:30:42:000
   Display time:     10:30:44:526
   Total latency:    2 seconds 526 milliseconds
   ```

### Method 2: Using Timestamps from Logs

The `detected_at` field from the backend tells you when the detection was created. Compare this with frontend receive time:

```javascript
// Example from logs:
Detected At: 2025-11-24T10:30:44.000Z    // Backend creation time
[SSE DETECTION RECEIVED] 2025-11-24T10:30:45.123Z  // Frontend receive time

// Network + SSE latency = 1.123 seconds
```

### Method 3: Browser Performance API (for precise measurements)

You can add this to your browser console to measure precise timing:

```javascript
// Run this in browser console before testing
window.detectionTimes = [];

// This will capture all SSE events and calculate latency
const originalLog = console.log;
console.log = function(...args) {
  if (args[0] && args[0].includes('[SSE DETECTION RECEIVED]')) {
    const timestamp = args[1];
    window.detectionTimes.push({
      receivedAt: new Date(timestamp),
      receivedMs: new Date(timestamp).getTime()
    });
  }
  originalLog.apply(console, args);
};
```

## What Each Timestamp Means

| Log Entry | Format | Meaning | Use Case |
|-----------|--------|---------|----------|
| `[SSE DETECTION RECEIVED]` | HH:MM:SS:mmm | SSE message received by browser | Network latency endpoint |
| `Timestamp (ms)` | Unix epoch | Milliseconds since Jan 1, 1970 | Precise timing calculations |
| `Detected At` | ISO 8601 | When backend created detection | Compare with edge device time |
| `[SSE PROCESSING]` | HH:MM:SS:mmm | Starting to update React state | Frontend processing start |
| `[SSE PROCESSED]` | - | React state updated | Frontend processing end |
| `[SSE DISPLAY]` | HH:MM:SS:mmm | Detection visible on map | Total frontend latency |
| `Total: Xms` | Milliseconds | Frontend processing time | React rendering performance |

**Time Formats Explained:**
- `HH:MM:SS:mmm` - Hours:Minutes:Seconds:Milliseconds (e.g., `14:30:45:123`)
- `ISO 8601` - Full timestamp with timezone (e.g., `2025-11-24T10:30:45.123Z`)
- `Unix epoch (ms)` - Milliseconds since January 1, 1970 (e.g., `1732449045123`)

## Latency Components Breakdown

```
┌─────────────────────────────────────────────────────────────────┐
│                    TOTAL END-TO-END LATENCY                      │
└─────────────────────────────────────────────────────────────────┘
     │
     ├─── 1. Audio Processing (Edge Device)
     │    └─ From audio input to ML inference result
     │
     ├─── 2. Detection Confirmation (Edge Device)
     │    └─ Waiting for 4 consecutive detections (2 seconds)
     │
     ├─── 3. API Request (Edge → Backend)
     │    └─ HTTP POST to /detections/edge
     │
     ├─── 4. Database Write (Backend)
     │    └─ PostgreSQL insert via RPC function
     │
     ├─── 5. SSE Broadcast (Backend → Frontend)
     │    └─ Event stream notification
     │
     └─── 6. Frontend Processing
          ├─ Parse JSON event
          ├─ Update React state
          └─ Render map marker
```

## Expected Latency Values

Based on the system architecture:

- **Edge Audio Processing**: 0.5s per chunk (hop duration)
- **Detection Confirmation**: 2.0s (4 consecutive detections)
- **API Request**: 50-200ms (local network)
- **Database Write**: 10-50ms
- **SSE Broadcast**: 10-50ms (near real-time)
- **Frontend Processing**: 1-10ms (React state update)

**Total Expected Latency**: ~2.5-3.5 seconds from audio start to map display

## Testing Procedure

1. **Start Backend**
   ```powershell
   cd backend/FastAPI-Backend-Capstone
   uvicorn app.main:app --reload
   ```

2. **Open Frontend**
   ```powershell
   cd frontend/React-Vite-Frontend-Capstone
   npm run dev
   ```

3. **Open Browser Console**
   - Press F12 in Chrome/Edge
   - Go to Console tab
   - Keep it open during testing

4. **Play Chainsaw Audio**
   - Start playing chainsaw audio file
   - Note the exact start time

5. **Observe Console Logs**
   - Watch for `[SSE DETECTION RECEIVED]` logs
   - Check the timestamps
   - Verify detection appears on map

6. **Calculate Latency**
   - Compare audio start time with `[SSE DISPLAY]` timestamp
   - Note the `Total: Xms` value for frontend processing
   - Document results

## Troubleshooting

### No SSE Logs Appearing

- Check if SSE connection is established:
  ```
  [SSE OPEN] ... - ✓ Real-time connection established
  ```
- Verify backend is running and accessible
- Check browser Network tab for SSE connection
- Look for `realtime/stream` EventSource connection

### Detection Not Showing on Map

- Check if detection status is `not_addressed` or `pending`
  - Only these statuses appear on live map
  - `addressed` detections are filtered out
- Verify detection coordinates are valid
- Check React DevTools for state updates

### Timestamps Not Making Sense

- Ensure system clocks are synchronized
- Edge device, backend server, and frontend browser should have accurate time
- Use `Timestamp (ms)` for precise calculations
- ISO timestamps are in UTC

## Example Test Session Log

```
[SSE OPEN] 10:30:00:000 - ✓ Real-time connection established

// Audio played at 10:30:42:000

================================================================================
[SSE DETECTION RECEIVED] 10:30:44:523
Timestamp (ms): 1732449044523
Detection ID: 456
Device ID: device_001
Action: insert
Status: not_addressed
Confidence: 0.87
Location: (14.5995, 120.9842)
Detected At: 2025-11-24T10:30:44.100Z
================================================================================

[SSE PROCESSING] Adding detection to map - Status: not_addressed
[SSE PROCESSED] Detection added to global state in 3ms
[SSE DISPLAY] 10:30:44:526 - Detection displayed on map (Total: 3ms)

// Total Latency Calculation:
// Display time:  10:30:44:526
// Audio start:   10:30:42:000
// Difference:    2 seconds 526 milliseconds ✓
```

## Saving Logs for Analysis

To save console logs:

1. **Right-click in Console** → "Save as..."
2. Or use browser developer tools export feature
3. Or copy/paste relevant sections

## Advanced: Automated Latency Testing

You can create an automated test script:

```javascript
// Add to browser console
window.latencyTest = {
  audioStartTime: null,
  detections: [],
  
  startAudio() {
    this.audioStartTime = performance.now();
    console.log(`[TEST] Audio started at ${new Date().toISOString()}`);
  },
  
  recordDetection(timestamp) {
    if (!this.audioStartTime) return;
    
    const latency = timestamp - this.audioStartTime;
    this.detections.push({
      timestamp: new Date().toISOString(),
      latency: latency
    });
    
    console.log(`[TEST] Detection latency: ${latency.toFixed(2)}ms`);
  },
  
  getStats() {
    const latencies = this.detections.map(d => d.latency);
    return {
      count: latencies.length,
      min: Math.min(...latencies),
      max: Math.max(...latencies),
      avg: latencies.reduce((a, b) => a + b, 0) / latencies.length
    };
  }
};

// Use it:
// 1. window.latencyTest.startAudio()
// 2. Play audio
// 3. Wait for detections
// 4. window.latencyTest.getStats()
```

## Notes

- All timestamps are in ISO 8601 format with millisecond precision
- Timestamps are in UTC timezone
- Frontend processing time is typically <10ms
- Most latency comes from detection confirmation (2s window)
- Network latency should be minimal on local network (<100ms)
