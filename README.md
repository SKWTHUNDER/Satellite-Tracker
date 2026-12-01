# Satellite-Tracker

### Running the Program

Open Terminal and navigate to the project folder. On a Mac, type `cd ` (with a space after it), drag the `Satellite-Pass-Predictor` folder into the Terminal window, and press Enter.

Next, activate the virtual environment and install the required libraries:

```bash
source .venv/bin/activate
python -m pip install requests pandas numpy matplotlib
```

Once setup is complete, run the program:

```bash
python main.py
```

The program will prompt you to select a time zone, city, and date range before retrieving satellite data from NASA SSCWeb and displaying the results.
