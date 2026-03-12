# WAPS — Wildfire Alert & Prediction System

A web-based wildfire alert service that delivers timely, personalized warnings based on real-time wildfire and weather data. Built for the YAIS competition.

## Features

- **Location-based monitoring** — Grant location access to get alerts for your area
- **Wind direction prediction** — Uses weather data to predict if fire is moving toward you
- **Customizable alerts** — Set distance threshold and minimum fire size
- **Real-time data** — CAL FIRE incidents and NOAA Weather.gov

## Quick Start

```bash
cd wildfire-waps
python -m venv venv
source venv/bin/activate   # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser   # Optional, for admin
python manage.py runserver
```

Open http://127.0.0.1:8000/ (or use `runserver 8080` if port 8000 is in use)

## How It Works

1. **Register** with your email (and optional phone)
2. **Set your location** — Use "Update My Location" on the dashboard or enter coordinates in Settings
3. **Configure alerts** — Choose how close a fire must be and minimum size
4. **Get alerts** — When a fire meets your criteria and wind may blow it toward you, you'll see an alert

## Data Sources

- [CAL FIRE Incidents](https://www.fire.ca.gov/incidents)
- [NOAA Weather.gov](https://www.weather.gov)

## Project Structure

```
wildfire-waps/
├── waps/           # Django project settings
├── alerts/         # Main app: models, views, services
├── templates/      # HTML templates
├── static/         # Static assets
└── requirements.txt
```

## License

See LICENSE file.
