import logging
from livekit.agents import function_tool, RunContext
import requests
from langchain_community.tools import DuckDuckGoSearchRun
import os
import smtplib
from email.mime.multipart import MIMEMultipart  
from email.mime.text import MIMEText
from typing import Optional
import pyautogui
import time


@function_tool()
async def get_weather(
    context: RunContext,  # type: ignore
    city: str) -> str:
    """
    Get the current weather for a given city.
    """
    try:
        response = requests.get(
            f"https://wttr.in/{city}?format=3")
        if response.status_code == 200:
            logging.info(f"Weather for {city}: {response.text.strip()}")
            return response.text.strip()   
        else:
            logging.error(f"Failed to get weather for {city}: {response.status_code}")
            return f"Could not retrieve weather for {city}."
    except Exception as e:
        logging.error(f"Error retrieving weather for {city}: {e}")
        return f"An error occurred while retrieving weather for {city}." 


@function_tool()
async def search_web(
    context: RunContext,  # type: ignore
    query: str) -> str:
    """
    Search the web using DuckDuckGo.
    """
    try:
        results = DuckDuckGoSearchRun().run(tool_input=query)
        logging.info(f"Search results for '{query}': {results}")
        return results
    except Exception as e:
        logging.error(f"Error searching the web for '{query}': {e}")
        return f"An error occurred while searching the web for '{query}'."    


@function_tool()    
async def send_email(
    context: RunContext,  # type: ignore
    to_email: str,
    subject: str,
    message: str,
    cc_email: Optional[str] = None
) -> str:
    """
    Send an email through Gmail.
    
    Args:
        to_email: Recipient email address
        subject: Email subject line
        message: Email body content
        cc_email: Optional CC email address
    """
    try:
        # Gmail SMTP configuration
        smtp_server = "smtp.gmail.com"
        smtp_port = 587
        
        # Get credentials from environment variables
        gmail_user = os.getenv("GMAIL_USER")
        gmail_password = os.getenv("GMAIL_APP_PASSWORD")  # Use App Password, not regular password
        
        if not gmail_user or not gmail_password:
            logging.error("Gmail credentials not found in environment variables")
            return "Email sending failed: Gmail credentials not configured."
        
        # Create message
        msg = MIMEMultipart()
        msg['From'] = gmail_user
        msg['To'] = to_email
        msg['Subject'] = subject
        
        # Add CC if provided
        recipients = [to_email]
        if cc_email:
            msg['Cc'] = cc_email
            recipients.append(cc_email)
        
        # Attach message body
        msg.attach(MIMEText(message, 'plain'))
        
        # Connect to Gmail SMTP server
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()  # Enable TLS encryption
        server.login(gmail_user, gmail_password)
        
        # Send email
        text = msg.as_string()
        server.sendmail(gmail_user, recipients, text)
        server.quit()
        
        logging.info(f"Email sent successfully to {to_email}")
        return f"Email sent successfully to {to_email}"
        
    except smtplib.SMTPAuthenticationError:
        logging.error("Gmail authentication failed")
        return "Email sending failed: Authentication error. Please check your Gmail credentials."
    except smtplib.SMTPException as e:
        logging.error(f"SMTP error occurred: {e}")
        return f"Email sending failed: SMTP error - {str(e)}"
    except Exception as e:
        logging.error(f"Error sending email: {e}")
        return f"An error occurred while sending email: {str(e)}"


# NEW OS AUTOMATION TOOLS USING PYAUTOGUI

@function_tool()
async def mouse_click(
    context: RunContext,  # type: ignore
    x: int,
    y: int,
    button: str = "left",
    clicks: int = 1
) -> str:
    """
    Click the mouse at specified coordinates.
    
    Args:
        x: X coordinate to click
        y: Y coordinate to click  
        button: Mouse button to click ('left', 'right', 'middle')
        clicks: Number of clicks (default: 1)
    """
    try:
        pyautogui.click(x, y, clicks=clicks, button=button)
        logging.info(f"Mouse clicked at ({x}, {y}) with {button} button, {clicks} times")
        return f"Successfully clicked at coordinates ({x}, {y}) with {button} button, {clicks} times"
    except Exception as e:
        logging.error(f"Error clicking mouse at ({x}, {y}): {e}")
        return f"Failed to click at coordinates ({x}, {y}): {str(e)}"


@function_tool()
async def mouse_move(
    context: RunContext,  # type: ignore
    x: int,
    y: int,
    duration: float = 0.5
) -> str:
    """
    Move the mouse cursor to specified coordinates.
    
    Args:
        x: X coordinate to move to
        y: Y coordinate to move to
        duration: Time in seconds for the movement (default: 0.5)
    """
    try:
        pyautogui.moveTo(x, y, duration=duration)
        logging.info(f"Mouse moved to ({x}, {y}) in {duration} seconds")
        return f"Successfully moved mouse to coordinates ({x}, {y})"
    except Exception as e:
        logging.error(f"Error moving mouse to ({x}, {y}): {e}")
        return f"Failed to move mouse to coordinates ({x}, {y}): {str(e)}"


@function_tool()
async def mouse_scroll(
    context: RunContext,  # type: ignore
    clicks: int,
    x: Optional[int] = None,
    y: Optional[int] = None
) -> str:
    """
    Scroll the mouse wheel.
    
    Args:
        clicks: Number of scroll clicks (positive for up, negative for down)
        x: X coordinate to scroll at (optional, uses current position if None)
        y: Y coordinate to scroll at (optional, uses current position if None)
    """
    try:
        if x is not None and y is not None:
            pyautogui.scroll(clicks, x, y)
            logging.info(f"Scrolled {clicks} clicks at ({x}, {y})")
            return f"Successfully scrolled {clicks} clicks at coordinates ({x}, {y})"
        else:
            pyautogui.scroll(clicks)
            logging.info(f"Scrolled {clicks} clicks at current mouse position")
            return f"Successfully scrolled {clicks} clicks at current position"
    except Exception as e:
        logging.error(f"Error scrolling: {e}")
        return f"Failed to scroll: {str(e)}"


@function_tool()
async def keyboard_type(
    context: RunContext,  # type: ignore
    text: str,
    interval: float = 0.0
) -> str:
    """
    Type text using the keyboard.
    
    Args:
        text: Text to type
        interval: Pause between each character in seconds (default: 0.0)
    """
    try:
        pyautogui.write(text, interval=interval)
        logging.info(f"Typed text: '{text[:50]}{'...' if len(text) > 50 else ''}' with interval {interval}")
        return f"Successfully typed text (length: {len(text)} characters)"
    except Exception as e:
        logging.error(f"Error typing text: {e}")
        return f"Failed to type text: {str(e)}"


@function_tool()
async def keyboard_press(
    context: RunContext,  # type: ignore
    key: str,
    presses: int = 1
) -> str:
    """
    Press a specific key or key combination.
    
    Args:
        key: Key to press (e.g., 'enter', 'tab', 'ctrl+c', 'alt+tab')
        presses: Number of times to press the key (default: 1)
    """
    try:
        # Handle key combinations (like 'ctrl+c')
        if '+' in key:
            keys = key.split('+')
            pyautogui.hotkey(*keys)
            logging.info(f"Pressed key combination: {key}")
            return f"Successfully pressed key combination: {key}"
        else:
            for _ in range(presses):
                pyautogui.press(key)
            logging.info(f"Pressed key '{key}' {presses} times")
            return f"Successfully pressed key '{key}' {presses} times"
    except Exception as e:
        logging.error(f"Error pressing key '{key}': {e}")
        return f"Failed to press key '{key}': {str(e)}"


@function_tool()
async def take_screenshot(
    context: RunContext,  # type: ignore
    filename: Optional[str] = None
) -> str:
    """
    Take a screenshot of the current screen.
    
    Args:
        filename: Optional filename to save screenshot (default: auto-generated)
    """
    try:
        if filename is None:
            import datetime
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"screenshot_{timestamp}.png"
        
        screenshot = pyautogui.screenshot()
        screenshot.save(filename)
        logging.info(f"Screenshot saved as {filename}")
        return f"Successfully captured and saved screenshot as {filename}"
    except Exception as e:
        logging.error(f"Error taking screenshot: {e}")
        return f"Failed to take screenshot: {str(e)}"


@function_tool()
async def get_mouse_position(
    context: RunContext  # type: ignore
) -> str:
    """
    Get the current mouse cursor position.
    """
    try:
        x, y = pyautogui.position()
        logging.info(f"Current mouse position: ({x}, {y})")
        return f"Current mouse position: ({x}, {y})"
    except Exception as e:
        logging.error(f"Error getting mouse position: {e}")
        return f"Failed to get mouse position: {str(e)}"


@function_tool()
async def get_screen_size(
    context: RunContext  # type: ignore
) -> str:
    """
    Get the screen resolution/size.
    """
    try:
        width, height = pyautogui.size()
        logging.info(f"Screen size: {width}x{height}")
        return f"Screen size: {width}x{height} pixels"
    except Exception as e:
        logging.error(f"Error getting screen size: {e}")
        return f"Failed to get screen size: {str(e)}"
