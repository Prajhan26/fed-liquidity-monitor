import os
import time
import telepot

# Replace with your actual bot token
TELEGRAM_BOT_TOKEN = '8773398385:AAFz-RtMwn1FDx3JGeCiMSe-NVNq5iHHKE8'

# Initialize the bot
bot = telepot.Bot(TELEGRAM_BOT_TOKEN)

# Function to handle incoming messages
def handle(msg):
    chat_id = msg['chat']['id']
    command = msg['text']

    # Check if the received command is /report
    if command == '/report':
        os.system('python3 ~/fed_monitor_tg.py')

        # Optionally send feedback to the chat
        bot.sendMessage(chat_id, 'Running fed_monitor...')

# Listen for incoming messages
def listen():
    bot.message_loop(handle)
    print('Listening for /report...')
    while True:
        time.sleep(10)  # Adjust this sleep time as necessary

if __name__ == '__main__':
    listen()