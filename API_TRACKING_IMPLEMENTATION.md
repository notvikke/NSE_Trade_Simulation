# API Ping Tracking - Persistent Implementation

## Problem
The API ping counter was showing 0 even though the AI had been pinged multiple times. This was because the counter was stored in memory (instance variables) and reset every time the backend restarted.

## Solution
Made the API ping tracking persistent by storing it in the `simulation_state.json` file.

## Changes Made

### 1. Backend - simulation.py
- Added `api_stats` object to the default state with fields:
  - `total_pings`: Total API calls since bot creation
  - `pings_today`: API calls made today (resets daily)
  - `last_ping_time`: ISO timestamp of last API call
  - `last_reset_date`: Date when daily counter was last reset

### 2. Backend - llm.py
- Removed instance variables `self.request_count` and `self.last_request_time`
- Added `_record_api_ping()` helper method that:
  - Checks if daily counter needs reset (new day)
  - Increments both total and daily counters
  - Records timestamp
  - Saves state to disk
- Updated `get_decision()` to:
  - Check daily limit from persistent state
  - Use persistent timestamp for throttling
  - Call `_record_api_ping()` after successful API call
- Updated `get_batch_decisions()` similarly
- Updated `get_stats()` to return data from persistent state

### 3. Frontend - types.ts
- Added `ApiStats` interface
- Added `api_stats` field to `DashboardData`

### 4. Frontend - App.tsx
- Added new "Gemini API Usage" panel showing:
  - Total pings (all time)
  - Today's usage
  - Daily limit
  - Remaining quota (color-coded)
  - Last API call timestamp
  - Visual progress bar

## Benefits
1. **Persistence**: API stats survive backend restarts
2. **Daily Reset**: Automatically resets daily counter at midnight
3. **Visual Monitoring**: Easy to see if API is being overused
4. **Color Coding**: 
   - Green: < 70% quota used
   - Yellow: 70-90% quota used  
   - Red: > 90% quota used

## Testing
After restarting the backend, the API ping count should now persist and increment correctly with each AI call.
