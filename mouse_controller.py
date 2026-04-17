"""
Cross-platform mouse control module.
Handles mouse operations across Windows, macOS, and Linux.
"""

import platform
import sys

class MouseController:
    """Abstraction layer for cross-platform mouse control"""
    
    def __init__(self):
        self.system = platform.system()
        self.mouse_control = None
        self.screen_width = 1920
        self.screen_height = 1080
        self._init_mouse_control()
    
    def _init_mouse_control(self):
        """Initialize appropriate mouse control for the current OS"""
        try:
            if self.system == "Windows":
                self._init_windows()
            elif self.system == "Darwin":  # macOS
                self._init_macos()
            elif self.system == "Linux":
                self._init_linux()
            else:
                self._init_fallback()
        except Exception as e:
            print(f"[Warning] Failed to initialize mouse control: {e}")
            print("[Info] Mouse control will be unavailable, but hand detection will still work.")
            self._init_fallback()
    
    def _init_windows(self):
        """Initialize for Windows using pyautogui"""
        try:
            import pyautogui
            self.mouse_control = pyautogui
            self.screen_width, self.screen_height = pyautogui.size()
            print(f"[OK] Initialized Windows mouse control. Screen: {self.screen_width}x{self.screen_height}")
        except Exception as e:
            print(f"[Warning] Windows initialization failed: {e}")
            self._init_fallback()
    
    def _init_macos(self):
        """Initialize for macOS using pyautogui"""
        try:
            import pyautogui
            self.mouse_control = pyautogui
            self.screen_width, self.screen_height = pyautogui.size()
            print(f"[OK] Initialized macOS mouse control. Screen: {self.screen_width}x{self.screen_height}")
        except Exception as e:
            print(f"[Warning] macOS initialization failed: {e}")
            self._init_fallback()
    
    def _init_linux(self):
        """Initialize for Linux with fallback chain"""
        # Try pynput first (most reliable on Linux)
        try:
            from pynput.mouse import Mouse, Controller as MouseCtl
            from pynput.keyboard import Controller as KeyboardCtl
            import subprocess
            
            # Get screen size using xrandr or Xlib
            try:
                result = subprocess.run(
                    ["xrandr", "--current"],
                    capture_output=True,
                    text=True,
                    timeout=5
                )
                for line in result.stdout.split('\n'):
                    if ' current ' in line:
                        parts = line.split(' current ')[-1].split(' ')[0].split('x')
                        self.screen_width = int(parts[0])
                        self.screen_height = int(parts[1])
                        break
            except:
                # Fallback to environment or default
                pass
            
            # Store the controllers
            self.mouse_control = {
                'type': 'pynput',
                'mouse': MouseCtl(),
                'keyboard': KeyboardCtl()
            }
            print(f"[OK] Initialized Linux mouse control (pynput). Screen: {self.screen_width}x{self.screen_height}")
            return
        except Exception as e:
            print(f"[Info] pynput not available or failed: {e}")
        
        # Fallback to xdotool
        try:
            import subprocess
            self.mouse_control = {
                'type': 'xdotool',
                'subprocess': subprocess
            }
            # Get screen size
            try:
                result = subprocess.run(
                    ["xdotool", "getdisplaygeometry"],
                    capture_output=True,
                    text=True,
                    timeout=5
                )
                parts = result.stdout.strip().split()
                self.screen_width = int(parts[0])
                self.screen_height = int(parts[1])
            except:
                pass
            
            print(f"[OK] Initialized Linux mouse control (xdotool). Screen: {self.screen_width}x{self.screen_height}")
            return
        except Exception as e:
            print(f"[Info] xdotool not available: {e}")
        
        # Final fallback
        self._init_fallback()
    
    def _init_fallback(self):
        """Fallback when mouse control is unavailable"""
        self.mouse_control = {'type': 'fallback'}
        print(f"[Warning] Running in fallback mode (no actual mouse control).")
        print(f"[Info] Hand landmarks will still be detected and displayed.")
    
    def move_to(self, x, y, duration=0):
        """Move mouse to position"""
        if not self.mouse_control:
            return
        
        try:
            if isinstance(self.mouse_control, dict):
                if self.mouse_control['type'] == 'pynput':
                    self.mouse_control['mouse'].position = (x, y)
                elif self.mouse_control['type'] == 'xdotool':
                    self.mouse_control['subprocess'].run(
                        ["xdotool", "mousemove", str(int(x)), str(int(y))],
                        timeout=1
                    )
                # else: fallback, do nothing
            else:
                # pyautogui
                self.mouse_control.moveTo(x, y, duration=duration)
        except Exception as e:
            pass  # Silently fail to avoid spamming errors
    
    def click(self, button='left', clicks=1):
        """Perform mouse click"""
        if not self.mouse_control:
            return
        
        try:
            if isinstance(self.mouse_control, dict):
                if self.mouse_control['type'] == 'pynput':
                    from pynput.mouse import Button
                    btn = Button.left if button == 'left' else Button.right
                    for _ in range(clicks):
                        self.mouse_control['mouse'].click(btn)
                elif self.mouse_control['type'] == 'xdotool':
                    button_map = {'left': '1', 'right': '3', 'middle': '2'}
                    for _ in range(clicks):
                        self.mouse_control['subprocess'].run(
                            ["xdotool", "click", button_map.get(button, '1')],
                            timeout=1
                        )
                # else: fallback, do nothing
            else:
                # pyautogui
                self.mouse_control.click(button=button, clicks=clicks)
        except Exception as e:
            pass  # Silently fail
    
    def right_click(self):
        """Perform right click"""
        self.click(button='right', clicks=1)
    
    def double_click(self):
        """Perform double click"""
        self.click(button='left', clicks=2)
    
    def scroll(self, amount):
        """Scroll (positive = up, negative = down)"""
        if not self.mouse_control:
            return
        
        try:
            if isinstance(self.mouse_control, dict):
                if self.mouse_control['type'] == 'pynput':
                    x, y = self.mouse_control['mouse'].position
                    self.mouse_control['mouse'].scroll(0, amount // 120)  # Normalize
                elif self.mouse_control['type'] == 'xdotool':
                    direction = '4' if amount > 0 else '5'
                    clicks = abs(amount) // 120
                    for _ in range(clicks):
                        self.mouse_control['subprocess'].run(
                            ["xdotool", "click", direction],
                            timeout=1
                        )
                # else: fallback, do nothing
            else:
                # pyautogui
                self.mouse_control.scroll(amount)
        except Exception as e:
            pass  # Silently fail
    
    def key_down(self, key):
        """Press down a key"""
        if not self.mouse_control:
            return
        
        try:
            if isinstance(self.mouse_control, dict):
                if self.mouse_control['type'] == 'pynput':
                    from pynput.keyboard import Key
                    key_map = {'ctrl': Key.ctrl_l, 'shift': Key.shift_l, 'alt': Key.alt_l}
                    self.mouse_control['keyboard'].press(key_map.get(key.lower(), key))
                elif self.mouse_control['type'] == 'xdotool':
                    self.mouse_control['subprocess'].run(
                        ["xdotool", "keydown", key],
                        timeout=1
                    )
                # else: fallback, do nothing
            else:
                # pyautogui
                self.mouse_control.keyDown(key)
        except Exception as e:
            pass  # Silently fail
    
    def key_up(self, key):
        """Release a key"""
        if not self.mouse_control:
            return
        
        try:
            if isinstance(self.mouse_control, dict):
                if self.mouse_control['type'] == 'pynput':
                    from pynput.keyboard import Key
                    key_map = {'ctrl': Key.ctrl_l, 'shift': Key.shift_l, 'alt': Key.alt_l}
                    self.mouse_control['keyboard'].release(key_map.get(key.lower(), key))
                elif self.mouse_control['type'] == 'xdotool':
                    self.mouse_control['subprocess'].run(
                        ["xdotool", "keyup", key],
                        timeout=1
                    )
                # else: fallback, do nothing
            else:
                # pyautogui
                self.mouse_control.keyUp(key)
        except Exception as e:
            pass  # Silently fail
    
    def mouse_down(self, button='left'):
        """Press mouse button down"""
        if not self.mouse_control:
            return
        
        try:
            if isinstance(self.mouse_control, dict):
                if self.mouse_control['type'] == 'pynput':
                    from pynput.mouse import Button
                    btn = Button.left if button == 'left' else Button.right
                    self.mouse_control['mouse'].press(btn)
                elif self.mouse_control['type'] == 'xdotool':
                    button_map = {'left': '1', 'right': '3', 'middle': '2'}
                    self.mouse_control['subprocess'].run(
                        ["xdotool", "mousedown", button_map.get(button, '1')],
                        timeout=1
                    )
                # else: fallback, do nothing
            else:
                # pyautogui
                self.mouse_control.mouseDown(button=button)
        except Exception as e:
            pass  # Silently fail
    
    def mouse_up(self, button='left'):
        """Release mouse button"""
        if not self.mouse_control:
            return
        
        try:
            if isinstance(self.mouse_control, dict):
                if self.mouse_control['type'] == 'pynput':
                    from pynput.mouse import Button
                    btn = Button.left if button == 'left' else Button.right
                    self.mouse_control['mouse'].release(btn)
                elif self.mouse_control['type'] == 'xdotool':
                    button_map = {'left': '1', 'right': '3', 'middle': '2'}
                    self.mouse_control['subprocess'].run(
                        ["xdotool", "mouseup", button_map.get(button, '1')],
                        timeout=1
                    )
                # else: fallback, do nothing
            else:
                # pyautogui
                self.mouse_control.mouseUp(button=button)
        except Exception as e:
            pass  # Silently fail
    
    def get_position(self):
        """Get current mouse position"""
        try:
            if isinstance(self.mouse_control, dict):
                if self.mouse_control['type'] == 'pynput':
                    return self.mouse_control['mouse'].position
                # else: return center of screen as fallback
            else:
                # pyautogui
                return self.mouse_control.position()
        except:
            pass
        
        return (self.screen_width // 2, self.screen_height // 2)


# Global instance
_mouse_controller = MouseController()

# Functions that mimic pyautogui interface for backward compatibility
def size():
    """Get screen size"""
    return (_mouse_controller.screen_width, _mouse_controller.screen_height)

def position():
    """Get mouse position"""
    return _mouse_controller.get_position()

def moveTo(x, y, duration=0):
    """Move mouse to position"""
    _mouse_controller.move_to(x, y, duration)

def click(button='left', clicks=1):
    """Click mouse"""
    _mouse_controller.click(button, clicks)

def rightClick():
    """Right click"""
    _mouse_controller.right_click()

def doubleClick():
    """Double click"""
    _mouse_controller.double_click()

def scroll(amount):
    """Scroll"""
    _mouse_controller.scroll(amount)

def keyDown(key):
    """Key down"""
    _mouse_controller.key_down(key)

def keyUp(key):
    """Key up"""
    _mouse_controller.key_up(key)

def mouseDown(button='left'):
    """Mouse button down"""
    _mouse_controller.mouse_down(button)

def mouseUp(button='left'):
    """Mouse button up"""
    _mouse_controller.mouse_up(button)
