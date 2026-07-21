## Deployment

### Setup authentication for pip

create `.netrc` file in home directory with credentials

```
machine static.sandbox.com.np
login USERNAME
password PASSWORD
```

Install the bot

```
pip install --upgrade --extra-index-url https://static.sandbox.com.np rush-royale-bot pkg-updater
```

### Mass Installation

1. Install <a href="https://www.python.org/downloads/release/python-3110/" target="_blank">Python 3.11.0</a>.
1. Install <a href="https://portapps.io/app/brave-portable/" target="_blank">Brave Portable</a> in dir `C:\Brave`.
1. Create a server and assign accounts. (generally 64 accounts per server)

```
python -m rr.assign_accounts --count <number_of_accounts> --server_name <server_name>
```

4. Create shortcut tools for workers. (generally 8 workers per server)

```
python -m rr.shortcut --count <number_of_workers> --server <server_name>
```

5. Launch window manager using

```
python -m rr.wm_gui
```

6. Run the bot using shortcuts, it will automatically setup the browser instances.

### Automatic Updates

Install our own updater package using

```
pip install pkg-updater
```

And run

```
pkg-updater --extra-index-url https://static.sandbox.com.np rush-royale-bot
```

Note: <a href="#setup-authentication-for-pip">Authentication</a> must be setup for this to work.
