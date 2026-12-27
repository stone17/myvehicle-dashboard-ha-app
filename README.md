# Dashboard for Toyota Vehicles: Home Assistant App

This repository lets you install the [Dashboard for Toyota Vehicles](https://github.com/stone17/myvehicle-dashboard-for-toyota) as a Home Assistant app (formerly called add-on).

The dashboard shows your car's live status, trip history with maps and driving statistics in its own web interface, and can publish the data to Home Assistant over MQTT. It is an independent project and not affiliated with Toyota.

## Installation

You need Home Assistant OS on `amd64` or `aarch64` (e.g. a Raspberry Pi 4 or 5). Home Assistant installed as a plain Docker container cannot run apps; use the [Docker image](https://github.com/stone17/myvehicle-dashboard-for-toyota#quick-start) there.

1.  Add this repository to Home Assistant:

    [![Add this repository to your Home Assistant](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2Fstone17%2Fmyvehicle-dashboard-ha-app)

    Or open the app store in Home Assistant, choose **Repositories** in the menu at the top right and enter `https://github.com/stone17/myvehicle-dashboard-ha-app`.

2.  Install **Dashboard for Toyota Vehicles** and start it.
3.  Click **Open Web UI** (or turn on **Show in sidebar**) and enter your Toyota connected services credentials under **Settings**.

The [documentation](dashboard_for_toyota/DOCS.md) explains the first setup, MQTT and the options. It is also on the app's **Documentation** tab in Home Assistant.

## Problems and Ideas

Please report them in the [dashboard's repository](https://github.com/stone17/myvehicle-dashboard-for-toyota/issues). This repository only contains the files Home Assistant needs.

## How Updates Work

The app runs the dashboard's published Docker image. A [daily job](.github/workflows/update-version.yml) checks which version the image has and writes a new one to `dashboard_for_toyota/config.yaml` and `CHANGELOG.md`. Home Assistant then offers the update. There is nothing to do here for a new release.

Versions with a fourth number, such as `0.7.1.1`, contain the same dashboard with a newer [pytoyoda](https://pypi.org/project/pytoyoda/), the library that talks to Toyota.
