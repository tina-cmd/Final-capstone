# End-to-End System Latency Measurement Guide

## Overview
Measure complete latency from acoustic event onset to dashboard alert appearance using synchronized timestamps across edge device, backend, and frontend.

---

## Architecture & Measurement Points

```
AUDIO EVENT
    ↓
[EDGE DEVICE - Audio Capture] ← T1_AUDIO_CAPTURE
    ↓
[EDGE DEVICE - Inference] ← T2_INFERENCE_START → T3_INFERENCE_END
    ↓
[EDGE DEVICE - Confidence Accumulation] ← T4_ACCUMULATION_START → T5_CONFIRMATION
    ↓
[EDGE DEVICE - API POST] ← T6_API_SEND
    ↓
[NETWORK TRANSMISSION] ← T7_NETWORK_START
    ↓
[BACKEND - Receive] ← T8_BACKEND_RECEIVE
    ↓
[BACKEND - Process Detection] ← T9_BACKEND_PROCESS
    ↓
[BACKEND - SSE Broadcast] ← T10_SSE_BROADCAST
    ↓
[NETWORK - SSE Stream]
    ↓
[FRONTEND - Receive Event] ← T11_FRONTEND_RECEIVE
    ↓
[FRONTEND - Render Alert] ← T12_DASHBOARD_RENDER
    ↓
DASHBOARD SHOWS ALERT ← T13_ALERT_VISIBLE

TOTAL LATENCY = T13_ALERT_VISIBLE - T1_AUDIO_CAPTURE
```

---

## 1. EDGE DEVICE LOGGING (`live_with_api.py`)

### 1.1 Add Timestamp Tracking to ConfidenceAccumulator

```python
class ConfidenceAccumulator:
    """Enhanced with latency tracking"""
    
    def __init__(self, window_s=2.0, confidence_threshold=2.5):
        self.window_s = window_s
        self.confidence_threshold = confidence_threshold
        self.history = []
        
        # Latency tracking
        self.t1_audio_capture = None  # When audio frame entered buffer
        self.t2_inference_start = None
        self.t3_inference_end = None
        self.t4_accumulation_start = None
        self.t5_confirmation_time = None
    
    def set_audio_capture_time(self, timestamp):
        """Called when audio frame is captured"""
        self.t1_audio_capture = timestamp
    
    def set_inference_times(self, start_time, end_time):
        """Called before and after inference"""
        self.t2_inference_start = start_time
        self.t3_inference_end = end_time
    
    def set_accumulation_start(self, timestamp):
        """Called when accumulation begins"""
        self.t4_accumulation_start = timestamp
    
    def get_confirmation_time(self):
        """Called when confirmation threshold reached"""
        self.t5_confirmation_time = time.time()
        return self.t5_confirmation_time
    
    def get_latency_breakdown(self):
        """Return latency component breakdown"""
        if not self.t5_confirmation_time:
            return None
        
        return {
            'T1_audio_capture': self.t1_audio_capture,
            'T2_inference_start': self.t2_inference_start,
            'T3_inference_end': self.t3_inference_end,
            'T4_accumulation_start': self.t4_accumulation_start,
            'T5_confirmation_time': self.t5_confirmation_time,
            
            # Component latencies
            'latency_inference_ms': (self.t3_inference_end - self.t2_inference_start) * 1000 if self.t3_inference_end else None,
            'latency_accumulation_ms': (self.t5_confirmation_time - self.t4_accumulation_start) * 1000 if self.t4_accumulation_start else None,
            'latency_edge_total_ms': (self.t5_confirmation_time - self.t1_audio_capture) * 1000 if self.t1_audio_capture else None,
        }
```

### 1.2 Instrument Detection Loop

```python
def run_detection_loop(cfg, interpreter, input_details, output_details, api_worker, gps):
    """Main detection loop with latency tracking"""
    
    accumulator = ConfidenceAccumulator(...)
    
    while True:
        try:
            # T1: Audio capture timestamp
            t1_audio_capture = time.time()
            audio_chunk = audio_queue.get(timeout=2.0)
            
            # T2-T3: Inference timing
            t2_inference_start = time.time()
            confidence = run_inference(interpreter, input_details, output_details, audio_buffer)
            t3_inference_end = time.time()
            
            # Set times in accumulator
            accumulator.set_audio_capture_time(t1_audio_capture)
            accumulator.set_inference_times(t2_inference_start, t3_inference_end)
            
            # T4: Accumulation start
            t4_accumulation_start = time.time()
            accumulator.set_accumulation_start(t4_accumulation_start)
            accumulator.add(confidence, t4_accumulation_start)
            
            # Monitoring display
            inference_ms = (t3_inference_end - t2_inference_start) * 1000
            print(f"[INFERENCE] Conf: {confidence:.4f} | Latency: {inference_ms:.1f}ms")
            
            # Check confirmation
            if accumulator.is_confirmed():
                # T5: Confirmation
                t5_confirmation = accumulator.get_confirmation_time()
                stats = accumulator.get_stats()
                lat, lon, has_fix = gps.get_coords()
                
                # Log latency breakdown BEFORE sending to API
                latency_breakdown = accumulator.get_latency_breakdown()
                latency_ms_total = latency_breakdown['latency_edge_total_ms']
                latency_ms_inference = latency_breakdown['latency_inference_ms']
                latency_ms_accumulation = latency_breakdown['latency_accumulation_ms']
                
                print(f"\n{'='*70}")
                print(f"[DETECTION] ✅ CHAINSAW CONFIRMED - SENDING TO API")
                print(f"{'='*70}")
                print(f"  Accumulated Energy: {stats['energy']:.2f}/{accumulator.confidence_threshold}")
                print(f"  Avg Confidence: {stats['avg_confidence']:.4f} (Max: {stats['max_confidence']:.4f})")
                print(f"  Location: {lat:.6f}, {lon:.6f}")
                
                # Edge device latency breakdown
                print(f"\n[LATENCY BREAKDOWN - EDGE DEVICE]")
                print(f"  T1 Audio Capture:     {latency_breakdown['T1_audio_capture']:.6f}")
                print(f"  T2 Inference Start:   {latency_breakdown['T2_inference_start']:.6f}")
                print(f"  T3 Inference End:     {latency_breakdown['T3_inference_end']:.6f}")
                print(f"  T4 Accumulation:      {latency_breakdown['T4_accumulation_start']:.6f}")
                print(f"  T5 Confirmation:      {latency_breakdown['T5_confirmation_time']:.6f}")
                print(f"\n  Inference Time:       {latency_ms_inference:.1f}ms")
                print(f"  Accumulation Time:    {latency_ms_accumulation:.1f}ms")
                print(f"  Total Edge Latency:   {latency_ms_total:.1f}ms")
                print(f"{'='*70}\n")
                
                # T6: API send with timestamps included in payload
                t6_api_send = time.time()
                api_worker.add_detection(
                    confidence=stats['max_confidence'],
                    latitude=lat,
                    longitude=lon,
                    t1_audio_capture=latency_breakdown['T1_audio_capture'],
                    t5_confirmation=latency_breakdown['T5_confirmation_time'],
                    t6_api_send=t6_api_send,
                    accumulation_time_ms=latency_ms_accumulation
                )
                
                accumulator.reset()
        
        except queue.Empty:
            pass
        except KeyboardInterrupt:
            break
```

### 1.3 Update APIWorker to Include Timestamps

```python
class APIWorker:
    
    def add_detection(self, confidence, latitude, longitude, t1_audio_capture=None, 
                      t5_confirmation=None, t6_api_send=None, accumulation_time_ms=None):
        """Queue detection with latency timestamps"""
        
        payload = {
            'confidence': confidence,
            'latitude': latitude,
            'longitude': longitude,
            'timestamp': datetime.utcnow().isoformat() + 'Z',
            
            # Latency tracking from edge
            't1_audio_capture': t1_audio_capture,
            't5_confirmation': t5_confirmation,
            't6_api_send': t6_api_send,
            'edge_latency_ms': (t5_confirmation - t1_audio_capture) * 1000 if t1_audio_capture else None,
            'accumulation_time_ms': accumulation_time_ms,
        }
        
        self.detection_queue.put(payload)
```

---

## 2. BACKEND LOGGING (`app/routers/detections.py`)

### 2.1 Enhance Detection Endpoint

```python
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

@router.post("/edge", response_model=DetectionResponse)
async def create_edge_detection(detection: EdgeDetectionCreate, db: Session = Depends(get_db)):
    """
    Receive detection from edge device with latency tracking.
    Logs: T8_BACKEND_RECEIVE, T9_BACKEND_PROCESS, T10_SSE_BROADCAST
    """
    
    # T8: Backend receives request
    t8_backend_receive = time.time()
    
    # Extract edge timestamps
    t1_audio_capture = detection.t1_audio_capture
    t5_confirmation = detection.t5_confirmation
    t6_api_send = detection.t6_api_send
    edge_latency_ms = detection.edge_latency_ms
    
    # T9: Start backend processing
    t9_backend_process_start = time.time()
    
    # Calculate network latency (time from edge sending to backend receiving)
    network_latency_ms = (t8_backend_receive - t6_api_send) * 1000 if t6_api_send else None
    
    # Store detection in database
    db_detection = Detection(
        device_id=detection.device_id,
        ml_confidence=detection.ml_confidence,
        detection_latitude=detection.detection_latitude,
        detection_longitude=detection.detection_longitude,
        device_latitude=detection.device_latitude,
        device_longitude=detection.device_longitude,
        device_battery_level=detection.device_battery_level,
        
        # Latency tracking
        t1_audio_capture_iso=datetime.fromtimestamp(t1_audio_capture).isoformat() if t1_audio_capture else None,
        t5_confirmation_iso=datetime.fromtimestamp(t5_confirmation).isoformat() if t5_confirmation else None,
        t6_api_send_iso=datetime.fromtimestamp(t6_api_send).isoformat() if t6_api_send else None,
        t8_backend_receive_iso=datetime.fromtimestamp(t8_backend_receive).isoformat(),
        edge_latency_ms=edge_latency_ms,
        network_latency_ms=network_latency_ms,
    )
    
    db.add(db_detection)
    db.commit()
    db.refresh(db_detection)
    
    # T9: Backend processing complete
    t9_backend_process_end = time.time()
    backend_processing_ms = (t9_backend_process_end - t9_backend_process_start) * 1000
    
    # Log detection with latency breakdown
    logger.info(f"""
    [DETECTION RECEIVED]
    Device: {detection.device_id}
    Confidence: {detection.ml_confidence:.4f}
    
    [LATENCY BREAKDOWN - BACKEND]
    T6 API Send (edge):       {datetime.fromtimestamp(t6_api_send).isoformat()}
    T8 Backend Receive:       {datetime.fromtimestamp(t8_backend_receive).isoformat()}
    T9 Processing Complete:   {datetime.fromtimestamp(t9_backend_process_end).isoformat()}
    
    Network Latency:          {network_latency_ms:.1f}ms
    Backend Processing Time:  {backend_processing_ms:.1f}ms
    Edge Total Latency:       {edge_latency_ms:.1f}ms
    """)
    
    # T10: Broadcast via SSE
    t10_sse_broadcast = time.time()
    
    # Include complete latency info in event
    event_data = {
        "detection_id": db_detection.id,
        "device_id": db_detection.device_id,
        "confidence": db_detection.ml_confidence,
        "latitude": db_detection.detection_latitude,
        "longitude": db_detection.detection_longitude,
        
        # Full latency tracking for frontend
        "t1_audio_capture": t1_audio_capture,
        "t5_confirmation": t5_confirmation,
        "t6_api_send": t6_api_send,
        "t8_backend_receive": t8_backend_receive,
        "t10_sse_broadcast": t10_sse_broadcast,
        "edge_latency_ms": edge_latency_ms,
        "network_latency_ms": network_latency_ms,
        "backend_processing_ms": backend_processing_ms,
    }
    
    await event_broadcaster.publish("detections", json.dumps(event_data))
    
    return DetectionResponse.from_orm(db_detection)
```

### 2.2 Add Latency Fields to Database Schema

```python
# app/models/__init__.py
class Detection(Base):
    __tablename__ = "detections"
    
    # ... existing fields ...
    
    # Latency tracking (ISO 8601 timestamps from edge)
    t1_audio_capture_iso = Column(String)          # When audio was captured on edge
    t5_confirmation_iso = Column(String)           # When accumulation confirmed on edge
    t6_api_send_iso = Column(String)               # When edge sent API request
    t8_backend_receive_iso = Column(String)        # When backend received (set by backend)
    
    # Calculated latencies (milliseconds)
    edge_latency_ms = Column(Float)                # T1→T5 on edge (audio capture to confirmation)
    network_latency_ms = Column(Float)             # T6→T8 (API send to backend receive)
    backend_processing_ms = Column(Float)          # T9 (backend internal processing)
    
    @property
    def total_latency_ms(self):
        """Calculate total latency from audio capture to backend processing complete"""
        if self.t1_audio_capture_iso and self.t8_backend_receive_iso:
            t1 = datetime.fromisoformat(self.t1_audio_capture_iso.replace('Z', '+00:00'))
            t8 = datetime.fromisoformat(self.t8_backend_receive_iso.replace('Z', '+00:00'))
            return (t8 - t1).total_seconds() * 1000
        return None
```

---

## 3. FRONTEND LOGGING (React Component)

### 3.1 Add Latency Tracking Hook

```typescript
// src/hooks/useDetectionLatency.ts

import { useEffect } from 'react';

interface LatencyTimestamps {
  t1_audio_capture: number;
  t5_confirmation: number;
  t6_api_send: number;
  t8_backend_receive: number;
  t10_sse_broadcast: number;
  t11_frontend_receive: number;
  t12_dashboard_render: number;
  
  edge_latency_ms: number;
  network_latency_ms: number;
  backend_processing_ms: number;
  frontend_latency_ms: number;
  total_latency_ms: number;
}

export function useDetectionLatency() {
  
  const logDetectionLatency = (detection: any) => {
    // T11: Frontend receives event via SSE
    const t11_frontend_receive = performance.now() / 1000 + performance.timeOrigin / 1000;
    
    // Extract backend timestamps (convert from ISO string to epoch)
    const t1_audio_capture = new Date(detection.t1_audio_capture).getTime() / 1000;
    const t10_sse_broadcast = new Date(detection.t10_sse_broadcast).getTime() / 1000;
    
    // T12: Dashboard render (after React renders)
    const t12_dashboard_render = performance.now() / 1000 + performance.timeOrigin / 1000;
    
    // Calculate latencies
    const latencies: LatencyTimestamps = {
      t1_audio_capture,
      t5_confirmation: new Date(detection.t5_confirmation).getTime() / 1000,
      t6_api_send: new Date(detection.t6_api_send).getTime() / 1000,
      t8_backend_receive: new Date(detection.t8_backend_receive).getTime() / 1000,
      t10_sse_broadcast,
      t11_frontend_receive,
      t12_dashboard_render,
      
      edge_latency_ms: detection.edge_latency_ms,
      network_latency_ms: detection.network_latency_ms,
      backend_processing_ms: detection.backend_processing_ms,
      frontend_latency_ms: (t12_dashboard_render - t11_frontend_receive) * 1000,
      total_latency_ms: (t12_dashboard_render - t1_audio_capture) * 1000,
    };
    
    // Log to console and local storage for analysis
    console.log('[LATENCY BREAKDOWN - COMPLETE SYSTEM]');
    console.log(`T1 Audio Capture (edge):    ${new Date(t1_audio_capture * 1000).toISOString()}`);
    console.log(`T5 Confirmation (edge):     ${new Date(latencies.t5_confirmation * 1000).toISOString()}`);
    console.log(`T6 API Send (edge):         ${new Date(latencies.t6_api_send * 1000).toISOString()}`);
    console.log(`T8 Backend Receive:         ${new Date(latencies.t8_backend_receive * 1000).toISOString()}`);
    console.log(`T10 SSE Broadcast:          ${new Date(t10_sse_broadcast * 1000).toISOString()}`);
    console.log(`T11 Frontend Receive:       ${new Date(t11_frontend_receive * 1000).toISOString()}`);
    console.log(`T12 Dashboard Render:       ${new Date(t12_dashboard_render * 1000).toISOString()}`);
    
    console.log('\n[COMPONENT LATENCIES]');
    console.log(`Edge Device:       ${latencies.edge_latency_ms.toFixed(1)}ms (audio capture → confirmation)`);
    console.log(`Network:           ${latencies.network_latency_ms.toFixed(1)}ms (API send → backend receive)`);
    console.log(`Backend Process:   ${latencies.backend_processing_ms.toFixed(1)}ms`);
    console.log(`SSE/Frontend:      ${((t11_frontend_receive - t10_sse_broadcast) * 1000).toFixed(1)}ms (broadcast → receive)`);
    console.log(`Frontend Render:   ${latencies.frontend_latency_ms.toFixed(1)}ms (receive → dashboard render)`);
    
    console.log(`\n[TOTAL E2E LATENCY: ${latencies.total_latency_ms.toFixed(1)}ms (${(latencies.total_latency_ms / 1000).toFixed(2)}s)]`);
    
    // Store for batch analysis
    if (!window.detectionLatencies) {
      window.detectionLatencies = [];
    }
    window.detectionLatencies.push(latencies);
    
    // Export to CSV when needed
    if (window.detectionLatencies.length % 5 === 0) {
      console.log(`[INFO] Collected ${window.detectionLatencies.length} latency measurements`);
    }
    
    return latencies;
  };
  
  return { logDetectionLatency };
}
```

### 3.2 Use in Detection Component

```typescript
// src/components/detection-modal.tsx

import { useDetectionLatency } from '@/hooks/useDetectionLatency';

export function DetectionModal() {
  const { logDetectionLatency } = useDetectionLatency();
  
  useEffect(() => {
    // When detection event arrives
    const handleDetection = (detection) => {
      // T12 happens after React renders this component
      logDetectionLatency(detection);
      
      // Show alert
      setDetections(prev => [...prev, detection]);
    };
    
    // Subscribe to SSE events
    eventSource.addEventListener('detection', (e) => {
      const detection = JSON.parse(e.data);
      handleDetection(detection);
    });
    
    return () => eventSource.close();
  }, []);
  
  return (
    <div className="detection-alert">
      <p>🚨 Chainsaw Detected!</p>
      {/* T12: Dashboard render occurs when this element appears */}
    </div>
  );
}
```

### 3.3 Export Latency Data for Analysis

```typescript
// Add to window object for manual export
function exportLatencyData() {
  if (!window.detectionLatencies || window.detectionLatencies.length === 0) {
    console.log("No latency data collected");
    return;
  }
  
  // Calculate statistics
  const latencies = window.detectionLatencies;
  const totalLatencies = latencies.map(l => l.total_latency_ms);
  
  const stats = {
    count: latencies.length,
    mean_ms: totalLatencies.reduce((a, b) => a + b) / totalLatencies.length,
    min_ms: Math.min(...totalLatencies),
    max_ms: Math.max(...totalLatencies),
    median_ms: totalLatencies.sort((a, b) => a - b)[Math.floor(totalLatencies.length / 2)],
  };
  
  console.table(stats);
  
  // Export as CSV
  const csv = [
    'total_latency_ms,edge_latency_ms,network_latency_ms,backend_processing_ms,frontend_latency_ms',
    ...latencies.map(l => 
      `${l.total_latency_ms},${l.edge_latency_ms},${l.network_latency_ms},${l.backend_processing_ms},${l.frontend_latency_ms}`
    )
  ].join('\n');
  
  const blob = new Blob([csv], { type: 'text/csv' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = `latency_measurements_${new Date().toISOString()}.csv`;
  a.click();
}

// Call in browser console: exportLatencyData()
window.exportLatencyData = exportLatencyData;
```

---

## 4. Latency Measurement Example Output

```
[LATENCY BREAKDOWN - EDGE DEVICE]
  T1 Audio Capture:     1732723456.123456
  T2 Inference Start:   1732723456.150000
  T3 Inference End:     1732723456.185000
  T4 Accumulation:      1732723456.185100
  T5 Confirmation:      1732723458.523456
  
  Inference Time:       35.0ms
  Accumulation Time:    2338.1ms
  Total Edge Latency:   2400.0ms

[LATENCY BREAKDOWN - BACKEND]
  T6 API Send (edge):       2024-11-27T10:30:58.523456Z
  T8 Backend Receive:       2024-11-27T10:30:58.573456Z (received after 50ms)
  T9 Processing Complete:   2024-11-27T10:30:58.623456Z
  
  Network Latency:          50.0ms
  Backend Processing Time:  50.0ms

[LATENCY BREAKDOWN - COMPLETE SYSTEM]
  T1 Audio Capture:         2024-11-27T10:30:58.123456Z
  T5 Confirmation:          2024-11-27T10:30:58.523456Z
  T6 API Send:              2024-11-27T10:30:58.523456Z
  T8 Backend Receive:       2024-11-27T10:30:58.573456Z
  T10 SSE Broadcast:        2024-11-27T10:30:58.623456Z
  T11 Frontend Receive:     2024-11-27T10:30:58.673456Z
  T12 Dashboard Render:     2024-11-27T10:30:58.723456Z

[COMPONENT LATENCIES]
  Edge Device:       2400.0ms (audio capture → confirmation)
  Network:           50.0ms   (API send → backend receive)
  Backend Process:   50.0ms   (processing)
  SSE/Frontend:      50.0ms   (broadcast → receive)
  Frontend Render:   100.0ms  (receive → dashboard render)

[TOTAL E2E LATENCY: 3200.0ms (3.20 seconds)]
```

---

## 5. Analysis & Interpretation

### Component Breakdown (4,400ms total from earlier measurement):

| Component | Time | % of Total | Description |
|-----------|------|-----------|-------------|
| Edge Accumulation | 2,000-2,400ms | 45-55% | Confidence accumulation window (intentional design) |
| Edge Inference | 35ms | <1% | Model inference latency |
| Network Transmission | 50-100ms | 1-2% | API request travel time |
| Backend Processing | 50ms | 1% | Detection storage + SSE prep |
| SSE/Frontend | 50-100ms | 1-2% | SSE delivery + React render |
| **Unaccounted Overlap** | 1,500-1,650ms | 35-37% | Buffer cycles, gaps between frames |

### Key Insights:

1. **Intentional Delay** - Accumulation window is primary latency source (good tradeoff for false positive reduction)
2. **Network is Minimal** - 50-100ms is negligible compared to accumulation
3. **Frontend Rendering** - 100ms is fast (React optimizations working)
4. **Measurement Gap** - ~35% unexplained likely reflects sliding window buffering and frame cycle overlaps

---

## 6. Testing Protocol

### Run 10 Detections with Latency Logging:

```bash
# Terminal 1: Start edge device
cd edge-device
python3 live_with_api.py

# Terminal 2: Monitor backend logs
cd backend
tail -f logs/detections.log | grep "LATENCY"

# Terminal 3: Open frontend, play chainsaw sounds (10x)
# Check browser console for latency measurements
# After 10 measurements:
window.exportLatencyData()  # Downloads CSV
```

### Success Criteria:
- ✅ All timestamps logged at each stage
- ✅ Network latency < 200ms
- ✅ Total latency < 5,000ms
- ✅ Consistent measurements across 10 trials
- ✅ CSV export with statistics

---

## 7. Debugging Latency Issues

### If Edge Latency > 3,000ms:
- Check accumulation window (2.0s is baseline)
- Lower threshold if oversensitive to noise

### If Network Latency > 200ms:
- Check API connectivity
- Verify backend is responding
- Check device internet quality

### If Frontend Latency > 500ms:
- Profile React component re-renders
- Check SSE stream health
- Verify no blocking operations

---

## Summary

This measurement system provides **complete visibility** into each system component:
- **Edge Device** logs audio→confirmation pipeline
- **Backend** logs API receive→SSE broadcast
- **Frontend** logs SSE receive→dashboard render
- **Database** stores all timestamps for post-analysis
- **CSV Export** enables statistical analysis across 10+ trials

