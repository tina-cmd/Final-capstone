#!/usr/bin/env python3
"""
Backend Latency Logging for FastAPI
Add this to your detections router to log T8 and T9 timestamps.
"""

import time
import logging

logger = logging.getLogger(__name__)

# Example addition to your detections endpoint
# Add these lines when receiving a detection:

def log_backend_latency(t6_api_send: float, device_id: str, confidence: float):
    """
    Log backend latency metrics.
    Place this after receiving detection from edge device.
    """
    
    # T8: Backend receives request
    t8_backend_receive = time.time()
    
    # Calculate network latency
    network_latency_ms = (t8_backend_receive - t6_api_send) * 1000
    
    # T9: Processing (simulate or measure actual processing time)
    # This would be at the end of your processing logic
    # t9_backend_process_end = time.time()
    # backend_processing_ms = (t9_backend_process_end - t8_backend_receive) * 1000
    
    # Print for console capture
    print(f"\n[LATENCY_DATA]")
    print(f"T6_API_SEND={t6_api_send}")
    print(f"T8_BACKEND_RECEIVE={t8_backend_receive}")
    # print(f"T9_BACKEND_PROCESS_END={t9_backend_process_end}")
    
    print(f"\n[BACKEND] ✅ Detection received from {device_id}")
    print(f"  Confidence: {confidence:.4f}")
    print(f"  Network Latency: {network_latency_ms:.1f}ms")

