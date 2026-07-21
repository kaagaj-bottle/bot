# rr-bot

## Table of Contents

- [Table of Contents](#table-of-contents)
- [Introduction](#introduction)
  - [Description](#description)
  - [Features](#features)
- [Requirements](#requirements)
- [Task runner](#task-runner)
- [Local Development](#local-development)
- [Contributing](#contributing)
  - [Labels](#labels)
  - [Sprites](#sprites)
  - [Testing](#testing)
  - [Publishing a new version](#publishing-a-new-version)
- [Deployment](#deployment)
  - [Setup authentication for pip](#setup-authentication-for-pip)
  - [Mass Installation](#mass-installation)
  - [Automatic Updates](#automatic-updates)
- [Game Overview](#game-overview)
  - [Daily Offers](#daily-offers)

## Introduction

### Description

Rush Royale bot

### Features

- PvP mode
- PvE mode
- Auto level up units
- Auto merge units
- Hero spell usage
- Bot vision display in GUI
- Vision time graph
- Dungeon floor selection
- Stop bot after game ends feature
- GUI configuration is persistent (saved to file)
- Collect random roulette
- Exchange magic dust in store
- Buy items from store
- Automatic card upgrades
- Automatic tutorials
- Automatic deck building

## Requirements

- Brave Portable
- Python 3.11
- Display with resolution greater than or equal to 1080p
- Set Display scale 100% (settings > Display > Scale and Layout)

## Task Runner

Install <a href="https://taskfile.dev/installation/" target="_blank">Task</a> to get access to `task` command.

## Local Development

1. Install <a href="https://portapps.io/app/brave-portable/" target="_blank">Brave Portable</a> in dir `C:\Brave`.
1. Clone the repository.

   ```
   git clone git@github.com:sandbox-pokhara/rr-bot.git
   ```

1. Setup a virtualenv and install dependencies.

   ```
   py -3.11 -m venv .venv
   .venv\Scripts\activate
   uv sync --active
   uv sync --extra dev --active
   ```

1. Run `python -m rr <server> <worker>` command to run the bot.
   ![RR Bot](docs/rr-bot-ui.png)
1. The bot will automatically launch Brave Browser and navigate to the Rush Royale web game.

## Contributing

### Labels

`labelme` tool is used to specify rectangles used by the bot.

`pip install labelme` to install the tool.

`labelme -o rr\assets\labels --nodata rr\assets\test_images` to start the tool.

### Sprites

To extract the sprites,

1. Take a screenshot from game.

   <img src="docs/in_game.png" alt="In game" width="200">

2. Use `python .\tools\collect_units.py <image_path>`

   <img src="docs/collect_units.png" alt="Collect Units" width="200">

3. Click on rectangle of units to get the sprite.
4. Rename png file and store it inside `rr\assets\units\<unit_name>\`

### Testing

Run `pytest` in the root directory of the project.

```sh
pytest
```

For coverage report run:

```
pytest --cov=rr.vision --cov-report=term-missing:skip-covered
```

`Note: Test cases have not been maintained since July 2025. Each change in code MUST still pass the old tests. When applicable, old test cases can be removed.`

### Publishing a new version

Use the tool `task build publish` to build and publish the package.

## Deployment

### Setup authentication for pip

Create `.netrc` file in home directory with credentials:

```
machine static.sandbox.com.np
login USERNAME
password PASSWORD
```

### Mass Installation

1. Install <a href="https://www.python.org/downloads/release/python-3110/" target="_blank">Python 3.11.0</a> and remove any older versions for ease.
1. Setup `.netrc` file for <a href="#setup-authentication-for-pip">authentication</a>.
1. Install the bot:

   ```
   pip install --upgrade --extra-index-url https://static.sandbox.com.np rush-royale-bot pkg-updater
   ```

1. Install <a href="https://portapps.io/app/brave-portable/" target="_blank">Brave Portable</a> in dir `C:\Brave`.
1. Create a server and assign accounts (generally 64 accounts per server):

   ```
   python -m rr.assign_accounts --count <number_of_accounts> --server_name <server_name>
   ```

1. Create shortcuts for workers (generally 8 workers per server). This also creates `updater`, `gui` (window manager), and `startall` shortcuts:

   ```
   python -m rr.shortcut --count <number_of_workers> --server <server_name>
   ```

1. Run `startall` shortcut on the desktop to start all bots, the updater, and the window manager. The `updater` and `gui` shortcuts can also be launched separately.

### Automatic Updates

Run the `updater` shortcut on the desktop to update the bot.

Alternatively, run manually:

```
pkg-updater --extra-index-url https://static.sandbox.com.np rush-royale-bot
```

Note: <a href="#setup-authentication-for-pip">Authentication</a> must be setup for this to work.

## Game Overview

### Daily Offers

<img src="docs/daily_offers.png" alt="Daily Offers" height="500">

**Info**: Daily offers reset automatically after a set time and can also be refreshed a limited number of times by watching ads. The bot should regularly check this section to spot valuable deals, such as free items or Legendary Cards.

**Location**: Store > Primary > Daily Offers

**Free and Paid Offers**: The first offer is always free and should always be collected. The remaining five offers can be purchased using various in-game currencies like gold, gems, etc.

**Bot Behaviour**: The bot should first collect the free offer. Then the bot should evaluate each offer to determine if it's worth the cost in the terms of value. An example of valuable offer is **Legendary Cards** which should always be picked.

<p align="right">(<a href="#table-of-contents">back to top</a>)</p>
