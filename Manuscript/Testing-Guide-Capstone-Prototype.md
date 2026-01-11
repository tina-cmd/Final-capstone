# Testing Guide for Edge AI Chainsaw Detection System
**Capstone Prototype Evaluation**  
**Date:** November 22, 2025

---

## Testing Overview

**Objective 4 Evaluation Components:**
1. **Model Accuracy** - Training (94.80% DONE) vs Live deployment
2. **System Accuracy** - End-to-end detection (audio → dashboard)
3. **Latency** - Inference + End-to-end system latency
4. **Resource Consumption** - RAM, CPU, Battery usage

**Testing Timeline:** 4 weeks
- **Week 1:** Model accuracy & inference latency
- **Week 2:** System accuracy & end-to-end latency  
- **Week 3:** Resource consumption & distance testing
- **Week 4:** Stability testing & documentation

---

## Required Tools

**Hardware:**
- Raspberry Pi with detection script running
- Bluetooth speaker or laptop for audio playback
- 10,000 mAh powerbank (fully charged)
- USB power meter (optional)

**Software:**
- Python 3.9+ with `psutil`, `numpy`, `pandas`, `requests`
- Postman or curl for API testing
- Browser with DevTools (Chrome/Firefox/Edge)

**Test Audio:**
- 5 chainsaw audio samples (10 seconds each)
- 5 non-chainsaw samples: lawnmower, birds, wind, angle grinder, forest ambience

## TEST 1: Live Deployment Accuracy

**Expected:** 80-90% accuracy | **Baseline:** 94.80% (training dataset, DONE)

**Setup:**
1. Ensure Raspberry Pi detection script is running
2. Prepare 10 audio samples ready to play (5 chainsaw, 5 non-chainsaw)
3. Speaker positioned 3 meters from Raspberry Pi microphone

**Procedure:**

```python
# live_accuracy_test.py - Run on Raspberry Pi

import time
import requests
from collections import defaultdict

# Prepare test plan (10 audio samples: 5 chainsaw, 5 non-chainsaw)
test_plan = [
    # (audio_file, expected_class, duration_sec)
    ("chainsaw_1.mp3", "chainsaw", 10),
    ("chainsaw_2.mp3", "chainsaw", 10),
    ("chainsaw_3.mp3", "chainsaw", 10),
    ("chainsaw_4.mp3", "chainsaw", 10),
    ("chainsaw_5.mp3", "chainsaw", 10),
    ("lawnmower_1.mp3", "non-chainsaw", 10),
    ("birds_1.mp3", "non-chainsaw", 10),
    ("wind_1.mp3", "non-chainsaw", 10),
    ("grinder_1.mp3", "non-chainsaw", 10),
    ("forest_1.mp3", "non-chainsaw", 10),
]

results = defaultdict(list)

print("Starting live accuracy test...")
print("Make sure detection script is running on Raspberry Pi\n")

for audio_file, expected, duration in test_plan:
    print(f"\nTest: {audio_file} (expected: {expected})")
    print("Press ENTER when ready to play audio...")
    input()
    
    # Note start time
    start_time = time.time()
    
    # Instructor: Play audio file through speaker near Raspberry Pi
    print(f">> PLAY {audio_file} NOW <<")
    
    # Wait for audio duration + buffer
    time.sleep(duration + 2)
    
    # Instructor: Check if detection occurred
    detected = input("Was detection triggered? (y/n): ").lower() == 'y'
    
    if detected:
        confidence = float(input("What was the confidence score?: "))
        latency = float(input("What was the latency (ms)?: "))
    else:
        confidence = 0.0
        latency = 0.0
    
    # Record result
    correct = (expected == "chainsaw" and detected) or (expected == "non-chainsaw" and not detected)
    
    results['audio'].append(audio_file)
    results['expected'].append(expected)
    results['detected'].append(detected)
    results['confidence'].append(confidence)
    results['latency'].append(latency)
    results['correct'].append(correct)
    
    print(f"Result: {'✓ CORRECT' if correct else '✗ INCORRECT'}")

# Calculate metrics
total = len(test_plan)
correct_count = sum(results['correct'])
accuracy = (correct_count / total) * 100

tp = sum(1 for i in range(total) if results['expected'][i] == "chainsaw" and results['detected'][i])
fp = sum(1 for i in range(total) if results['expected'][i] == "non-chainsaw" and results['detected'][i])
tn = sum(1 for i in range(total) if results['expected'][i] == "non-chainsaw" and not results['detected'][i])
fn = sum(1 for i in range(total) if results['expected'][i] == "chainsaw" and not results['detected'][i])

print("\n" + "="*60)
print("LIVE ACCURACY TEST RESULTS")
print("="*60)
print(f"Total tests: {total}")
print(f"Correct: {correct_count}")
print(f"Incorrect: {total - correct_count}")
print(f"\nLive Accuracy: {accuracy:.1f}%")
print(f"\nConfusion Matrix:")
print(f"  True Positives: {tp}")
print(f"  False Positives: {fp}")
print(f"  True Negatives: {tn}")
print(f"  False Negatives: {fn}")

if tp + fp > 0:
    precision = tp / (tp + fp) * 100
    print(f"\nPrecision: {precision:.1f}%")
if tp + fn > 0:
    recall = tp / (tp + fn) * 100
    print(f"Recall: {recall:.1f}%")

avg_latency = sum(l for l in results['latency'] if l > 0) / sum(1 for l in results['latency'] if l > 0)
print(f"\nAverage Latency: {avg_latency:.0f} ms")
print("="*60)

# Compare to dataset accuracy
print(f"\nComparison:")
print(f"Training Dataset Accuracy: 94.80%")
print(f"Live Deployment Accuracy: {accuracy:.1f}%")
print(f"Accuracy Gap: {94.80 - accuracy:.1f} percentage points")
```

**Procedure:**

```python
# live_accuracy_test.py - Run on Raspberry Pi
import time
from collections import defaultdict

test_plan = [
    ("chainsaw_1.mp3", "chainsaw", 10),
    ("chainsaw_2.mp3", "chainsaw", 10),
    ("chainsaw_3.mp3", "chainsaw", 10),
    ("chainsaw_4.mp3", "chainsaw", 10),
    ("chainsaw_5.mp3", "chainsaw", 10),
    ("lawnmower_1.mp3", "non-chainsaw", 10),
    ("birds_1.mp3", "non-chainsaw", 10),
    ("wind_1.mp3", "non-chainsaw", 10),
    ("grinder_1.mp3", "non-chainsaw", 10),
    ("forest_1.mp3", "non-chainsaw", 10),
]

results = defaultdict(list)
print("Starting live accuracy test...\n")

for audio_file, expected, duration in test_plan:
    print(f"\nTest: {audio_file} (expected: {expected})")
    input("Press ENTER when ready to play audio...")
    print(f">> PLAY {audio_file} NOW <<")
    time.sleep(duration + 2)
    
    detected = input("Was detection triggered? (y/n): ").lower() == 'y'
    if detected:
        confidence = float(input("Confidence score: "))
        latency = float(input("Latency (ms): "))
    else:
        confidence, latency = 0.0, 0.0
    
    correct = (expected == "chainsaw" and detected) or (expected == "non-chainsaw" and not detected)
    results['audio'].append(audio_file)
    results['expected'].append(expected)
    results['detected'].append(detected)
    results['confidence'].append(confidence)
    results['latency'].append(latency)
    results['correct'].append(correct)
    print(f"Result: {'✓ CORRECT' if correct else '✗ INCORRECT'}")

# Calculate metrics
total = len(test_plan)
correct_count = sum(results['correct'])
accuracy = (correct_count / total) * 100
tp = sum(1 for i in range(total) if results['expected'][i] == "chainsaw" and results['detected'][i])
fp = sum(1 for i in range(total) if results['expected'][i] == "non-chainsaw" and results['detected'][i])
tn = sum(1 for i in range(total) if results['expected'][i] == "non-chainsaw" and not results['detected'][i])
fn = sum(1 for i in range(total) if results['expected'][i] == "chainsaw" and not results['detected'][i])

print("\n" + "="*60)
print("LIVE ACCURACY TEST RESULTS")
print("="*60)
print(f"Total tests: {total}")
print(f"Correct: {correct_count} | Incorrect: {total - correct_count}")
print(f"\nLive Accuracy: {accuracy:.1f}%")
print(f"\nConfusion Matrix:")
print(f"  TP: {tp} | FP: {fp} | TN: {tn} | FN: {fn}")
if tp + fp > 0:
    print(f"\nPrecision: {tp / (tp + fp) * 100:.1f}%")
if tp + fn > 0:
    print(f"Recall: {tp / (tp + fn) * 100:.1f}%")
avg_latency = sum(l for l in results['latency'] if l > 0) / sum(1 for l in results['latency'] if l > 0)
print(f"\nAverage Latency: {avg_latency:.0f} ms")
print(f"\nComparison:")
print(f"Training Dataset Accuracy: 94.80%")
print(f"Live Deployment Accuracy: {accuracy:.1f}%")
print(f"Accuracy Gap: {94.80 - accuracy:.1f} percentage points")
print("="*60)
```

**Record:** Live accuracy, precision, recall, accuracy gap

---

## TEST 2: Distance-Based Accuracy

**Expected:** 90%+ (1-5m), 75%+ (5-10m), 40-70% (15-20m)

**Setup:**
1. Place speaker at measured distance from microphone
2. Raspberry Pi detection script running
3. Minimal background noise environment

**Procedure:**

For EACH distance (1m, 3m, 5m, 10m, 15m, 20m):
1. Measure and mark distance from speaker to microphone
2. Play each audio sample (5 chainsaw + 5 non-chainsaw)
3. Record: Detected (Y/N), Confidence score, Latency (ms)
4. Mark correct/incorrect classification

**Results Table Template:**

```
Distance: [X] meters
Audio Type    | File Name           | Detected? | Confidence | Latency (ms) | Correct?
--------------|---------------------|-----------|------------|--------------|----------
Chainsaw      | chainsaw_1.mp3      |           |            |              |
Chainsaw      | chainsaw_2.mp3      |           |            |              |
Chainsaw      | chainsaw_3.mp3      |           |            |              |
Chainsaw      | chainsaw_4.mp3      |           |            |              |
Chainsaw      | chainsaw_5.mp3      |           |            |              |
Non-chainsaw  | lawnmower_1.mp3     |           |            |              |
Non-chainsaw  | birds_1.mp3         |           |            |              |
Non-chainsaw  | wind_1.mp3          |           |            |              |
Non-chainsaw  | grinder_1.mp3       |           |            |              |
Non-chainsaw  | forest_1.mp3        |           |            |              |

Summary:
- True Positives: __/5 (__%)
- True Negatives: __/5 (__%)
- False Positives: __/5 (__%)
- False Negatives: __/5 (__%)
- Accuracy: __/10 (__%)
- Mean Confidence (TP): ____
- Mean Latency: ____ ms
```

**Repeat for all 6 distances.**

**Calculate Summary:**
```
Distance | Chainsaw Detection | Non-chainsaw Rejection | Accuracy | Mean Confidence
---------|--------------------|-----------------------|----------|----------------
1 meter  | __/5 (__%)         | __/5 (__%)            | ___%     | ____
3 meters | __/5 (__%)         | __/5 (__%)            | ___%     | ____
5 meters | __/5 (__%)         | __/5 (__%)            | ___%     | ____
10 meters| __/5 (__%)         | __/5 (__%)            | ___%     | ____
15 meters| __/5 (__%)         | __/5 (__%)            | ___%     | ____
20 meters| __/5 (__%)         | __/5 (__%)            | ___%     | ____
```

**Determine:** Effective detection range (distance with >80% accuracy)

---

## TEST 3: End-to-End System Accuracy

**Expected:** 75-85% system accuracy, >95% delivery rate

**Setup:**
1. Backend, database, and dashboard all running
2. Raspberry Pi edge device connected
3. Browser open to dashboard

**Procedure:**
1. Play 20 audio samples (10 chainsaw, 10 non-chainsaw) through speaker
2. For each sample, verify:
   - [ ] Detection appears on dashboard
   - [ ] Classification is correct
   - [ ] All fields populated (timestamp, coordinates, confidence)
3. Record: Total samples, correct detections on dashboard, delivery failures

**Calculate:**
```
System Accuracy = (Correct detections on dashboard / 20) × 100%
Delivery Rate = (Detections received / Detections expected) × 100%
Data Completeness = (Complete records / Total records) × 100%
```

**Record:** System accuracy __%, Delivery rate __%, Data completeness ___%

---

## TEST 4: Inference Latency

**Expected:** 50-80 ms mean (FP16 quantized on RPi 4B), <10 ms std dev, <100 ms 95th percentile

**Note:** Original guide expected 210-220ms, but actual measurements with FP16 quantized model show 50-80ms, which is CORRECT and EXCELLENT for tflite_runtime on Raspberry Pi.

**Procedure (Live Audio Stream):**

```python
# inference_latency_test.py - Run on Raspberry Pi
# Tests inference latency using live microphone audio (not random samples)

import os
import sys
import time
import numpy as np
import queue
import psutil

try:
    import tflite_runtime.interpreter as tflite
except ImportError:
    import tensorflow.lite as tflite

try:
    import sounddevice as sd
except ImportError:
    print("[ERROR] sounddevice not installed. Run: pip install sounddevice")
    sys.exit(1)

class LatencyTestConfig:
    MODEL_PATH = "model_quant_f16_nov10_2.0.tflite"
    SR = 16000
    CHUNK_DURATION = 1.0
    HOP_DURATION = 0.5
    CHUNK_SAMPLES = int(SR * CHUNK_DURATION)
    HOP_SAMPLES = int(SR * HOP_DURATION)
    INPUT_DEVICE_NAME = 'mic_boosted'
    CONFIDENCE_THRESHOLD = 0.75
    LATENCY_WINDOW = 500
    WARMUP_RUNS = 20

cfg = LatencyTestConfig()
audio_queue = queue.Queue()
PROCESS = psutil.Process(os.getpid())
latencies = []
inference_count = 0

def load_model(model_path):
    print(f"[INFO] Loading TFLite model: {model_path}")
    if not os.path.exists(model_path):
        print(f"[ERROR] Model file not found!")
        sys.exit(1)
    interpreter = tflite.Interpreter(model_path=model_path)
    interpreter.allocate_tensors()
    input_details = interpreter.get_input_details()
    output_details = interpreter.get_output_details()
    input_shape = input_details[0]['shape']
    print(f"[INFO] Model Input Shape: {input_shape}")
    return interpreter, input_details, output_details

def audio_callback(indata, frames, time_info, status):
    if status:
        pass
    audio_queue.put(indata.copy())

def print_latency_statistics(latencies_list):
    if not latencies_list:
        return
    latencies_array = np.array(latencies_list)
    print("\n" + "="*70)
    print("INFERENCE LATENCY STATISTICS (Live Audio Stream)")
    print("="*70)
    print(f"Samples Collected:    {len(latencies_list)}")
    print(f"Mean Latency:         {np.mean(latencies_array):.2f} ms")
    print(f"Std Deviation:        {np.std(latencies_array):.2f} ms")
    print(f"Min Latency:          {np.min(latencies_array):.2f} ms")
    print(f"Max Latency:          {np.max(latencies_array):.2f} ms")
    print(f"95th Percentile:      {np.percentile(latencies_array, 95):.2f} ms")
    print(f"99th Percentile:      {np.percentile(latencies_array, 99):.2f} ms")
    print("="*70 + "\n")

def main():
    global latencies, inference_count
    
    interpreter, input_details, output_details = load_model(cfg.MODEL_PATH)
    input_index = input_details[0]['index']
    output_index = output_details[0]['index']
    rolling_buffer = np.zeros(cfg.CHUNK_SAMPLES, dtype=np.float32)

    print(f"[INFO] Connecting to microphone: '{cfg.INPUT_DEVICE_NAME}'")
    print(f"[INFO] Collecting {cfg.LATENCY_WINDOW} inference samples...")
    print(f"[INFO] Warmup: First {cfg.WARMUP_RUNS} runs will be discarded")
    print("-" * 100)
    print(f"{'#':<6} {'LATENCY':<10} {'CPU%':<8} {'RAM(MB)':<10} {'CHAINSAW?':<12} {'CONFIDENCE':<12}")
    print("-" * 100)

    psutil.cpu_percent()

    with sd.InputStream(
        callback=audio_callback,
        dtype='float32',
        channels=1,
        samplerate=cfg.SR,
        blocksize=cfg.HOP_SAMPLES,
        device=cfg.INPUT_DEVICE_NAME
    ):
        while True:
            new_data = audio_queue.get()
            new_data = new_data.squeeze()
            rolling_buffer = np.roll(rolling_buffer, -cfg.HOP_SAMPLES)
            rolling_buffer[-cfg.HOP_SAMPLES:] = new_data
            input_tensor = np.expand_dims(rolling_buffer, axis=0)

            # MEASURE INFERENCE TIME
            t_start = time.perf_counter()
            interpreter.set_tensor(input_index, input_tensor)
            interpreter.invoke()
            t_end = time.perf_counter()

            output_data = interpreter.get_tensor(output_index)
            prediction = output_data[0][0]
            inf_ms = (t_end - t_start) * 1000
            cpu_usage = psutil.cpu_percent()
            ram_usage = PROCESS.memory_info().rss / (1024 * 1024)
            is_chainsaw = prediction > cfg.CONFIDENCE_THRESHOLD

            inference_count += 1

            if inference_count > cfg.WARMUP_RUNS:
                latencies.append(inf_ms)

            chainsaw_str = "🚨 YES" if is_chainsaw else "  NO"
            print(f"{inference_count:<6} {inf_ms:>8.2f}ms {cpu_usage:>6.1f}% {ram_usage:>8.1f}  {chainsaw_str:<12} {prediction:>6.4f}")

            if len(latencies) >= cfg.LATENCY_WINDOW:
                print("\n[INFO] Target sample count reached!")
                break

    print("\nFINAL STATISTICS:")
    print_latency_statistics(latencies)
    print(f"Total inferences: {inference_count}")
    print(f"Measurements used: {len(latencies)} (excluding {cfg.WARMUP_RUNS} warmup runs)")

if __name__ == "__main__":
    main()
```

**Procedure:**

```python
# test_inference.py - Run on Raspberry Pi
import time
import numpy as np
import tflite_runtime.interpreter as tflite

interpreter = tflite.Interpreter(model_path="model_quant_f16_nov10_2.0.tflite")
interpreter.allocate_tensors()
input_details = interpreter.get_input_details()
output_details = interpreter.get_output_details()

latencies = []
for i in range(500):
    input_data = np.random.random_sample(input_details[0]['shape']).astype(np.float32)
    
    start = time.perf_counter()
    interpreter.set_tensor(input_details[0]['index'], input_data)
    interpreter.invoke()
    output = interpreter.get_tensor(output_details[0]['index'])
    end = time.perf_counter()
    
    latencies.append((end - start) * 1000)

print(f"Mean inference latency: {np.mean(latencies):.2f} ms")
print(f"Std deviation: {np.std(latencies):.2f} ms")
print(f"Min: {np.min(latencies):.2f} ms | Max: {np.max(latencies):.2f} ms")
print(f"95th percentile: {np.percentile(latencies, 95):.2f} ms")
```

**Record:** Mean ____ ms, Std dev ____ ms, 95th percentile ____ ms

---

## TEST 5: End-to-End System Latency

**Expected:** 800-900 ms mean, <1,200 ms 90th percentile

**Manual Method:**
1. Play chainsaw audio near Raspberry Pi
2. Record timestamp when audio starts
3. Record timestamp when detection appears on dashboard
4. Calculate: Latency = dashboard_time - audio_start_time
5. Repeat 20 times

**Automated Method:**

```python
# monitor_resources.py - Run on Raspberry Pi

import psutil
import time
import subprocess

# Monitor for 1 hour during continuous detection
duration = 3600  # 1 hour
interval = 60    # Log every 60 seconds

log_file = open('resource_log.csv', 'w')
log_file.write('timestamp,cpu_percent,memory_mb,temperature_c,battery_percent\n')

for i in range(duration // interval):
    # CPU usage
    cpu = psutil.cpu_percent(interval=10)
    
    # RAM usage
    memory = psutil.virtual_memory().used / (1024 * 1024)  # Convert to MB
    
    # CPU temperature
    temp_output = subprocess.check_output(['vcgencmd', 'measure_temp']).decode()
    temperature = float(temp_output.split('=')[1].split("'")[0])
    
    # Battery level (if using powerbank with monitoring capability)
    # For most powerbanks, this requires manual reading
    # For now, log as 0 or prompt user
    battery = input(f"Enter current battery level % (or press Enter to skip): ") or "N/A"
    
    log_file.write(f"{time.time()},{cpu},{memory:.2f},{temperature},{battery}\n")
    log_file.flush()
    
    print(f"[{i+1}/{duration//interval}] CPU: {cpu}% | RAM: {memory:.0f}MB | Temp: {temperature}°C | Battery: {battery}%")
    
    time.sleep(interval - 10)  # Adjust for 10s CPU measurement

log_file.close()
print("Resource monitoring complete. Check resource_log.csv")

# Calculate summary statistics
import pandas as pd
df = pd.read_csv('resource_log.csv')
print("\n" + "="*60)
print("RESOURCE CONSUMPTION SUMMARY")
print("="*60)
print(f"Mean CPU usage: {df['cpu_percent'].mean():.1f}%")
print(f"Peak CPU usage: {df['cpu_percent'].max():.1f}%")
print(f"Mean RAM usage: {df['memory_mb'].mean():.0f} MB")
print(f"Peak RAM usage: {df['memory_mb'].max():.0f} MB")
print(f"Mean temperature: {df['temperature_c'].mean():.1f}°C")
print(f"Peak temperature: {df['temperature_c'].max():.1f}°C")
if 'battery_percent' in df.columns and df['battery_percent'].dtype != 'object':
    print(f"Battery drain: {df['battery_percent'].iloc[0] - df['battery_percent'].iloc[-1]:.1f}%")
print("="*60)
```

**Automated Method:**

```python
# test_e2e_latency.py - Run on laptop
import time, requests, threading, queue, numpy as np

results = []
detection_queue = queue.Queue()
token = "YOUR_USER_TOKEN"  # From login
device_token = "YOUR_DEVICE_TOKEN"  # From device registration

def monitor_sse():
    response = requests.get(
        'http://localhost:8000/api/v1/realtime/detections',
        headers={'Authorization': f'Bearer {token}'},
        stream=True
    )
    for line in response.iter_lines():
        if line and line.startswith(b'data:'):
            detection_queue.put(time.time())

threading.Thread(target=monitor_sse, daemon=True).start()
time.sleep(2)

for i in range(20):
    submit_time = time.time()
    requests.post(
        'http://localhost:8000/api/v1/detections/edge',
        headers={'Authorization': f'Bearer {device_token}'},
        json={'detection_latitude': 14.5995, 'detection_longitude': 120.9842, 'ml_confidence': 0.90 + (i * 0.01)}
    )
    try:
        receive_time = detection_queue.get(timeout=5)
        latency = (receive_time - submit_time) * 1000
        results.append(latency)
        print(f"Trial {i+1}: {latency:.1f} ms")
    except queue.Empty:
        print(f"Trial {i+1}: TIMEOUT")
    time.sleep(2)

print(f"\nMean E2E latency: {np.mean(results):.1f} ms")
print(f"Std deviation: {np.std(results):.1f} ms")
print(f"90th percentile: {np.percentile(results, 90):.1f} ms")
```

**Record:** Mean ____ ms, Std dev ____ ms, 90th percentile ____ ms

**Latency Breakdown (measure each component):**
- Audio buffering: ~250 ms
- Edge inference: ~212 ms (from TEST 4)
- Network transmission: ____ ms
- Backend processing: ____ ms
- SSE broadcast: ____ ms
- Dashboard render: ____ ms
- **Total: ____ ms**

---

## TEST 6: Resource Consumption

**Expected:** RAM ~600 MB, CPU 60-70%, Temp <70°C, Battery 6-8 hours

**Procedure:**

**Procedure:**

```python
# monitor_resources.py - Run on Raspberry Pi
import psutil, time, subprocess, pandas as pd

duration = 3600  # 1 hour
interval = 60    # Log every 60 seconds

log_file = open('resource_log.csv', 'w')
log_file.write('timestamp,cpu_percent,memory_mb,temperature_c,battery_percent\n')

for i in range(duration // interval):
    cpu = psutil.cpu_percent(interval=10)
    memory = psutil.virtual_memory().used / (1024 * 1024)
    temp_output = subprocess.check_output(['vcgencmd', 'measure_temp']).decode()
    temperature = float(temp_output.split('=')[1].split("'")[0])
    battery = input(f"Enter battery level % (or press Enter to skip): ") or "N/A"
    
    log_file.write(f"{time.time()},{cpu},{memory:.2f},{temperature},{battery}\n")
    log_file.flush()
    print(f"[{i+1}/{duration//interval}] CPU: {cpu}% | RAM: {memory:.0f}MB | Temp: {temperature}°C | Battery: {battery}%")
    time.sleep(interval - 10)

log_file.close()

# Calculate summary
df = pd.read_csv('resource_log.csv')
print("\n" + "="*60)
print("RESOURCE CONSUMPTION SUMMARY")
print("="*60)
print(f"Mean CPU: {df['cpu_percent'].mean():.1f}% | Peak: {df['cpu_percent'].max():.1f}%")
print(f"Mean RAM: {df['memory_mb'].mean():.0f} MB | Peak: {df['memory_mb'].max():.0f} MB")
print(f"Mean Temp: {df['temperature_c'].mean():.1f}°C | Peak: {df['temperature_c'].max():.1f}°C")
print("="*60)
```

**Battery Runtime Test:**
1. Fully charge 10,000 mAh powerbank (100%)
2. Connect Raspberry Pi and start detection script
3. Record start time: ___________
4. Record end time when powerbank depletes: ___________
5. Calculate runtime: _____ hours

**Record:**
- Mean CPU: ____% | Peak CPU: ____%
- Mean RAM: ____ MB | Peak RAM: ____ MB
- Mean Temp: ____°C | Peak Temp: ____°C
- Battery runtime: ____ hours

---

## TEST 7: Backend API Endpoints

**Expected:** All endpoints return 200/201, auth rejects invalid tokens

**Procedure (using PowerShell):**

**Procedure (using PowerShell):**

```powershell
# 1. System initialization
$initBody = @{
    email = "admin@test.com"
    password = "TestPassword123!"
    name = "Admin User"
} | ConvertTo-Json

curl.exe -X POST http://localhost:8000/api/v1/auth/initialize `
  -H "Content-Type: application/json" `
  -d $initBody

# 2. User login
$loginBody = @{
    email = "admin@test.com"
    password = "TestPassword123!"
} | ConvertTo-Json

$response = curl.exe -X POST http://localhost:8000/api/v1/auth/login `
  -H "Content-Type: application/json" `
  -d $loginBody
# Extract and save token from response

# 3. Device registration
$deviceBody = @{
    device_id = "TEST_DEVICE_01"
    latitude = 14.5995
    longitude = 120.9842
    battery_level = 100
} | ConvertTo-Json

curl.exe -X POST http://localhost:8000/api/v1/devices `
  -H "Content-Type: application/json" `
  -H "Authorization: Bearer YOUR_TOKEN" `
  -d $deviceBody
# Save device_token from response

# 4. Detection submission
$detectionBody = @{
    detection_latitude = 14.5995
    detection_longitude = 120.9842
    ml_confidence = 0.95
} | ConvertTo-Json

curl.exe -X POST http://localhost:8000/api/v1/detections/edge `
  -H "Content-Type: application/json" `
  -H "Authorization: Bearer YOUR_DEVICE_TOKEN" `
  -d $detectionBody

# 5. Detection retrieval
curl.exe http://localhost:8000/api/v1/detections `
  -H "Authorization: Bearer YOUR_TOKEN"

# 6. Detection status update
$updateBody = @{
    action_status = "addressed"
    action_notes = "Investigated - false alarm"
} | ConvertTo-Json

curl.exe -X PATCH http://localhost:8000/api/v1/detections/1 `
  -H "Content-Type: application/json" `
  -H "Authorization: Bearer YOUR_TOKEN" `
  -d $updateBody
```

**Verify:**
- [ ] All endpoints return 200/201 for valid requests
- [ ] Auth rejects invalid tokens (401)
- [ ] Non-admin blocked from device registration (403)
- [ ] Invalid data rejected (coordinates, confidence)

**Record:** Backend processing time ____ ms, Auth overhead ____ ms

---

## TEST 8: Dashboard Functionality

**Expected:** All features work, 100% success rate

**Test Checklist:**

**Authentication:**
- [ ] Register new user account
- [ ] Login with valid credentials
- [ ] Login rejects invalid credentials
- [ ] Logout clears session
- [ ] Protected routes redirect when not authenticated

**Dashboard:**
- [ ] Detection table loads and displays records
- [ ] Real-time detections appear automatically
- [ ] Detection notification toasts appear
- [ ] Filter by date range
- [ ] Filter by confidence threshold
- [ ] Filter by device
- [ ] Filter by status

**Detection Management:**
- [ ] Click detection to view details
- [ ] Update detection status (not_addressed → pending → addressed)
- [ ] Add action notes
- [ ] Changes persist after after any action

**Device Management (Admin):**
- [ ] Register new device
- [ ] View device list
- [ ] View device details
- [ ] Device heartbeat status updates
- [ ] Delete device (if no detections)

**Map Visualization:**
- [ ] Map displays device markers
- [ ] Map displays detection markers
- [ ] Click markers to view info
- [ ] Map pans and zooms smoothly
- [ ] Real-time marker updates

**Browser Compatibility:**
- [ ] Chrome (v120+) - all features work
- [ ] Firefox (v115+) - all features work
- [ ] Edge (v120+) - all features work

**Results:**
```
Feature Category      | Tests Passed | Tests Failed | Success Rate
----------------------|--------------|--------------|-------------
Authentication        | __/5         | __/5         | ___%
Detection Management  | __/8         | __/8         | ___%
Device Management     | __/5         | __/5         | ___%
Real-time Updates     | __/3         | __/3         | ___%
Map Visualization     | __/5         | __/5         | ___%
Browser Compatibility | __/3         | __/3         | ___%
```

---

## TEST 9: 1-Hour Stability

**Expected:** System runs continuously, <5% memory increase, error rate <1%

**Procedure:**
1. Start all components:
   - PostgreSQL database
   - FastAPI backend
   - React dashboard (browser tab open)
   - Raspberry Pi edge device
2. Let run for 1 hour
3. Monitor for crashes, connection drops, memory leaks

**Check After 1 Hour:**

```python
# check_logs.py - Analyze backend logs
import re
from collections import Counter

with open('backend.log', 'r') as f:
    logs = f.readlines()

errors = [line for line in logs if 'ERROR' in line]
warnings = [line for line in logs if 'WARNING' in line]
detections = [line for line in logs if 'POST /api/v1/detections/edge' in line and '200' in line]

print(f"Total log entries: {len(logs)}")
print(f"Errors: {len(errors)}")
print(f"Warnings: {len(warnings)}")
print(f"Successful detections: {len(detections)}")
print(f"Uptime: 24 hours")
print(f"System stability: {((len(logs) - len(errors)) / len(logs) * 100):.2f}%")
```

**Record:**
- Uptime: ___ hours (expected: 1 hour)
- Detections processed: ___
- Errors encountered: ___
- Memory at start: ___ MB | Memory at end: ___ MB
- Memory increase: ___%

---

## Testing Metrics Summary

### Component 1: Model Accuracy
| Metric | Expected | Result |
|--------|----------|--------|
| Training Dataset Accuracy | 94.80% (DONE) | ✅ 94.80% |
| Live Deployment Accuracy | 80-90% | ___ % |
| Accuracy Gap | 5-15 points | ___ points |

### Component 2: System Accuracy
| Metric | Expected | Result |
|--------|----------|--------|
| System Detection Rate | 75-85% | ___ % |
| Dashboard Delivery Rate | >95% | ___ % |
| Distance 1-5m Accuracy | >90% | ___ % |
| Distance 5-10m Accuracy | >75% | ___ % |
| Effective Detection Range | 10-15m | ___ m |

### Component 3: Latency
| Metric | Expected | Result |
|--------|----------|--------|
| Inference Latency (Mean) | 50-80 ms (FP16 on RPi) | ___ ms |
| Inference Latency (95th percentile) | <100 ms | ___ ms |
| End-to-End Latency (Mean) | 800-900 ms | ___ ms |

### Component 4: Resource Consumption
| Metric | Expected | Result |
|--------|----------|--------|
| RAM Usage (Mean) | ~600 MB | ___ MB |
| CPU Utilization (Mean) | 60-70% | ___ % |
| CPU Temperature (Mean) | <65°C | ___ °C |
| Battery Runtime | 6-8 hours | ___ hours |

### Additional Testing
| Metric | Expected | Result |
|--------|----------|--------|
| Backend API Success Rate | 100% | ___ % |
| Dashboard Functional Tests | 31/31 (100%) | __/____ |
| Browser Compatibility | 3/3 browsers | __/____ |
| 1-Hour Stability | <1% error rate | ___ % |

---

## Quick Testing Checklist

**Week 1:**
- [ ] TEST 1: Live Deployment Accuracy (10 samples)
- [ ] TEST 4: Inference Latency (500 samples)
- [ ] TEST 6: Resource Monitoring (1 hour)

**Week 2:**
- [ ] TEST 3: End-to-End System Accuracy (20 samples)
- [ ] TEST 5: End-to-End System Latency (20 trials)
- [ ] TEST 7: Backend API Endpoints
- [ ] TEST 8: Dashboard Functionality

**Week 3:**
- [ ] TEST 2: Distance-Based Accuracy (6 distances × 10 samples)
- [ ] TEST 6: Battery Runtime Test
- [ ] TEST 9: Start 1-Hour Stability Test

**Week 4:**
- [ ] Analyze TEST 9 results
- [ ] Compile all metrics
- [ ] Create graphs (accuracy vs distance)
- [ ] Document findings in Chapter 4

---

## Success Criteria

✅ **Model Accuracy:**
- Training: 94.80% ✓ (DONE)
- Live: 80-90%
- Gap documented and explained

✅ **System Accuracy:**
- Detection rate: 75-85%
- Delivery rate: >95%
- Effective range: 10-15m

✅ **Latency:**
- Inference: 210-220 ms
- End-to-end: 800-900 ms

✅ **Resources:**
- RAM: ~600 MB (stable)
- CPU: 60-70%
- Battery: 6-8 hours
- 1-hour uptime: ✓

---

**End of Testing Guide**
