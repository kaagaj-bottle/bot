## Local Development

1. Install Brave Browser.
1. Clone the repository.

   ```
   git clone git@github.com:sandbox-pokhara/rr-bot.git
   ```

1. Setup a virtualenv and install dependencies.

   ```
   py -3.11 -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt -r requirements.dev.txt
   ```

1. Run `python -m rr <server> <worker>` command to run the bot.
   ![RR Bot](rr-bot-ui.jpg)
1. The bot will automatically launch Brave Browser and navigate to the Rush Royale web game.
1. Start the bot.
