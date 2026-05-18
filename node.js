const fetch = require('node-fetch');

async function getWeather(city) {
    const response = await fetch('https://weather-mcp.cfapps.eu10-004.hana.ondemand.com/mcp', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ method: 'getWeather', params: { city } })
    });
    const data = await response.json();
    console.log(data);
}

getWeather('Pune');