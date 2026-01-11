# Confidence Accumulation Implementation Guide

## Overview

This document describes the **Confidence Accumulation** method used in the Chainsaw Detection System for confirming detections on the edge device (Raspberry Pi 4). This approach replaces traditional consecutive detection counting with a more robust energy-based accumulation that handles gaps and variability in real-world chainsaw sounds.

---

## Why Confidence Accumulation?

### Problems with Consecutive Detection
Traditional methods require **N consecutive high-confidence detections** (e.g., 4 consecutive frames ≥0.65). This approach fails when:

- Chainsaw sounds have natural gaps or fluctuations
- Microphone picks up variable audio levels
- Environmental noise causes intermittent low-confidence frames
- Single low-confidence frame breaks the consecutive count

### Advantages of Confidence Accumulation
✅ **Handles gaps** - Low confidence frames don't reset progress  
✅ **Smooth accumulation** - Gradual build-up of evidence over time  
✅ **Robust to noise** - Single noisy frame won't invalidate detection  
✅ **Time-windowed** - Only considers recent evidence (2-second sliding window)  
✅ **Configurable threshold** - Adjustable sensitivity without changing detection logic

---

## Mathematical Formula

### Energy Calculation
The accumulated energy `E(t)` at time `t` is calculated as:

```
E(t) = Σ max(0, c_i - 0.5)
```

Where:
- `c_i` = confidence value from inference `i` (range: 0.0 to 1.0)
- `0.5` = baseline threshold (values below this contribute 0 energy)
- Summation is over all inferences within the time window (2 seconds)

### Confirmation Condition
Detection is confirmed when:

```
E(t) ≥ E_threshold
```

Where:
- `E_threshold = 1.0` (configurable energy threshold)

### Example Calculation

**Scenario:** 6 inferences over 3 seconds (0.5s hop rate)

| Time (s) | Confidence | Energy Contribution | Running Total |
|----------|------------|---------------------|---------------|
| 0.0      | 0.5859     | max(0, 0.5859-0.5) = 0.0859 | 0.09 |
| 0.5      | 0.7174     | max(0, 0.7174-0.5) = 0.2174 | 0.30 |
| 1.0      | 0.4686     | max(0, 0.4686-0.5) = 0.0000 | 0.30 |
| 1.5      | 0.7372     | max(0, 0.7372-0.5) = 0.2372 | 0.54 |
| 2.0      | 0.6809     | max(0, 0.6809-0.5) = 0.1809 | 0.72 |
| 2.5      | 0.8478     | max(0, 0.8478-0.5) = 0.3478 | 0.98 |
| 3.0      | 0.8095     | max(0, 0.8095-0.5) = 0.3095 | **1.08** ✅ |

**Result:** Detection confirmed at 3.0 seconds when energy reaches 1.08 (≥ 1.0 threshold)

---

## Implementation Details

### Configuration Parameters

```python
# Sliding window duration
confidence_accumulation_window_s = 2.0  # seconds

# Energy threshold for confirmation
confidence_accumulation_threshold = 1.0

# Baseline threshold (values below this contribute 0 energy)
baseline_threshold = 0.5

# Detection threshold (for display purposes only)
detection_threshold = 0.65
```

### Core Algorithm

#### 1. Adding Detections
```python
def add(self, confidence, timestamp):
    """Add inference result to accumulation history"""
    
    # Track when audio starts (energy becomes non-zero)
    if self.t4_accumulation_start is None and confidence > 0.5:
        self.t4_accumulation_start = timestamp
    
    # Add to history
    self.history.append({
        'confidence': confidence,
        'time': timestamp
    })
```

**Key Points:**
- All inferences are added to history, regardless of confidence
- Timestamp tracking enables monitoring accumulation progress

---

#### 2. Calculating Energy
```python
def get_accumulated_energy(self):
    """Calculate total accumulated energy in sliding window"""
    
    now = time.time()
    
    # Remove old entries (outside 2-second window)
    self.history = [
        h for h in self.history 
        if now - h['time'] <= self.window_s
    ]
    
    # Check if history is empty
    if not self.history:
        self.t4_accumulation_start = None
        return 0.0, 0
    
    # Calculate energy (sum of contributions above baseline)
    energy = sum(
        max(0, h['confidence'] - 0.5) 
        for h in self.history
    )
    
    # Reset if energy drops to zero (sound faded)
    if energy == 0.0:
        self.t4_accumulation_start = None
    
    return energy, len(self.history)
```

**Key Points:**
- **Sliding window** automatically removes entries older than 2 seconds
- **Empty history** resets accumulation start time
- **Zero energy** resets accumulation (chainsaw sound faded before confirmation)
- Returns both energy value and frame count for monitoring

---

#### 3. Checking Confirmation
```python
def is_confirmed(self):
    """Check if accumulated energy exceeds threshold"""
    energy, _ = self.get_accumulated_energy()
    return energy >= self.confidence_threshold
```

**Key Points:**
- Simple threshold comparison
- Called every inference cycle
- Triggers detection event when threshold crossed

---

#### 4. Resetting After Confirmation
```python
def reset(self):
    """Clear all accumulated history after confirmed detection"""
    self.history = []
    self.t4_accumulation_start = None
    # Reset other tracking variables...
```

**Key Points:**
- Called immediately after detection is sent to backend
- Clears history for next detection cycle
- Prevents double-counting same detection

---

## Reset Conditions

The accumulation state is reset in three scenarios:

### 1. History Becomes Empty
```python
if not self.history:
    self.t4_accumulation_start = None
    return 0.0, 0
```
**When:** Sliding window cleanup removes all old entries during silence  
**Why:** No active accumulation happening

### 2. Energy Drops to Zero
```python
if energy == 0.0:
    self.t4_accumulation_start = None
```
**When:** All frames in window have confidence ≤ 0.5  
**Why:** Chainsaw sound faded before reaching confirmation threshold

### 3. Detection Confirmed
```python
accumulator.reset()  # Called after sending detection to backend
```
**When:** Energy reaches threshold and detection is sent  
**Why:** Prepare for next detection cycle

---

## Audio Processing Pipeline

### Complete Detection Flow

```
┌─────────────────────────────────────────────────────────────┐
│ 1. Audio Capture (every 0.5s)                               │
│    • Capture 0.5s audio chunk at 16kHz                      │
│    • Update rolling 1-second buffer                         │
└────────────────────────┬────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────────┐
│ 2. Model Inference                                          │
│    • TFLite Float16 model processes 1s buffer               │
│    • Output: confidence ∈ [0.0, 1.0]                        │
│    • Inference time: ~30-40ms                               │
└────────────────────────┬────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────────┐
│ 3. Add to Accumulator                                       │
│    • If confidence > 0.5 AND t4 is None → set t4 (start)   │
│    • Append to history with timestamp                       │
└────────────────────────┬────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────────┐
│ 4. Calculate Energy                                         │
│    • Remove entries outside 2s window                       │
│    • E(t) = Σ max(0, c_i - 0.5)                            │
│    • If E = 0.0 → reset t4                                 │
└────────────────────────┬────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────────┐
│ 5. Check Confirmation                                       │
│    • If E(t) ≥ 1.0 → CONFIRMED!                            │
│    • Send detection to backend                              │
│    • Reset accumulator                                      │
└─────────────────────────────────────────────────────────────┘
```

---

## Monitoring and Debugging

### Real-time Display
```python
status = "🚨 CHAINSAW" if confidence > 0.65 else "   Quiet   "
bar_length = 25
filled = int(bar_length * min(confirmation_ratio, 1.0))
progress_bar = '█' * filled + '░' * (bar_length - filled)

print(f"[INFERENCE] {status} | Conf: {confidence:.4f} | Progress: [{progress_bar}] {energy:.2f}/{threshold:.1f}")
```

**Example Output:**
```
[INFERENCE]    Quiet    | Conf: 0.5859 | Progress: [██░░░░░░░░░░░░░░░░░░░░░░░] 0.09/1.0
[INFERENCE] 🚨 CHAINSAW | Conf: 0.7174 | Progress: [███████░░░░░░░░░░░░░░░░░░] 0.30/1.0
[INFERENCE]    Quiet    | Conf: 0.4686 | Progress: [███████░░░░░░░░░░░░░░░░░░] 0.30/1.0
[INFERENCE] 🚨 CHAINSAW | Conf: 0.7372 | Progress: [█████████████░░░░░░░░░░░░] 0.54/1.0
[INFERENCE] 🚨 CHAINSAW | Conf: 0.8095 | Progress: [█████████████████████████] 1.08/1.0
```

### Latency Logging
```python
print(f"\n[DETECTION CONFIRMED]")
print(f"Energy: {stats['energy']:.2f}")
print(f"Frames: {stats['frame_count']}")
print(f"Avg Confidence: {stats['avg_confidence']:.4f}")
```

**Example Output:**
```
[DETECTION CONFIRMED]
Energy: 1.08
Frames: 5
Avg Confidence: 0.7283
```

---

## Performance Characteristics

### Expected Behavior

| Metric | Expected Value | Notes |
|--------|---------------|-------|
| **Single Inference** | 25-40ms | TFLite Float16 on RPi 4 |
| **Hop Rate** | 500ms | New inference every 0.5s |
| **Window Size** | 2.0s | Sliding window duration |
| **Frames in Window** | 4-5 frames | At steady state |
| **Time to Confirm** | 2.5-3.5s | Typical detection time |
| **False Positives** | Low | Requires sustained energy |
| **Missed Detections** | Low | Handles gaps in audio |

### Sensitivity Tuning

**To make detection MORE sensitive:**
- ✅ Lower `confidence_accumulation_threshold` (e.g., 0.8 instead of 1.0)
- ✅ Lower `baseline_threshold` (e.g., 0.4 instead of 0.5)
- ✅ Increase `window_s` (e.g., 2.5s instead of 2.0s)

**To make detection LESS sensitive (reduce false positives):**
- ✅ Raise `confidence_accumulation_threshold` (e.g., 1.2 instead of 1.0)
- ✅ Raise `baseline_threshold` (e.g., 0.6 instead of 0.5)
- ✅ Decrease `window_s` (e.g., 1.5s instead of 2.0s)

---

## Testing and Validation

### Test Scenarios

**1. Clean Chainsaw Audio**
- Expected: Confirmation in 2.5-3.5 seconds
- Energy should build smoothly and linearly

**2. Chainsaw with Gaps**
- Expected: Confirmation despite 1-2 low frames
- Energy plateaus during gaps, continues accumulating after

**3. Fading Chainsaw**
- Expected: Energy drops to 0.0, state resets
- No false detection if threshold not reached

**4. Background Noise**
- Expected: Low energy accumulation (< 0.5)
- No confirmation unless sustained chainsaw-like sound

### Validation Commands
```bash
# Monitor live detection on edge device
ssh pi@raspberrypi
cd ~/edge-device
python3 live_with_api.py
```

---

## File Locations

### Implementation
- **`edge-device/live_with_api.py`** - Main implementation (lines ~620-810)
  - `ConfidenceAccumulator` class
  - `add()`, `get_accumulated_energy()`, `is_confirmed()` methods
  - Configuration parameters

### Documentation
- **`CONFIDENCE_ACCUMULATION_GUIDE.md`** - This file (comprehensive guide)
- **`CONFIDENCE_ACCUMULATION_DETAILED.md`** - Deep dive with examples
- **`CONFIDENCE_ACCUMULATION_QUICK_START.md`** - Quick reference

---

## Summary

The **Confidence Accumulation** method provides a robust, time-windowed approach to chainsaw detection that:

✅ Handles real-world audio variability  
✅ Reduces false positives through sustained evidence requirement  
✅ Minimizes missed detections by tolerating gaps  
✅ Enables tunable sensitivity without code changes  

This implementation replaces traditional consecutive detection counting with a more sophisticated energy-based approach that better matches the characteristics of real chainsaw sounds in field conditions.

---

**Formula Summary:**

```
E(t) = Σ max(0, c_i - 0.5)    [Energy accumulation]

Detection Confirmed ⟺ E(t) ≥ 1.0    [Threshold]
```

Where:
- **c_i**: Model confidence for inference i
- **0.5**: Baseline threshold
- **1.0**: Energy confirmation threshold
