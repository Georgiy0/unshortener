# UNshortener

Simple fastapi server that serves 302 redirects for shortened URLs.

URLs are managed via telegram bot API:
- shortening URLs
- downloading URL visits stats

## Usage

### Create configuration files from tempates

- compose.yml from compose.yml.example
- config-api.json from config-api.json.template
- config-bot.json from config-bot.json.template (Telegram bot token and unshortener external URL are required)

### Start unshortener containers

```
docker compose build
docker compose up -d
```

### Add TG-bot admin registration token

Docker containers should be started.

```
./bot-reg-docker <admin alias>
```