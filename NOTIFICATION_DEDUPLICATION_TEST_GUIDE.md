# Notification Deduplication Testing Guide

## Overview
This guide provides step-by-step instructions to verify that the duplicate notification bug has been fixed. The system should now show exactly 2 notifications for 2 detections, not 4-6.

## Implementation Summary

### Root Cause
- **Backend broadcaster**: Sending multiple events per single detection
  - `detection:insert` when detection created
  - `device:update` when device location updated from same detection
- **Frontend handler**: Processing all events without deduplication
  - Result: 2-3 notifications per detection

### Solution Implemented

**Backend Layer (3 modifications):**
1. **EventBroadcaster** (`app/event_broadcaster.py`)
   - Added `_recent_events` dict tracking event keys with timestamps
   - Added `_should_broadcast()` method checking `{type}:{action}:{entity_id}` within 500ms window
   - Returns `False` if duplicate found, updates timestamp if new
   - Cleans up old entries when dict exceeds 500 items

2. **Detection Insert** (`app/routers/detections.py` line 287)
   - Passes `entity_id=detection_response.id` to broadcaster
   - Enables backend dedup for detection events

3. **Device Update** (`app/routers/detections.py` line 312)
   - Passes `entity_id=hash(device_id) % 2147483647` to broadcaster
   - Enables backend dedup for device update events

**Frontend Layer:**
1. **Live Map SSE Handler** (`src/components/live-map.tsx` lines 256-400)
   - Added `recentEventsRef` Map tracking `{type}:${action}:${id}` with timestamp
   - Added `DEDUP_WINDOW_MS = 500` constant
   - Checks timestamp, skips processing if duplicate within 500ms
   - Cleans up old entries when exceeds 100 items

2. **Devices Page SSE Handler** (`src/pages/devices.tsx` lines 51-107)
   - Same dedup logic as live-map for consistency
   - Prevents duplicate data refreshes from multiple events

## Testing Procedure

### Test 1: Visual Notification Count (Primary)

**Objective:** Verify 2 detections produce exactly 2 pop-up notifications

**Steps:**
1. Open browser DevTools (F12)
2. Go to **Console** tab
3. Filter for: `[DEDUP]` to see skipped duplicates
4. Open the application to Live Map page
5. Trigger 2 detections (edge device with chainsaw audio or test script)
6. **Expected outcome:**
   - See 2 pop-up notifications (one per detection)
   - See 2-4 `[DEDUP]` messages in console for skipped events
   - Cluster shows 2 detections, no duplicates

**Success Criteria:**
- ✅ Exactly 2 notifications appear
- ✅ No duplicate detection markers on map
- ✅ Console shows `[DEDUP]` skips for device:update events

### Test 2: Event Key Tracking (Debug)

**Objective:** Verify deduplication event keys are correct

**Steps:**
1. Open DevTools Console
2. In console, type: `window.recentEventsRef?.current` (if exposed) or add debug statement
3. Trigger 2 detections
4. Add this to live-map.tsx temporarily to log event keys:
   ```typescript
   console.log(`[DEBUG] Event key: ${eventKey}, Current: ${now}, Last: ${lastProcessed}`)
   ```
5. **Expected output:**
   - Example: `[DEBUG] Event key: detection:insert:5, Current: 1699564800123, Last: 1699564800000`
   - Time difference: ~100-500ms between duplicate events

**Success Criteria:**
- ✅ Event keys follow format: `{type}:{action}:{id}`
- ✅ Second event within same key shows time difference < 500ms

### Test 3: Backend Broadcaster Dedup (Advanced)

**Objective:** Verify backend is filtering events

**Steps:**
1. Add debug logging to `EventBroadcaster._should_broadcast()`:
   ```python
   if not should_broadcast:
       print(f"[BACKEND DEDUP] Skipping: {event_key} (within 500ms window)")
   ```
2. Run edge device with 2 detections
3. Check backend console output
4. **Expected output:**
   - 1st detection:insert → broadcasts (new)
   - 1st device:update → **skipped** (same entity within 500ms)
   - 2nd detection:insert → broadcasts (new)
   - 2nd device:update → **skipped** (same entity within 500ms)

**Success Criteria:**
- ✅ Backend dedup prevents device:update broadcasts
- ✅ Detection:insert still broadcasts for each unique detection
- ✅ Total messages: 2 broadcasts (not 4)

### Test 4: Entity ID Verification

**Objective:** Verify entity_id parameters are correctly passed

**Steps:**
1. Add logging in detections.py before broadcaster.broadcast():
   ```python
   print(f"[DEDUP] Broadcasting {event_type} action={action} entity_id={entity_id}")
   ```
2. Trigger 1 detection
3. **Expected output:**
   ```
   [DEDUP] Broadcasting detection action=insert entity_id=5
   [DEDUP] Broadcasting device action=update entity_id=1234567890
   ```

**Success Criteria:**
- ✅ entity_id is provided to broadcaster
- ✅ detection:insert uses detection.id
- ✅ device:update uses hash(device_id)

### Test 5: Cluster Modal Deduplication

**Objective:** Verify cluster modal shows correct detection count

**Steps:**
1. Trigger 2 detections
2. Wait for cluster to form on map
3. Click cluster to open modal
4. **Expected outcome:**
   - Modal shows exactly 2 detection rows
   - No duplicate entries
   - Status and timestamps are correct

**Success Criteria:**
- ✅ Cluster modal displays 2 detections (not 4)
- ✅ Timestamps are accurate
- ✅ Status labels correct ("not_addressed" or "pending")

### Test 6: Status Update Events

**Objective:** Verify status updates don't duplicate

**Steps:**
1. Open Live Map with 1 detection (status: not_addressed)
2. Mark as "pending" in detection modal
3. Check console for `[DEDUP]` messages
4. Mark as "addressed"
5. **Expected outcome:**
   - Exactly 1 SSE event per status change
   - Marker color updates correctly on map
   - Console shows if update was duplicated

**Success Criteria:**
- ✅ Status updates process once (not twice)
- ✅ Map marker reflects correct status
- ✅ No duplicate update events in logs

## Browser Console Commands

### Check Recent Events Map (if exposed)
```javascript
// Log all recent events being tracked
console.table(Array.from(recentEventsRef.current?.entries() || []).map(([k,v]) => ({
  key: k,
  timestamp: new Date(v).toISOString(),
  age: Date.now() - v
})))
```

### Filter Console by Dedup Messages
```
In DevTools Console filter box, type: [DEDUP]
Shows all skipped duplicate events
```

### Monitor Event Count
```javascript
// Add this to live-map.tsx temporarily
let detectionCount = 0
eventSource.onmessage = (event) => {
  const data = JSON.parse(event.data)
  if (data.type === 'detection' && data.action === 'insert') {
    detectionCount++
    console.log(`[DEBUG] Total detections processed: ${detectionCount}`)
  }
  // ... rest of handler
}
```

## Performance Metrics

### Expected Results with Deduplication
| Scenario | Events Sent | Events Processed | Notifications | Dedup Saves |
|----------|-----------|-----------------|--------------|------------|
| 1 detection | 2 | 1 | 1 | 1 (50%) |
| 2 detections | 4 | 2 | 2 | 2 (50%) |
| 3 detections | 6 | 3 | 3 | 3 (50%) |
| 5 detections | 10 | 5 | 5 | 5 (50%) |

**Legend:**
- **Events Sent**: Total events from backend (detection:insert + device:update per detection)
- **Events Processed**: After backend dedup (usually ~50% after device:update filter)
- **Notifications**: Pop-ups shown in frontend (should equal unique detections)
- **Dedup Saves**: Events prevented from duplicate processing

### 500ms Dedup Window Rationale
- Detection to broadcast: ~0-50ms
- Frontend SSE receive: ~50-150ms  
- Duplicate device:update arrives: ~100-300ms after insert
- Window of 500ms safely covers all scenarios with margin

## Troubleshooting

### Issue: Still seeing 4-6 notifications
**Solution:**
1. Check backend is running with new code (restart FastAPI)
2. Check browser cache (hard refresh: Ctrl+Shift+R)
3. Check browser console for `[DEDUP]` messages:
   - If present → backend dedup working, check frontend
   - If absent → backend not sending dedup logs (code not loaded)

### Issue: Console shows [DEDUP] but still 4 notifications
**Solution:**
1. Verify frontend code in live-map.tsx has dedup logic (lines 256-400)
2. Check EventSource connection is using correct stream endpoint
3. Verify `recentEventsRef` is being updated (add console.log)
4. Check if there are multiple event sources connected (old SSE streams)

### Issue: Dedup messages in backend but not frontend
**Solution:**
1. Backend dedup prevents duplicate broadcasts ✅
2. But frontend might have old SSE connection from before deploy
3. Hard refresh browser: Ctrl+Shift+R
4. Close and reopen Live Map page
5. Verify new SSE connection established (EventSource.onopen called)

### Issue: Map cluster shows correct count but notifications are wrong
**Solution:**
1. Notifications use different logic than cluster display
2. Check addDetection() function in live-map.tsx
3. Verify dedup check happens before `setNotifications()`
4. Add guard: `if (exists) return` before notification state update

## Expected Browser Console Output

### Successful Test Run (2 detections)
```
[SSE] Connected to realtime stream
[SSE] Received event: detection:insert #5 from device abc123
[DEDUP] Tracking event: detection:insert:5
[Notification] Detection #5 added to notifications
[SSE] Received event: device:update from device abc123
[DEDUP] Skipping duplicate event: device update abc123
[SSE] Received event: detection:insert #6 from device def456
[DEDUP] Tracking event: detection:insert:6
[Notification] Detection #6 added to notifications
[SSE] Received event: device:update from device def456
[DEDUP] Skipping duplicate event: device update def456
```

### Result: 2 notifications, 2 map markers, 2 [DEDUP] skips ✅

## Live Testing Checklist

- [ ] Backend running with new broadcaster code
- [ ] Frontend deployed with new live-map.tsx code
- [ ] Browser cache cleared (hard refresh)
- [ ] DevTools console open with [DEDUP] filter
- [ ] Edge device ready (or manual detection creation)
- [ ] SSE connection established (EventSource.onopen logged)
- [ ] First detection triggered
  - [ ] 1 pop-up notification appears
  - [ ] Map marker appears
  - [ ] Console shows [DEDUP] for device:update
- [ ] Second detection triggered
  - [ ] 2nd pop-up notification appears
  - [ ] 2nd map marker appears (or cluster shows 2)
  - [ ] Console shows [DEDUP] for device:update
- [ ] Total notifications: 2 (not 4-6) ✅

## Advanced: Network Level Testing

### Using cURL to Simulate Events
```bash
# Monitor SSE stream (requires auth token)
curl -H "Authorization: Bearer YOUR_TOKEN" \
  http://localhost:8000/api/v1/realtime/stream

# Should see event streams like:
# data: {"type":"detection","action":"insert","data":{...}}
```

### Wireshark/Browser Network Tab
1. Open DevTools → Network tab
2. Filter for EventSource (look for /realtime/stream)
3. Select the stream
4. Go to Messages tab
5. Should see:
   - detection:insert events for each detection
   - device:update events (or filtered out by dedup)

## Summary

The deduplication fix operates at 3 layers:

1. **Backend Broadcaster** - Tracks recent events, prevents duplicate broadcasts
2. **Backend Routers** - Pass entity_id to enable broadcaster dedup
3. **Frontend Handler** - Local dedup as safety net and logging

**Expected behavior:** 2 detections = 2 notifications (not 4-6)

Run Test 1 first. If it passes, the fix is working. Tests 2-6 are for verification and debugging.

## Quick Start Test

```
1. Open browser DevTools (F12) → Console tab
2. Search filter: "[DEDUP]"
3. Open app to Live Map
4. Trigger 2 detections with edge device
5. Count pop-up notifications
   ✅ 2 = Success
   ❌ 4+ = Check backend/frontend logs
6. Check console shows 2+ [DEDUP] messages
   ✅ Present = Dedup working
   ❌ Absent = Check code deployed
```
