#!/usr/bin/env python3
"""
Latency Timer - Records audio playback timestamps for latency testing

This script displays timestamps in the same format as the frontend (HH:MM:SS:mmm)
to make it easy to calculate end-to-end system latency.

Usage:
1. Run this script
2. Press ENTER when you start playing chainsaw audio
3. Check frontend console logs for [SSE DETECTION RECEIVED] timestamp
4. Calculate latency: Frontend timestamp - Audio start timestamp

The script will automatically calculate and display the latency when you
provide the frontend detection time.
"""

import time
from datetime import datetime
import sys

def format_timestamp(dt=None):
    """
    Format timestamp as HH:MM:SS:mmm (same as frontend)
    
    Args:
        dt: datetime object (uses current time if None)
    
    Returns:
        String in format HH:MM:SS:mmm
    """
    if dt is None:
        dt = datetime.now()
    
    hours = dt.hour
    minutes = dt.minute
    seconds = dt.second
    milliseconds = dt.microsecond // 1000
    
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}:{milliseconds:03d}"

def parse_timestamp(time_str):
    """
    Parse HH:MM:SS:mmm format back to components
    
    Args:
        time_str: String in format HH:MM:SS:mmm
    
    Returns:
        Tuple of (hours, minutes, seconds, milliseconds)
    """
    try:
        parts = time_str.split(':')
        if len(parts) != 4:
            raise ValueError("Invalid format")
        
        hours = int(parts[0])
        minutes = int(parts[1])
        seconds = int(parts[2])
        milliseconds = int(parts[3])
        
        return hours, minutes, seconds, milliseconds
    except:
        return None

def timestamp_to_ms(hours, minutes, seconds, milliseconds):
    """Convert timestamp components to total milliseconds since midnight"""
    return (hours * 3600000) + (minutes * 60000) + (seconds * 1000) + milliseconds

def ms_to_readable(ms):
    """Convert milliseconds to readable format"""
    seconds = ms / 1000
    if seconds < 1:
        return f"{ms}ms"
    elif seconds < 60:
        return f"{seconds:.3f}s ({ms}ms)"
    else:
        mins = int(seconds // 60)
        secs = seconds % 60
        return f"{mins}m {secs:.3f}s ({ms}ms)"

def calculate_latency(start_time_str, end_time_str):
    """
    Calculate latency between two timestamps
    
    Args:
        start_time_str: Audio start time (HH:MM:SS:mmm)
        end_time_str: Detection received time (HH:MM:SS:mmm)
    
    Returns:
        Latency in milliseconds, or None if invalid
    """
    start = parse_timestamp(start_time_str)
    end = parse_timestamp(end_time_str)
    
    if start is None or end is None:
        return None
    
    start_ms = timestamp_to_ms(*start)
    end_ms = timestamp_to_ms(*end)
    
    latency = end_ms - start_ms
    
    # Handle case where detection happens after midnight (rare)
    if latency < 0:
        latency += 24 * 3600000  # Add 24 hours in milliseconds
    
    return latency

def main():
    """Main interactive loop"""
    print("="*80)
    print("LATENCY TIMER - Audio Playback Timestamp Recorder")
    print("="*80)
    print("Format: HH:MM:SS:mmm (same as frontend console logs)")
    print("\nInstructions:")
    print("1. Press ENTER when you START playing chainsaw audio")
    print("2. Check frontend browser console for [SSE DETECTION RECEIVED] timestamp")
    print("3. Enter that timestamp here to calculate latency")
    print("4. Type 'quit' to exit")
    print("="*80)
    print()
    
    test_number = 1
    latency_results = []
    
    try:
        while True:
            print(f"\n{'─'*80}")
            print(f"TEST #{test_number}")
            print(f"{'─'*80}")
            
            # Wait for user to press ENTER when audio starts
            input("Press ENTER when you START playing audio... ")
            
            # Record the exact timestamp
            audio_start_dt = datetime.now()
            audio_start_time = format_timestamp(audio_start_dt)
            audio_start_epoch = audio_start_dt.timestamp() * 1000  # Convert to milliseconds
            
            print(f"\n✓ AUDIO STARTED AT: {audio_start_time}")
            print(f"  Unix Timestamp (ms): {int(audio_start_epoch)}")
            print(f"  ISO Format: {audio_start_dt.isoformat()}")
            print()
            print("Now wait for detection to appear in frontend...")
            print("Check browser console for: [SSE DETECTION RECEIVED] timestamp")
            print()
            
            # Get frontend detection time
            while True:
                frontend_time = input("Enter frontend detection time (HH:MM:SS:mmm) or 'skip' to start new test: ").strip()
                
                if frontend_time.lower() == 'skip':
                    print("Skipping latency calculation...")
                    break
                
                if frontend_time.lower() == 'quit':
                    print("\nExiting...")
                    sys.exit(0)
                
                # Validate format
                if parse_timestamp(frontend_time) is None:
                    print("❌ Invalid format! Use HH:MM:SS:mmm (e.g., 14:30:45:123)")
                    continue
                
                # Calculate latency
                latency_ms = calculate_latency(audio_start_time, frontend_time)
                
                if latency_ms is None:
                    print("❌ Error calculating latency")
                    continue
                
                latency_readable = ms_to_readable(latency_ms)
                
                print()
                print("="*80)
                print("LATENCY RESULTS")
                print("="*80)
                print(f"Audio Started:        {audio_start_time}")
                print(f"Detection Received:   {frontend_time}")
                print(f"Total Latency:        {latency_readable}")
                print("="*80)
                
                # Store result
                latency_results.append({
                    'test': test_number,
                    'audio_start': audio_start_time,
                    'detection_received': frontend_time,
                    'latency_ms': latency_ms
                })
                
                break
            
            test_number += 1
            
            # Ask if user wants to continue
            continue_test = input("\nStart another test? (y/n): ").strip().lower()
            if continue_test != 'y':
                break
    
    except KeyboardInterrupt:
        print("\n\nInterrupted by user...")
    
    # Print summary if we have results
    if latency_results:
        print("\n" + "="*80)
        print("LATENCY SUMMARY")
        print("="*80)
        print(f"{'Test':<8} {'Audio Start':<15} {'Detection':<15} {'Latency':<20}")
        print("─"*80)
        
        for result in latency_results:
            latency_str = ms_to_readable(result['latency_ms'])
            print(f"#{result['test']:<7} {result['audio_start']:<15} {result['detection_received']:<15} {latency_str:<20}")
        
        # Calculate statistics
        latencies = [r['latency_ms'] for r in latency_results]
        avg_latency = sum(latencies) / len(latencies)
        min_latency = min(latencies)
        max_latency = max(latencies)
        
        print("─"*80)
        print(f"Tests Run: {len(latency_results)}")
        print(f"Average Latency: {ms_to_readable(avg_latency)}")
        print(f"Min Latency: {ms_to_readable(min_latency)}")
        print(f"Max Latency: {ms_to_readable(max_latency)}")
        print("="*80)
        
        # Save to file
        timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"latency_test_{timestamp_str}.txt"
        
        with open(filename, 'w') as f:
            f.write("LATENCY TEST RESULTS\n")
            f.write("="*80 + "\n")
            f.write(f"Test Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("="*80 + "\n\n")
            
            f.write(f"{'Test':<8} {'Audio Start':<15} {'Detection':<15} {'Latency':<20}\n")
            f.write("─"*80 + "\n")
            
            for result in latency_results:
                latency_str = ms_to_readable(result['latency_ms'])
                f.write(f"#{result['test']:<7} {result['audio_start']:<15} {result['detection_received']:<15} {latency_str:<20}\n")
            
            f.write("─"*80 + "\n")
            f.write(f"Tests Run: {len(latency_results)}\n")
            f.write(f"Average Latency: {ms_to_readable(avg_latency)}\n")
            f.write(f"Min Latency: {ms_to_readable(min_latency)}\n")
            f.write(f"Max Latency: {ms_to_readable(max_latency)}\n")
            f.write("="*80 + "\n")
        
        print(f"\n✓ Results saved to: {filename}")
    
    print("\nThank you for testing!")

if __name__ == "__main__":
    main()
