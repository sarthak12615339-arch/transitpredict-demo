TRANSITPREDICT – Passenger auto-selection prototype

DEPLOYMENT
1. Create a GitHub repository.
2. Upload app.py, requirements.txt, render.yaml, and the static folder.
3. In Render, create a Blueprint from that repository (or a Web Service).
4. Build command: pip install -r requirements.txt
5. Start command: gunicorn app:app
6. Open the HTTPS website URL Render gives you on all phones.

FOUR-PHONE DEMO
- All phones use same session code: VITDEMO.
- Bus phones: choose Bus device; enter bus numbers 291, 19, 42.
- Enter comma-separated route labels on each bus phone, e.g. Swargate, Deccan, VIT Pune.
- Tap Start sharing GPS and allow location access.
- Passenger phone: choose Passenger; enter a destination that exactly matches one route label, e.g. Deccan; tap Find my bus.
- The passenger page gets its own GPS location and displays only one selected bus.
- It refreshes every 4 seconds and can switch to a different bus if its estimated ETA is at least 2 minutes better.

IMPORTANT LIMITATIONS
- Demo only; no official PMPML connection.
- Destination eligibility is simple text matching against route labels entered manually on bus devices.
- ETA is a rough straight-line-distance estimate assuming 20 km/h. It is not a road-route ETA and must not be presented as accurate.
- One bus marker is displayed on the passenger map.
- GPS sharing requires permission, internet, and HTTPS.
- Map tiles and destination lookup rely on external internet services.
- In-memory server data can reset when the service restarts.
- Use location sharing only with consent.
