# Dashboard for Toyota Vehicles

## First Setup

1.  Start the app and click **Open Web UI**.
2.  Create your admin account. This account is only for the dashboard; it has nothing to do with your Home Assistant or Toyota login. Do this right after the first start, because the first visitor gets to create it.
3.  Go to **Settings → Credentials Management** and enter the username and password of your Toyota connected services account.
4.  To load your past trips, open **Trip History** and click **Fetch All** under *Backfill Trip History*.

## Options

Change these on the app's **Configuration** tab, then restart the app.

### Require login

On by default. The dashboard has its own port, which Home Assistant's login does not protect. If you turn this off, anyone in your network can see your trips and the location of your car. Remote control of the car (locks, climate) is not available without a login.

### Reset accounts

Use this if you forgot the password of the only admin account:

1.  Turn it on and restart the app. This deletes all dashboard accounts. Your trips and settings are kept.
2.  Open the web UI and create a new admin account right away.
3.  Turn the option off again.

It only acts once each time you turn it on, so nothing happens if you forget the last step.

### Port

The dashboard uses port 8000. If another app already uses it, choose a different one under **Network** on the **Configuration** tab.

## Showing the Car in Home Assistant

The dashboard publishes its data over MQTT. You need an MQTT broker, such as the **Mosquitto broker** app, and the MQTT integration in Home Assistant. In the dashboard, open **Settings → MQTT Settings**:

1.  Turn on **Enable MQTT**.
2.  Enter the broker. For the Mosquitto broker app:
    - Host: `core-mosquitto`
    - Port: `1883`
    - Username and password: those of a Home Assistant user. It is best to create a separate user for this.
3.  Make sure **Home Assistant extras** is on. This adds long-term statistics and an online/offline status.
4.  Choose the sensors to publish and save.

The entities then appear in Home Assistant automatically. The [Home Assistant guide](https://github.com/stone17/myvehicle-dashboard-for-toyota/blob/main/docs/home-assistant.md) lists them all and has example automations.

## Updates

Home Assistant tells you when an update is available. Versions with a fourth number, such as `0.7.1.1`, contain the same dashboard with a newer pytoyoda, the library that talks to Toyota. Install these soon if the dashboard has stopped getting data, because Toyota changes its service from time to time.

## Backups

All data of the dashboard is part of the app's Home Assistant backup: trips, settings, accounts and your encrypted Toyota login. The key for that encryption is included as well, so keep your backups safe. The app stops for a moment while it is being backed up.

From version 0.8.0 on, the dashboard saves a copy of its database before you import another one. These *Saved Copies* are not part of the backup, because they would only make it larger. After you restore a backup, the list of copies is empty.

## Already Running the Dashboard in Docker?

Use one or the other. Two running at once fetch the same data from Toyota twice and overwrite each other's MQTT messages. The app starts with an empty database. From version 0.8.0 on, you can take your trips and readings with you: click **Export Database** under **Settings → Database** in the old dashboard, then **Import Database** in the app. Settings, passwords and accounts are not included, so set them up again.

## Help

Please report problems in the [dashboard's repository](https://github.com/stone17/myvehicle-dashboard-for-toyota/issues) and include the text from the app's **Log** tab. Remove personal details first.
