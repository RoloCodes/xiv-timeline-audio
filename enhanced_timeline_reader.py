"""
Enhanced Timeline Reader with Countdown and Start Audio
Adds encounter start tones and customizable countdown features.
"""

import csv
import asyncio
import time
import os
import sys
import subprocess
import threading
from datetime import datetime, timedelta
from typing import List, Dict, Optional

# Audio support without pygame
try:
  import winsound  # Windows built-in audio
  WINSOUND_AVAILABLE = True
except ImportError:
  WINSOUND_AVAILABLE = False


class TimelineEvent:
  def __init__(self, timestamp: float, name: str, event_type: str = "", duration: Optional[float] = None):
    self.timestamp = timestamp
    self.name = name
    self.event_type = event_type
    self.duration = duration

  def __repr__(self):
    return f"TimelineEvent({self.timestamp}, '{self.name}', '{self.event_type}')"


class EnhancedTimelineReader:
  def __init__(self, csv_file_path: str, audio_folder: str = "audio", countdown_seconds: int = 5):
    self.csv_file_path = csv_file_path
    self.audio_folder = audio_folder
    self.countdown_seconds = countdown_seconds
    self.events: List[TimelineEvent] = []
    self.start_time: Optional[float] = None
    self.running = False
    self.audio_enabled = False
    self.use_beeps = True  # Use simple beeps by default
    self.untargetable_sound_path = None
    self.targetable_sound_path = None
    self.start_sound_path = None

    # Initialize audio
    self.setup_audio()

  def setup_audio(self):
    """Initialize audio system without pygame"""
    if WINSOUND_AVAILABLE:
      self.audio_enabled = True
      print("🔊 Audio system initialized (Windows beeps)")
    else:
      print("🔊 Audio system initialized (ASCII bell)")
      self.audio_enabled = True

    # Check for custom audio files
    self.check_audio_files()

  def check_audio_files(self):
    """Check if custom audio files exist"""
    untargetable_wav = os.path.join(self.audio_folder, "untargetable.wav")
    targetable_wav = os.path.join(self.audio_folder, "targetable.wav")
    start_wav = os.path.join(self.audio_folder, "start.wav")

    if os.path.exists(untargetable_wav) and os.path.exists(targetable_wav):
      self.untargetable_sound_path = untargetable_wav
      self.targetable_sound_path = targetable_wav
      self.use_beeps = False
      print(f"🔊 Found custom audio files in {self.audio_folder}/")
    else:
      print("🔊 Using simple beeps (no custom audio files found)")

    if os.path.exists(start_wav):
      self.start_sound_path = start_wav
      print(f"🔊 Found encounter start sound: {start_wav}")

  def play_audio(self, event_name: str, audio_type: str = "event"):
    """Play audio based on event name using Windows-native methods"""
    if not self.audio_enabled:
      return

    try:
      if audio_type == "countdown":
        self._play_countdown_beep()
        print("🔊 ♪ Countdown")
      elif audio_type == "start":
        if self.start_sound_path:
          self._play_audio_file(self.start_sound_path)
        else:
          self._play_start_fanfare()
        print("🔊 🎺 ENCOUNTER START!")
      elif "--untargetable" in event_name:
        if self.use_beeps:
          self._play_untargetable_beep()
        else:
          self._play_audio_file(self.untargetable_sound_path)
        print("🔊 ♪ Untargetable")
      elif "--targetable" in event_name:
        if self.use_beeps:
          self._play_targetable_beep()
        else:
          self._play_audio_file(self.targetable_sound_path)
        print("🔊 ♫ Targetable")

    except Exception as e:
      print(f"⚠️  Error playing audio: {e}")

  def _play_countdown_beep(self):
    """Play countdown beep (non-blocking)"""
    def play_beep():
      if WINSOUND_AVAILABLE:
        winsound.Beep(600, 200)  # 600Hz for 200ms
      else:
        print("\a")  # ASCII bell
    
    # Run in separate thread to avoid blocking
    threading.Thread(target=play_beep, daemon=True).start()

  def _play_start_fanfare(self):
    """Play encounter start fanfare using beeps (non-blocking)"""
    def play_fanfare():
      if WINSOUND_AVAILABLE:
        # Play a quick fanfare: do-mi-sol
        winsound.Beep(523, 100)  # C5 - shorter duration
        winsound.Beep(659, 100)  # E5 - shorter duration  
        winsound.Beep(784, 150)  # G5 - shorter duration
      else:
        print("\a\a\a")  # Triple ASCII bell
    
    # Run in separate thread to avoid blocking
    threading.Thread(target=play_fanfare, daemon=True).start()

  def _play_untargetable_beep(self):
    """Play low-pitched beep for untargetable (non-blocking)"""
    def play_beep():
      if WINSOUND_AVAILABLE:
        winsound.Beep(400, 500)  # 400Hz for 500ms
      else:
        print("\a")  # ASCII bell
    
    # Run in separate thread to avoid blocking
    threading.Thread(target=play_beep, daemon=True).start()

  def _play_targetable_beep(self):
    """Play high-pitched beep for targetable (non-blocking)"""
    def play_beep():
      if WINSOUND_AVAILABLE:
        winsound.Beep(800, 300)  # 800Hz for 300ms
      else:
        print("\a\a")  # Double ASCII bell
    
    # Run in separate thread to avoid blocking
    threading.Thread(target=play_beep, daemon=True).start()

  def _play_audio_file(self, file_path):
    """Play audio file using Windows default player (non-blocking)"""
    if not file_path or not os.path.exists(file_path):
      return

    def play_file():
      try:
        if sys.platform == "win32":
          # Use Windows default audio player
          os.startfile(file_path)
        else:
          # For other platforms, try subprocess
          subprocess.run(["play", file_path], check=False, capture_output=True)
      except Exception as e:
        print(f"⚠️  Could not play audio file: {e}")
    
    # Run in separate thread to avoid blocking
    threading.Thread(target=play_file, daemon=True).start()

  async def countdown_sequence(self):
    """Play customizable countdown before encounter starts"""
    print(f"🕒 Starting {self.countdown_seconds}-second countdown...")
    print("=" * 50)

    for i in range(self.countdown_seconds, 0, -1):
      print(f"⏰ {i}...")
      self.play_audio("", "countdown")
      await asyncio.sleep(1)

    print("🚀 GO! ENCOUNTER STARTING!")
    self.play_audio("", "start")

  def load_timeline(self):
    """Load timeline events from CSV file"""
    self.events = []

    try:
      with open(self.csv_file_path, 'r', encoding='utf-8') as file:
        reader = csv.reader(file)

        for row in reader:
          if len(row) < 2:
            continue

          # Parse timestamp
          try:
            timestamp = float(row[0].strip())
          except ValueError:
            continue

          # Parse event name
          name = row[1].strip().strip('"')
          if not name:
            continue

          # Parse event type (optional)
          event_type = row[2].strip().strip('"') if len(
              row) > 2 and row[2].strip() else ""

          # Parse duration (optional)
          duration = None
          if len(row) > 3 and row[3].strip():
            try:
              duration = float(row[3].strip())
            except ValueError:
              pass

          event = TimelineEvent(timestamp, name, event_type, duration)
          self.events.append(event)

      # Sort events by timestamp
      self.events.sort(key=lambda x: x.timestamp)
      print(f"✅ Loaded {len(self.events)} timeline events")

    except FileNotFoundError:
      print(f"❌ Error: Could not find file {self.csv_file_path}")
    except Exception as e:
      print(f"❌ Error loading timeline: {e}")

  def format_event_message(self, event: TimelineEvent, time_elapsed: float) -> str:
    """Format an event for display"""
    timestamp_str = f"[{time_elapsed:.1f}s]"

    # Add different formatting based on event type
    if event.event_type == "cast":
      if event.duration:
        return f"{timestamp_str} 🔮 CASTING: {event.name} ({event.duration}s cast)"
      else:
        return f"{timestamp_str} 🔮 CASTING: {event.name}"
    elif event.event_type == "ability":
      return f"{timestamp_str} ⚔️  ABILITY: {event.name}"
    elif "--untargetable" in event.name:
      return f"{timestamp_str} ⏸️  Boss is untargetable"
    elif "--targetable" in event.name:
      return f"{timestamp_str} 🎯 Boss is targetable"
    elif "Spawn" in event.name:
      return f"{timestamp_str} 👹 SPAWN: {event.name}"
    elif "Die" in event.name or "Despawn" in event.name:
      return f"{timestamp_str} 💀 DEATH: {event.name}"
    elif event.name.startswith("--"):
      return f"{timestamp_str} 📌 EVENT: {event.name}"
    else:
      return f"{timestamp_str} 📢 {event.name}"

  async def _handle_phase_change_countdown(self, event: TimelineEvent, speed_multiplier: float):
    """Handle 3-second countdown before phase change events"""
    countdown_duration = 3.0  # 3 seconds countdown
    event_time = self.start_time + (event.timestamp / speed_multiplier)
    countdown_start = event_time - (countdown_duration / speed_multiplier)
    current_time = time.time()
    
    # Only show countdown if we haven't passed the countdown start time
    if current_time < countdown_start:
      # Wait until countdown should start
      if countdown_start > current_time:
        await asyncio.sleep(countdown_start - current_time)
      
      # Show 3-second countdown
      for i in range(3, 0, -1):
        if not self.running:
          break
          
        phase_type = "untargetable" if "--untargetable" in event.name else "targetable"
        print(f"⚠️  {phase_type.upper()} in {i}...")
        self.play_audio("", "countdown")  # Play countdown beep
        
        if i > 1:  # Don't sleep after the last countdown
          await asyncio.sleep(1.0 / speed_multiplier)

  async def run_timeline(self, speed_multiplier: float = 1.0, use_countdown: bool = True):
    """Run the timeline with countdown and start audio"""
    if not self.events:
      print("❌ No events loaded. Call load_timeline() first.")
      return

    print(f"🎬 Enhanced Timeline with {len(self.events)} events")
    print(f"⚡ Speed multiplier: {speed_multiplier}x")
    print(
        f"⏰ Countdown: {self.countdown_seconds}s" if use_countdown else "⏰ Countdown: disabled")
    print("=" * 60)

    # Run countdown if enabled
    if use_countdown:
      await self.countdown_sequence()

    self.start_time = time.time()
    self.running = True

    for i, event in enumerate(self.events):
      if not self.running:
        break

      # Check if this is a targetable/untargetable event and show countdown
      if "--targetable" in event.name or "--untargetable" in event.name:
        await self._handle_phase_change_countdown(event, speed_multiplier)

      # Calculate when this event should trigger
      target_time = self.start_time + (event.timestamp / speed_multiplier)
      current_time = time.time()

      # Wait until it's time for this event
      if target_time > current_time:
        await asyncio.sleep(target_time - current_time)

      if not self.running:
        break

      # Print the event
      elapsed = time.time() - self.start_time
      message = self.format_event_message(event, event.timestamp)
      print(message)

      # Play audio for untargetable/targetable events
      self.play_audio(event.name)

      # Show progress
      if i % 10 == 0 and i > 0:
        remaining = len(self.events) - i
        print(
            f"📊 Progress: {i}/{len(self.events)} events ({remaining} remaining)")

    if self.running:
      print("=" * 60)
      print("🏁 Timeline completed!")
    else:
      print("⏹️  Timeline stopped.")

  def stop_timeline(self):
    """Stop the running timeline"""
    self.running = False

  def set_countdown(self, seconds: int):
    """Set custom countdown duration"""
    self.countdown_seconds = max(0, seconds)
    print(f"⏰ Countdown set to {self.countdown_seconds} seconds")

  def preview_events(self, limit: int = 10):
    """Preview the first few events"""
    if not self.events:
      print("❌ No events loaded.")
      return

    print(f"📋 Preview of first {min(limit, len(self.events))} events:")
    print("-" * 60)

    for i, event in enumerate(self.events[:limit]):
      message = self.format_event_message(event, event.timestamp)
      print(f"{i+1:2d}. {message}")

    if len(self.events) > limit:
      print(f"... and {len(self.events) - limit} more events")

  def find_events_by_name(self, search_term: str) -> List[TimelineEvent]:
    """Find events containing a specific term"""
    matches = [event for event in self.events if search_term.lower()
               in event.name.lower()]
    return matches

# Example usage functions


async def run_enhanced_timeline():
  """Example: Run the enhanced DSR timeline"""
  timeline = EnhancedTimelineReader(
      "timelines/ultimates/dsr.csv", countdown_seconds=3)
  timeline.load_timeline()
  timeline.preview_events(10)

  print("\n🎮 Starting enhanced timeline...")
  await timeline.run_timeline(speed_multiplier=10.0, use_countdown=True)


async def interactive_enhanced_timeline():
  """Interactive enhanced timeline runner"""
  timeline = EnhancedTimelineReader("timelines/ultimates/dsr.csv")
  timeline.load_timeline()

  if not timeline.events:
    return

  print("\n🎮 Enhanced DSR Timeline Loaded!")
  print("Commands:")
  print("  preview - Show first 15 events")
  print("  run - Start timeline with countdown")
  print("  run-fast - Start timeline at 10x speed")
  print("  run-no-countdown - Start without countdown")
  print("  countdown <seconds> - Set countdown duration")
  print("  test-audio - Test all audio sounds")
  print("  search <term> - Find events containing term")
  print("  quit - Exit")

  while True:
    try:
      command = input("\n> ").strip().lower()

      if command == "quit":
        break
      elif command == "preview":
        timeline.preview_events(15)
      elif command == "run":
        await timeline.run_timeline(1.0, use_countdown=True)
      elif command == "run-fast":
        await timeline.run_timeline(10.0, use_countdown=True)
      elif command == "run-no-countdown":
        await timeline.run_timeline(1.0, use_countdown=False)
      elif command == "test-audio":
        print("🔊 Testing countdown beep...")
        timeline.play_audio("", "countdown")
        await asyncio.sleep(1)
        print("🔊 Testing start fanfare...")
        timeline.play_audio("", "start")
        await asyncio.sleep(2)
        print("🔊 Testing untargetable...")
        timeline.play_audio("--untargetable")
        await asyncio.sleep(1)
        print("🔊 Testing targetable...")
        timeline.play_audio("--targetable")
      elif command.startswith("countdown "):
        try:
          seconds = int(command.split()[1])
          timeline.set_countdown(seconds)
        except (ValueError, IndexError):
          print("❌ Invalid format. Use: countdown <seconds>")
      elif command.startswith("search "):
        term = command[7:]
        matches = timeline.find_events_by_name(term)
        print(f"Found {len(matches)} events containing '{term}':")
        for event in matches[:10]:
          message = timeline.format_event_message(event, event.timestamp)
          print(f"  {message}")
      else:
        print(
            "Unknown command. Try: preview, run, test-audio, countdown <seconds>, or quit")

    except KeyboardInterrupt:
      timeline.stop_timeline()
      break

if __name__ == "__main__":
  # Run the interactive enhanced timeline
  asyncio.run(interactive_enhanced_timeline())
