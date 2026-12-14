// MargRaksha - English Only Accident Safety Dashboard

document.addEventListener("DOMContentLoaded", () => {
    const $ = id => document.getElementById(id);

    let locationUrl = "";
    let lat = null;
    let lon = null;
    let city = "";
    let accidentMap = null;
    let trendChart = null;
    let hotspotData = [];

    // SECTION NAVIGATION

    function showSection(section, updateAddress = true) {
        if (!section) return;

        document.querySelectorAll("main > section").forEach(item => {
            item.classList.add("hidden");
        });

        section.classList.remove("hidden");

        if (updateAddress && section.id) {
            history.replaceState(null, "", "#" + section.id);
        }

        requestAnimationFrame(() => {
            section.scrollIntoView({
                behavior: "smooth",
                block: "start"
            });

            if (section.id === "accidentHotspots" && accidentMap) {
                setTimeout(() => accidentMap.invalidateSize(), 180);
            }
        });
    }

    document.querySelectorAll('a[href^="#"]').forEach(link => {
        link.addEventListener("click", event => {
            const target = $(link.getAttribute("href").slice(1));

            if (!target) return;

            event.preventDefault();
            showSection(target);
        });
    });

    if ($("startButton")) {
        $("startButton").addEventListener("click", () => {
            showSection($("formSection"));
        });
    }

    if ($("formHomeButton")) {
        $("formHomeButton").addEventListener("click", () => {
            showSection($("dashboard"));
        });
    }

    if ($("resultHomeButton")) {
        $("resultHomeButton").addEventListener("click", () => {
            showSection($("dashboard"));
        });
    }

    if ($("againButton")) {
        $("againButton").addEventListener("click", () => {
            $("predictionForm")?.reset();

            if ($("errorMessage")) {
                $("errorMessage").textContent = "";
            }

            showSection($("formSection"));
        });
    }

    const initialId = window.location.hash.slice(1);

    showSection(
        (initialId && $(initialId)) || $("dashboard"),
        false
    );


    // ACCIDENT SEVERITY PREDICTION

    if ($("predictionForm")) {
        $("predictionForm").addEventListener("submit", async event => {
            event.preventDefault();

            const error = $("errorMessage");
            const button = $("predictButton");

            if (error) error.textContent = "";

            const timeValue = $("hour")?.value;

            if (!timeValue) {
                if (error) {
                    error.textContent = "Please select accident time.";
                }
                return;
            }

            const hour = Number(timeValue.split(":")[0]);
            const lanes = Number($("lanes")?.value);
            const vehicles = Number($("vehicles_involved")?.value);
            const visibility = Number($("visibility")?.value);

            if (
                !Number.isInteger(hour) ||
                hour < 0 ||
                hour > 23 ||
                !Number.isInteger(lanes) ||
                lanes < 1 ||
                !Number.isInteger(vehicles) ||
                vehicles < 1 ||
                !Number.isFinite(visibility) ||
                visibility < 0
            ) {
                if (error) {
                    error.textContent = "Please enter valid accident details.";
                }
                return;
            }

            const signal = (
                $("traffic_signal")?.value || ""
            ).toLowerCase();

            // Keep the Flask model payload unchanged.
            const payload = {
                area: $("area")?.value,
                road_type: $("road_type")?.value,
                lanes: lanes,
                weather: $("weather")?.value,
                traffic_density: $("traffic_density")?.value,
                traffic_signal: ["present", "functioning"].includes(signal)
                    ? "Yes"
                    : "No",
                hour: hour,
                visibility: String(visibility),
                vehicles_involved: vehicles
            };

            if (button) {
                button.disabled = true;
                button.textContent = "Predicting...";
            }

            try {
                const response = await fetch("/predict", {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify(payload)
                });

                const data = await response.json();

                if (!response.ok) {
                    throw new Error(
                        data.details ||
                        data.error ||
                        "Prediction failed."
                    );
                }

                const severity = String(
                    data.severity || data.prediction || "Unknown"
                ).toLowerCase();

                if ($("severityBadge")) {
                    $("severityBadge").textContent =
                        severity.charAt(0).toUpperCase() +
                        severity.slice(1);
                }

                const messages = {
                    fatal:
                        "The model predicts fatal severity. This is not a certainty. Follow safety guidance.",

                    major:
                        "The model predicts major severity. Drive carefully and follow safety precautions.",

                    minor:
                        "The model predicts minor severity. Always follow road-safety rules."
                };

                if ($("riskText")) {
                    $("riskText").textContent =
                        messages[severity] || "Prediction received.";
                }

                if ($("resultArea")) {
                    $("resultArea").textContent = payload.area;
                }

                if ($("conditionVehicles")) {
                    $("conditionVehicles").textContent =
                        payload.vehicles_involved;
                }

                if ($("conditionWeather")) {
                    $("conditionWeather").textContent = payload.weather;
                }

                if ($("conditionRoad")) {
                    $("conditionRoad").textContent = payload.road_type;
                }

                if ($("conditionTraffic")) {
                    $("conditionTraffic").textContent =
                        payload.traffic_density;
                }

                const probabilities = data.probabilities || {};

                ["fatal", "major", "minor"].forEach(name => {
                    const rawValue = Number(probabilities[name] ?? 0);

                    const safeValue = Number.isFinite(rawValue)
                        ? Math.max(0, Math.min(100, rawValue))
                        : 0;

                    if ($(name + "Value")) {
                        $(name + "Value").textContent =
                            safeValue.toFixed(1) + "%";
                    }

                    if ($(name + "Bar")) {
                        $(name + "Bar").style.width =
                            safeValue + "%";
                    }
                });

                showSection($("resultSection"));

            } catch (err) {
                if (error) {
                    error.textContent =
                        err.message ||
                        "Could not connect to Flask server.";
                }

                console.error(err);

            } finally {
                if (button) {
                    button.disabled = false;
                    button.textContent = "Predict Accident Severity";
                }
            }
        });
    }


    // DEVICE LOCATION

    function getPosition() {
        return new Promise((resolve, reject) => {
            if (!navigator.geolocation) {
                reject(
                    new Error("Your browser does not support location.")
                );
                return;
            }

            navigator.geolocation.getCurrentPosition(
                resolve,
                reject,
                {
                    enableHighAccuracy: true,
                    timeout: 15000,
                    maximumAge: 0
                }
            );
        });
    }

    function locationError(error) {
        if (error.code === 1) {
            return "Location permission denied. Allow location in browser settings.";
        }

        if (error.code === 2) {
            return "Location unavailable. Turn on device location/GPS.";
        }

        if (error.code === 3) {
            return "Location request timed out. Try again.";
        }

        return error.message || "Could not get location.";
    }

    async function getCity(latitude, longitude) {
        try {
            const url = new URL(
                "https://nominatim.openstreetmap.org/reverse"
            );

            url.search = new URLSearchParams({
                format: "jsonv2",
                lat: latitude,
                lon: longitude,
                zoom: "10",
                addressdetails: "1"
            });

            const response = await fetch(url);

            if (!response.ok) {
                throw new Error("City lookup failed.");
            }

            const address = (await response.json()).address || {};

            return (
                address.city ||
                address.town ||
                address.village ||
                address.municipality ||
                address.county ||
                address.state ||
                "City name unavailable"
            );

        } catch (error) {
            console.warn(error);
            return "City name unavailable";
        }
    }

    async function updateLocation() {
        const button = $("locationBtn");

        if (!button) return;

        button.disabled = true;

        if ($("locationStatus")) {
            $("locationStatus").textContent =
                "Getting your location...";
        }

        try {
            const position = await getPosition();

            lat = position.coords.latitude;
            lon = position.coords.longitude;

            locationUrl =
                `https://www.google.com/maps?q=${lat},${lon}`;

            city = await getCity(lat, lon);

            if ($("locationStatus")) {
                $("locationStatus").textContent =
                    `Coordinates: ${lat.toFixed(5)}, ${lon.toFixed(5)}`;
            }

            if ($("locationCity")) {
                $("locationCity").textContent =
                    "Detected city/area: " + city;
            }

            if ($("mapsLink")) {
                $("mapsLink").href = locationUrl;
                $("mapsLink").hidden = false;
            }

            [
                "shareLocationBtn",
                "whatsappLocationBtn",
                "smsLocationBtn"
            ].forEach(id => {
                if ($(id)) $(id).disabled = false;
            });

            await loadWeather(lat, lon, city);

        } catch (error) {
            if ($("locationStatus")) {
                $("locationStatus").textContent =
                    locationError(error);
            }

        } finally {
            button.disabled = false;
        }
    }

    if ($("locationBtn")) {
        $("locationBtn").addEventListener("click", updateLocation);
    }


    // SHARE LOCATION

    if ($("shareLocationBtn")) {
        $("shareLocationBtn").addEventListener(
            "click",
            async () => {
                if (!locationUrl) return;

                const text =
                    `I may need help. My current location is: ${locationUrl}`;

                try {
                    if (navigator.share) {
                        await navigator.share({
                            title: "Emergency SOS Location",
                            text: text,
                            url: locationUrl
                        });

                    } else if (
                        navigator.clipboard &&
                        window.isSecureContext
                    ) {
                        await navigator.clipboard.writeText(text);

                        if ($("locationStatus")) {
                            $("locationStatus").textContent =
                                "Location copied. Paste it into your messaging app.";
                        }

                    } else {
                        window.prompt("Copy your location:", text);
                    }

                } catch (error) {
                    if (error.name !== "AbortError") {
                        window.prompt("Copy your location:", text);
                    }
                }
            }
        );
    }

    if ($("whatsappLocationBtn")) {
        $("whatsappLocationBtn").addEventListener("click", () => {
            if (!locationUrl) return;

            const text = encodeURIComponent(
                `I may need help. My current location is: ${locationUrl}`
            );

            window.open(
                `https://wa.me/?text=${text}`,
                "_blank",
                "noopener,noreferrer"
            );
        });
    }

    if ($("smsLocationBtn")) {
        $("smsLocationBtn").addEventListener("click", () => {
            if (!locationUrl) return;

            const text = encodeURIComponent(
                `I may need help. My current location is: ${locationUrl}`
            );

            window.location.href = `sms:?body=${text}`;
        });
    }


    // WEATHER

    const weatherDescriptions = {
        0: "Clear sky",
        1: "Mainly clear",
        2: "Partly cloudy",
        3: "Overcast",
        45: "Fog",
        48: "Freezing fog",
        51: "Light drizzle",
        53: "Drizzle",
        55: "Heavy drizzle",
        61: "Light rain",
        63: "Rain",
        65: "Heavy rain",
        71: "Light snow",
        73: "Snow",
        75: "Heavy snow",
        80: "Rain showers",
        81: "Moderate rain showers",
        82: "Heavy rain showers",
        95: "Thunderstorm",
        96: "Thunderstorm with hail",
        99: "Severe thunderstorm"
    };

    async function loadWeather(latitude, longitude, place) {
        if ($("weatherLocation")) {
            $("weatherLocation").textContent =
                "Loading weather for " +
                (place || "your location") +
                "...";
        }

        if ($("weatherWarning")) {
            $("weatherWarning").textContent = "";
        }

        try {
            const url = new URL(
                "https://api.open-meteo.com/v1/forecast"
            );

            url.search = new URLSearchParams({
                latitude: latitude,
                longitude: longitude,
                current:
                    "temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m",
                timezone: "auto"
            });

            const response = await fetch(url);

            if (!response.ok) {
                throw new Error("Weather service unavailable.");
            }

            const current = (await response.json()).current;

            if (!current) {
                throw new Error("Weather data unavailable.");
            }

            const code = Number(current.weather_code);

            if ($("weatherLocation")) {
                $("weatherLocation").textContent =
                    "Current weather for " + place;
            }

            if ($("weatherInfo")) {
                const rows = [
                    [
                        "Temperature",
                        `${current.temperature_2m} °C`
                    ],
                    [
                        "Weather",
                        weatherDescriptions[code] || "Unknown"
                    ],
                    [
                        "Humidity",
                        `${current.relative_humidity_2m} %`
                    ],
                    [
                        "Wind Speed",
                        `${current.wind_speed_10m} km/h`
                    ]
                ];

                $("weatherInfo").replaceChildren(
                    ...rows.map(([label, value]) => {
                        const p = document.createElement("p");
                        p.textContent = `${label}: ${value}`;
                        return p;
                    })
                );
            }

            const tips = [];

            if (
                [51, 53, 55, 61, 63, 65, 80, 81, 82].includes(code)
            ) {
                tips.push(
                    "Rain: reduce speed, keep a safe distance and avoid sudden braking."
                );
            }

            if ([45, 48].includes(code)) {
                tips.push(
                    "Fog: use low-beam headlights and drive slowly."
                );
            }

            if ([95, 96, 99].includes(code)) {
                tips.push(
                    "Thunderstorm: stop in a safe place and avoid unnecessary travel."
                );
            }

            if (Number(current.wind_speed_10m) >= 40) {
                tips.push(
                    "Strong wind: reduce speed and take extra care."
                );
            }

            if (!tips.length) {
                tips.push(
                    "Wear a helmet/seat belt, follow speed limits and do not use your phone while driving."
                );
            }

            if ($("weatherWarning")) {
                $("weatherWarning").textContent =
                    "Safety precautions: " + tips.join(" ");
            }

        } catch (error) {
            console.error(error);

            if ($("weatherWarning")) {
                $("weatherWarning").textContent =
                    "Weather could not be loaded. Check your internet connection and try again.";
            }
        }
    }

    if ($("weatherBtn")) {
        $("weatherBtn").addEventListener("click", async () => {
            const button = $("weatherBtn");

            button.disabled = true;

            try {
                if (lat === null || lon === null) {
                    const position = await getPosition();

                    lat = position.coords.latitude;
                    lon = position.coords.longitude;

                    city = await getCity(lat, lon);

                    if ($("locationCity")) {
                        $("locationCity").textContent =
                            "Detected city/area: " + city;
                    }

                    locationUrl =
                        `https://www.google.com/maps?q=${lat},${lon}`;

                    if ($("mapsLink")) {
                        $("mapsLink").href = locationUrl;
                        $("mapsLink").hidden = false;
                    }

                    [
                        "shareLocationBtn",
                        "whatsappLocationBtn",
                        "smsLocationBtn"
                    ].forEach(id => {
                        if ($(id)) $(id).disabled = false;
                    });
                }

                await loadWeather(lat, lon, city);

            } catch (error) {
                if ($("weatherLocation")) {
                    $("weatherLocation").textContent =
                        "Allow location permission to get local weather.";
                }

                if ($("weatherWarning")) {
                    $("weatherWarning").textContent =
                        locationError(error);
                }

            } finally {
                button.disabled = false;
            }
        });
    }


    // ALTERNATIVE ROUTE

    if ($("findRouteBtn")) {
        $("findRouteBtn").addEventListener("click", () => {
            const destination = $("destination")?.value.trim();
            const routeStatus = $("routeStatus");

            if (!destination) {
                if (routeStatus) {
                    routeStatus.textContent =
                        "Please enter your destination.";
                }
                return;
            }

            if (!navigator.geolocation) {
                if (routeStatus) {
                    routeStatus.textContent =
                        "Location is not supported by this browser.";
                }
                return;
            }

            if (routeStatus) {
                routeStatus.textContent =
                    "Getting your current location...";
            }

            navigator.geolocation.getCurrentPosition(
                position => {
                    const routeLat = position.coords.latitude;
                    const routeLon = position.coords.longitude;

                    const mapsUrl =
                        "https://www.google.com/maps/dir/?api=1" +
                        "&origin=" + routeLat + "," + routeLon +
                        "&destination=" + encodeURIComponent(destination) +
                        "&travelmode=driving";

                    if (routeStatus) {
                        routeStatus.textContent =
                            "Google Maps is opening. Check the available routes and live traffic.";
                    }

                    if ($("trafficWarning")) {
                        $("trafficWarning").textContent =
                            "🚦 Please check live traffic conditions in Google Maps before starting your journey.";
                    }

                    window.open(
                        mapsUrl,
                        "_blank",
                        "noopener,noreferrer"
                    );
                },
                () => {
                    if (routeStatus) {
                        routeStatus.textContent =
                            "Unable to get location. Please allow location access.";
                    }
                },
                {
                    enableHighAccuracy: true,
                    timeout: 10000
                }
            );
        });
    }


    // ACCIDENT TREND CHART

    const trendCanvas = $("accidentTrendChart");

    if (trendCanvas) {
        const trendStatus = $("trendStatus");

        if (typeof Chart === "undefined") {
            if (trendStatus) {
                trendStatus.textContent =
                    "Chart.js library could not load. Check your internet connection.";
            }

        } else {
            fetch("/api/accident-trends")
                .then(response => {
                    if (!response.ok) {
                        throw new Error(
                            "Could not load accident trend data."
                        );
                    }

                    return response.json();
                })
                .then(data => {
                    if (!Array.isArray(data) || data.length === 0) {
                        throw new Error(
                            "No accident trend data available."
                        );
                    }

                    const labels = data.map(item => item.month);

                    const minorData = data.map(
                        item => Number(item.minor || 0)
                    );

                    const majorData = data.map(
                        item => Number(item.major || 0)
                    );

                    const fatalData = data.map(
                        item => Number(item.fatal || 0)
                    );

                    trendChart = new Chart(trendCanvas, {
                        type: "line",

                        data: {
                            labels: labels,

                            datasets: [
                                {
                                    label: "Minor Accidents",
                                    data: minorData,
                                    borderColor: "#16a34a",
                                    backgroundColor: "#16a34a",
                                    tension: 0.3
                                },
                                {
                                    label: "Major Accidents",
                                    data: majorData,
                                    borderColor: "#f59e0b",
                                    backgroundColor: "#f59e0b",
                                    tension: 0.3
                                },
                                {
                                    label: "Fatal Accidents",
                                    data: fatalData,
                                    borderColor: "#dc2626",
                                    backgroundColor: "#dc2626",
                                    tension: 0.3
                                }
                            ]
                        },

                        options: {
                            responsive: true,
                            maintainAspectRatio: false,

                            plugins: {
                                title: {
                                    display: true,
                                    text: "Monthly Accident Trends"
                                },

                                legend: {
                                    display: true,
                                    position: "bottom"
                                }
                            },

                            scales: {
                                x: {
                                    title: {
                                        display: true,
                                        text: "Month"
                                    }
                                },

                                y: {
                                    beginAtZero: true,

                                    title: {
                                        display: true,
                                        text: "Number of Accidents"
                                    }
                                }
                            }
                        }
                    });

                    if (trendStatus) {
                        trendStatus.textContent =
                            "Accident trend chart loaded successfully.";
                    }
                })
                .catch(error => {
                    console.error("Accident trend error:", error);

                    if (trendStatus) {
                        trendStatus.textContent =
                            "Unable to load accident trend chart. Check the API and try again.";
                    }
                });
        }
    }


    // ACCIDENT HOTSPOT MAP

    const accidentMapElement = $("accidentMap");

    if (accidentMapElement && typeof L !== "undefined") {
        accidentMap = L.map("accidentMap", {
            attributionControl: true
        }).setView([20.5937, 78.9629], 5);

        accidentMap.attributionControl.setPrefix(false);

        L.tileLayer(
            "https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png",
            {
                attribution: "&copy; OpenStreetMap contributors"
            }
        ).addTo(accidentMap);

        fetch("/api/accident-hotspots")
            .then(response => {
                if (!response.ok) {
                    throw new Error(
                        "Could not load accident hotspot data."
                    );
                }

                return response.json();
            })
            .then(locations => {
                if (!Array.isArray(locations)) {
                    throw new Error("Unexpected data format.");
                }

                hotspotData = locations;
                renderHotspots();
            })
            .catch(error => {
                console.error(
                    "Error loading accident locations:",
                    error
                );

                const mapMessage = document.createElement("p");

                mapMessage.textContent =
                    "Unable to load accident hotspot data. Please try again.";

                accidentMapElement.appendChild(mapMessage);
            });
    }


    // RENDER HOTSPOTS

    function renderHotspots() {
        if (!accidentMap || typeof L === "undefined") return;

        if (accidentMap._hotspotLayer) {
            accidentMap.removeLayer(
                accidentMap._hotspotLayer
            );
        }

        const markerLayer = L.layerGroup();

        hotspotData.forEach(spot => {
            const latitude = Number(spot.latitude);
            const longitude = Number(spot.longitude);

            if (
                !Number.isFinite(latitude) ||
                !Number.isFinite(longitude) ||
                latitude < -90 ||
                latitude > 90 ||
                longitude < -180 ||
                longitude > 180
            ) {
                return;
            }

            const minor = Number(spot.minor_count || 0);
            const major = Number(spot.major_count || 0);
            const fatal = Number(spot.fatal_count || 0);

            let markerColor = "green";

            if (fatal > 0 && fatal >= major && fatal >= minor) {
                markerColor = "red";

            } else if (major > 0 && major >= minor) {
                markerColor = "orange";
            }

            const markerIcon = L.divIcon({
                className: "custom-accident-marker",

                html: `
                    <div style="
                        background-color:${markerColor};
                        width:18px;
                        height:18px;
                        border:2px solid white;
                        border-radius:50%;
                        box-shadow:0 0 5px #333;
                    "></div>
                `,

                iconSize: [22, 22],
                iconAnchor: [11, 11]
            });

            const marker = L.marker(
                [latitude, longitude],
                { icon: markerIcon }
            ).addTo(markerLayer);

            const popup = document.createElement("div");

            [
                ["City", spot.city ?? "Unknown"],
                ["Total accidents", spot.accident_count ?? 0],
                ["🟢 Minor accidents", minor],
                ["🟠 Major accidents", major],
                ["🔴 Fatal accidents", fatal]
            ].forEach(([label, value]) => {
                const line = document.createElement("div");

                line.textContent = `${label}: ${value}`;

                popup.appendChild(line);
            });

            marker.bindPopup(popup);
        });

        markerLayer.addTo(accidentMap);

        accidentMap._hotspotLayer = markerLayer;
    }

});