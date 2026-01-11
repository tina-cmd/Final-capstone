#!/usr/bin/env python3
"""
End-to-End Latency Analyzer
Parses console logs from edge device, backend, and frontend to calculate latencies.
Run once for each of 10 chainsaw audio tests, then generates statistics.

Usage:
    1. Run: python3 latency_analyzer.py
    2. Enter timestamps as they appear in console logs
    3. Script calculates all latency components
    4. After 10 tests, generates summary statistics
"""

import json
import os
import statistics
from datetime import datetime
from typing import Optional, Dict, List

# File to store all measurements
MEASUREMENTS_FILE = "latency_measurements.json"

class LatencyAnalyzer:
    """Collects and analyzes latency data from each detection"""
    
    def __init__(self):
        self.measurements = self.load_measurements()
    
    def load_measurements(self) -> List[Dict]:
        """Load existing measurements from file"""
        if os.path.exists(MEASUREMENTS_FILE):
            with open(MEASUREMENTS_FILE, 'r') as f:
                return json.load(f)
        return []
    
    def save_measurements(self):
        """Save measurements to file"""
        with open(MEASUREMENTS_FILE, 'w') as f:
            json.dump(self.measurements, f, indent=2)
    
    def input_timestamp(self, prompt: str) -> float:
        """Get timestamp from user input"""
        while True:
            try:
                value = input(prompt).strip()
                if value.lower() == 'skip':
                    return None
                return float(value)
            except ValueError:
                print("❌ Invalid input. Enter a number (epoch timestamp) or 'skip'")
    
    def collect_test_data(self, test_number: int) -> Optional[Dict]:
        """
        Collect latency durations for one chainsaw audio test.
        Data comes directly from console logs (DURATIONS in ms, not timestamps).
        """
        print(f"\n{'='*70}")
        print(f"TEST #{test_number} - COLLECTING LATENCY DATA")
        print(f"{'='*70}")
        print("\n⚠️  COPY DURATION VALUES FROM YOUR CONSOLE LOGS")
        print("   Example from [LATENCY_DATA - EDGE DEVICE]:")
        print("   INFERENCE_MS=34.50")
        print("   Enter: 34.50\n")
        
        # Edge Device Latencies
        print("[EDGE DEVICE - from [LATENCY_DATA - EDGE DEVICE]]")
        inference_ms = self.input_float("INFERENCE_MS: ")
        if inference_ms is None:
            print("⏭️  Skipped")
            return None
        
        accumulation_ms = self.input_float("ACCUMULATION_MS: ")
        edge_total_ms = self.input_float("EDGE_TOTAL_MS: ")
        
        # Backend Latencies
        print("\n[BACKEND - from [LATENCY_DATA - BACKEND]]")
        backend_processing_ms = self.input_float("BACKEND_PROCESSING_MS: ")
        
        # Frontend Latencies
        print("\n[FRONTEND - from [LATENCY_DATA - FRONTEND]]")
        frontend_render_ms = self.input_float("FRONTEND_RENDER_MS: ")
        backend_to_display_ms = self.input_float("BACKEND_TO_DISPLAY_MS: ")
        
        # Compile measurement
        measurement = {
            'test_number': test_number,
            'timestamp_recorded': datetime.now().isoformat(),
            
            # All values in milliseconds
            'inference_ms': inference_ms,
            'accumulation_ms': accumulation_ms,
            'edge_total_ms': edge_total_ms,
            'backend_processing_ms': backend_processing_ms,
            'frontend_render_ms': frontend_render_ms,
            'backend_to_display_ms': backend_to_display_ms,
        }
        
        return measurement
    
    def input_float(self, prompt: str) -> Optional[float]:
        """Get float value from user input"""
        while True:
            try:
                value = input(prompt).strip()
                if value.lower() == 'skip' or value == '':
                    return None
                return float(value)
            except ValueError:
                print("❌ Invalid input. Enter a number or 'skip'")
    
    def calculate_latencies(self, measurement: Dict) -> Dict:
        """Calculate total latencies from component durations"""
        latencies = {
            'test_number': measurement['test_number'],
        }
        
        # Copy individual component latencies
        if measurement.get('inference_ms'):
            latencies['inference_ms'] = measurement['inference_ms']
        
        if measurement.get('accumulation_ms'):
            latencies['accumulation_ms'] = measurement['accumulation_ms']
        
        if measurement.get('edge_total_ms'):
            latencies['edge_total_ms'] = measurement['edge_total_ms']
        
        if measurement.get('backend_processing_ms'):
            latencies['backend_processing_ms'] = measurement['backend_processing_ms']
        
        if measurement.get('frontend_render_ms'):
            latencies['frontend_render_ms'] = measurement['frontend_render_ms']
        
        if measurement.get('backend_to_display_ms'):
            latencies['backend_to_display_ms'] = measurement['backend_to_display_ms']
        
        # Calculate totals by adding durations
        # Total to backend = edge + backend processing
        if measurement.get('edge_total_ms') and measurement.get('backend_processing_ms'):
            latencies['total_to_backend_ms'] = (
                measurement['edge_total_ms'] + 
                measurement['backend_processing_ms']
            )
        
        # Total E2E latency = edge + backend processing + backend_to_display
        # backend_to_display includes: network (backend→frontend) + frontend render
        if (measurement.get('edge_total_ms') and 
            measurement.get('backend_processing_ms') and 
            measurement.get('backend_to_display_ms')):
            latencies['total_e2e_ms'] = (
                measurement['edge_total_ms'] + 
                measurement['backend_processing_ms'] + 
                measurement['backend_to_display_ms']
            )
        
        return latencies
    
    def print_measurement_summary(self, measurement: Dict, latencies: Dict):
        """Print summary for single measurement"""
        print(f"\n{'='*70}")
        print(f"TEST #{measurement['test_number']} - LATENCY BREAKDOWN")
        print(f"{'='*70}")
        
        # Edge Device Components
        print("\n📱 EDGE DEVICE (Raspberry Pi 4)")
        print(f"{'─'*70}")
        if 'inference_ms' in latencies:
            print(f"  Inference (TFLite):      {latencies['inference_ms']:>8.1f} ms")
        if 'accumulation_ms' in latencies:
            print(f"  Accumulation Window:     {latencies['accumulation_ms']:>8.1f} ms")
        if 'edge_total_ms' in latencies:
            print(f"  Edge Total:              {latencies['edge_total_ms']:>8.1f} ms")
            print(f"{'─'*70}")
            print(f"  Edge Subtotal:           {latencies['edge_total_ms']:>8.1f} ms  ⏱️")
        
        # Backend Components
        print(f"\n🖥️  BACKEND SERVER (FastAPI)")
        print(f"{'─'*70}")
        if 'backend_processing_ms' in latencies:
            print(f"  Database + Processing:   {latencies['backend_processing_ms']:>8.1f} ms")
            print(f"{'─'*70}")
            print(f"  Backend Subtotal:        {latencies['backend_processing_ms']:>8.1f} ms  ⏱️")
        
        # Backend to Display (includes network + frontend)
        if 'backend_to_display_ms' in latencies:
            print(f"\n🌐 BACKEND → DISPLAY (Network + Frontend)")
            print(f"{'─'*70}")
            print(f"  Backend → Map Display:   {latencies['backend_to_display_ms']:>8.1f} ms")
            if 'frontend_render_ms' in latencies:
                print(f"  (Frontend Render Only:   {latencies['frontend_render_ms']:>8.1f} ms)")
            print(f"{'─'*70}")
            print(f"  Backend→Display Total:   {latencies['backend_to_display_ms']:>8.1f} ms  ⏱️")
        
        # Totals
        print(f"\n{'='*70}")
        print("📊 END-TO-END TOTALS")
        print(f"{'='*70}")
        if 'total_to_backend_ms' in latencies:
            print(f"  Edge → Backend:          {latencies['total_to_backend_ms']:>8.1f} ms  ({latencies['total_to_backend_ms']/1000:.3f}s)")
        if 'total_e2e_ms' in latencies:
            print(f"  Edge → Map Display:      {latencies['total_e2e_ms']:>8.1f} ms  ({latencies['total_e2e_ms']/1000:.3f}s)")
        print(f"{'='*70}")
    
    def calculate_statistics(self) -> Dict:
        """Calculate statistics across all measurements"""
        if not self.measurements:
            return None
        
        stats = {}
        
        # Extract all latency values
        all_latencies = {}
        for measurement in self.measurements:
            latencies = self.calculate_latencies(measurement)
            for key, value in latencies.items():
                if key != 'test_number' and value is not None:
                    if key not in all_latencies:
                        all_latencies[key] = []
                    all_latencies[key].append(value)
        
        # Calculate statistics for each latency component
        for component, values in all_latencies.items():
            if len(values) > 0:
                stats[component] = {
                    'count': len(values),
                    'mean': statistics.mean(values),
                    'min': min(values),
                    'max': max(values),
                    'range': max(values) - min(values),
                    'stdev': statistics.stdev(values) if len(values) > 1 else 0,
                    'median': statistics.median(values),
                }
        
        return stats
    
    def print_statistics(self):
        """Print statistics across all measurements"""
        stats = self.calculate_statistics()
        
        if not stats:
            print("\n❌ No measurements to analyze yet")
            return
        
        num_tests = len(self.measurements)
        print(f"\n{'='*70}")
        print(f"📊 LATENCY STATISTICS - {num_tests} TESTS")
        print(f"{'='*70}\n")
        
        # Component breakdown table
        print(f"{'Component':<25} {'Mean':<12} {'Min':<12} {'Max':<12} {'±Stdev':<12}")
        print(f"{'-'*70}")
        
        # Order components logically
        component_order = [
            'inference_ms',
            'accumulation_ms', 
            'edge_total_ms',
            'backend_processing_ms',
            'backend_to_display_ms',
            'frontend_render_ms',
            'total_to_backend_ms',
            'total_e2e_ms'
        ]
        
        component_labels = {
            'inference_ms': '📱 Inference (TFLite)',
            'accumulation_ms': '📱 Accumulation',
            'edge_total_ms': '📱 Edge Total',
            'backend_processing_ms': '🖥️  Backend Processing',
            'backend_to_display_ms': '🌐 Backend→Display',
            'frontend_render_ms': '🌐 Frontend Render Only',
            'total_to_backend_ms': '🎯 TOTAL (Edge→Backend)',
            'total_e2e_ms': '🎯 TOTAL (Edge→Display)'
        }
        
        for component in component_order:
            if component in stats:
                s = stats[component]
                label = component_labels.get(component, component)
                print(f"{label:<25} {s['mean']:>10.1f}  {s['min']:>10.1f}  {s['max']:>10.1f}  {s['stdev']:>10.1f}")
        
        # Detailed summary
        print(f"\n{'='*70}")
        print("🎯 END-TO-END SYSTEM PERFORMANCE")
        print(f"{'='*70}")
        
        if 'total_to_backend_ms' in stats:
            s = stats['total_to_backend_ms']
            print(f"\n✅ Edge → Backend (Detection Confirmed → DB Stored)")
            print(f"{'─'*70}")
            print(f"   Mean:    {s['mean']:>8.1f} ms  ({s['mean']/1000:.3f}s)")
            print(f"   Median:  {s['median']:>8.1f} ms  ({s['median']/1000:.3f}s)")
            print(f"   Min:     {s['min']:>8.1f} ms  ({s['min']/1000:.3f}s)")
            print(f"   Max:     {s['max']:>8.1f} ms  ({s['max']/1000:.3f}s)")
            print(f"   Range:   {s['range']:>8.1f} ms")
            print(f"   Stdev:   {s['stdev']:>8.1f} ms")
        
        if 'total_e2e_ms' in stats:
            s = stats['total_e2e_ms']
            print(f"\n✅ Edge → Map Display (Detection Confirmed → Map Display)")
            print(f"{'─'*70}")
            print(f"   Mean:    {s['mean']:>8.1f} ms  ({s['mean']/1000:.3f}s)")
            print(f"   Median:  {s['median']:>8.1f} ms  ({s['median']/1000:.3f}s)")
            print(f"   Min:     {s['min']:>8.1f} ms  ({s['min']/1000:.3f}s)")
            print(f"   Max:     {s['max']:>8.1f} ms  ({s['max']/1000:.3f}s)")
            print(f"   Range:   {s['range']:>8.1f} ms")
            print(f"   Stdev:   {s['stdev']:>8.1f} ms")
        
        # Percentage breakdown
        print(f"\n{'='*70}")
        print("📈 COMPONENT CONTRIBUTION (% of Total)")
        print(f"{'='*70}")
        
        if 'total_to_backend_ms' in stats:
            total_mean = stats['total_to_backend_ms']['mean']
            
            print(f"\nBreakdown of Edge → Backend ({total_mean:.1f}ms):")
            print(f"{'─'*70}")
            
            if 'edge_total_ms' in stats:
                edge_pct = (stats['edge_total_ms']['mean'] / total_mean) * 100
                edge_ms = stats['edge_total_ms']['mean']
                bar_length = int(edge_pct / 2)  # Scale to 50 chars max
                bar = '█' * bar_length
                print(f"  📱 Edge Device:      {edge_pct:>5.1f}%  ({edge_ms:>6.1f}ms)  {bar}")
            
            if 'backend_processing_ms' in stats:
                backend_pct = (stats['backend_processing_ms']['mean'] / total_mean) * 100
                backend_ms = stats['backend_processing_ms']['mean']
                bar_length = int(backend_pct / 2)
                bar = '█' * bar_length
                print(f"  🖥️  Backend Process:  {backend_pct:>5.1f}%  ({backend_ms:>6.1f}ms)  {bar}")
        
        if 'total_e2e_ms' in stats and 'backend_to_display_ms' in stats:
            total_mean = stats['total_e2e_ms']['mean']
            backend_to_display_pct = (stats['backend_to_display_ms']['mean'] / total_mean) * 100
            backend_to_display_ms = stats['backend_to_display_ms']['mean']
            
            print(f"\nBackend→Display contribution to full E2E ({total_mean:.1f}ms):")
            print(f"{'─'*70}")
            bar_length = int(backend_to_display_pct / 2)
            bar = '█' * bar_length
            print(f"  🌐 Backend→Display:  {backend_to_display_pct:>5.1f}%  ({backend_to_display_ms:>6.1f}ms)  {bar}")
        
        print(f"\n{'='*70}\n")
    
    def run_interactive(self):
        """Run interactive collection mode"""
        print(f"\n{'='*70}")
        print("END-TO-END LATENCY ANALYZER")
        print(f"{'='*70}")
        print(f"\nCurrent measurements: {len(self.measurements)}/10")
        
        print("\nOptions:")
        print("  1. Add new test measurement")
        print("  2. View statistics")
        print("  3. Clear all measurements")
        print("  4. Exit")
        
        choice = input("\nSelect option (1-4): ").strip()
        
        if choice == '1':
            test_num = len(self.measurements) + 1
            if test_num > 10:
                print("⚠️  Already have 10 measurements. View statistics or clear to start over.")
                return
            
            measurement = self.collect_test_data(test_num)
            if measurement:
                latencies = self.calculate_latencies(measurement)
                self.print_measurement_summary(measurement, latencies)
                
                self.measurements.append(measurement)
                self.save_measurements()
                print(f"✅ Saved Test #{test_num}")
                
                if len(self.measurements) == 10:
                    print("\n🎉 All 10 tests completed! Run again to view final statistics.")
        
        elif choice == '2':
            self.print_statistics()
        
        elif choice == '3':
            confirm = input("⚠️  Clear all measurements? (y/N): ").strip().lower()
            if confirm == 'y':
                self.measurements = []
                self.save_measurements()
                print("✅ Cleared all measurements")
        
        elif choice == '4':
            print("Goodbye!")
            return False
        
        return True

def main():
    """Main entry point"""
    analyzer = LatencyAnalyzer()
    
    try:
        while True:
            if not analyzer.run_interactive():
                break
            print("\n" + "="*70)
    
    except KeyboardInterrupt:
        print("\n\nExiting...")

if __name__ == "__main__":
    main()
