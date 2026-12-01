# Satellite-Tracker

### Running the Program

Before running the satellite tracker, open your terminal and navigate to the project folder. Activate the virtual environment and install the required libraries:

```bash
source .venv/bin/activate
python -m pip install requests pandas numpy matplotlib
```

Once the setup is complete, run the program using:

```bash
python main.py
```

The program will then prompt you to select a time zone, city, and date range before retrieving satellite data from NASA SSCWeb and displaying the results.
