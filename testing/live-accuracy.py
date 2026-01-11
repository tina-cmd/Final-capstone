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