import asyncio
import threading
from pynput import keyboard
from pynput.keyboard import Key, KeyCode


class AsyncKeyboardHandler:
  def __init__(self):
    self.running = True
    self.current_keys = set()
    self.loop = None
    self.listener = None
    self.timeline_name = None
    self.timeline_file = None

  async def start_timeline(self):
    # TODO
    print(f"Starting {self.timeline_name} timeline")

  def on_press(self, key):
    self.current_keys.add(key)

    if {Key.alt_l, KeyCode.from_char('y')} <= self.current_keys or \
            {Key.alt_r, KeyCode.from_char('y')} <= self.current_keys:
      print("\n🕥 --Timeline started--")
      if self.loop and self.loop.is_running():
        asyncio.run_coroutine_threadsafe(
            self.start_timeline(), self.loop
        )
    if {Key.ctrl_l, KeyCode.from_char('q')} <= self.current_keys or \
            {Key.ctrl_r, KeyCode.from_char('q')} <= self.current_keys:
      print("\n👋 Exiting...")
      self.stop()

  def on_release(self, key):
    try:
      self.current_keys.discard(key)
    except KeyError:
      pass

  def start_keyboard_listener(self):
    def listener_thread():
      with keyboard.Listener(
          on_press=self.on_press,
          on_release=self.on_release
      ) as listener:
        self.listener = listener
        listener.join()

    thread = threading.Thread(target=listener_thread, daemon=True)
    thread.start()
    print("🎹 Press Alt+Y to start timeline...\n")

  def stop(self):
    self.running = False
    if self.listener:
      self.listener.stop()

  def getTimeline(self):
    while True:
      input_timeline = input("Please enter timeline you'd like to use: ")
      if input_timeline.strip().lower() == "dsr":
        self.timeline_name = 'DSR'
        self.timeline_file = './timelines/ultimates/dsr.csv'
        break
      else:
        print("🙅 Timeline doesn't exist, please enter a different one")

  async def run(self):
    self.getTimeline()

    self.loop = asyncio.get_running_loop()
    self.start_keyboard_listener()

    try:
      while self.running:
        await asyncio.sleep(0.1)
    except KeyboardInterrupt:
      print("\n🛑 Keyboard interrupt received!")
    finally:
      print("🔚 Program terminated.")


def main():
  handler = AsyncKeyboardHandler()
  try:
    asyncio.run(handler.run())
  except KeyboardInterrupt:
    print("\n👋 Goodbye!")


if __name__ == "__main__":
  main()
