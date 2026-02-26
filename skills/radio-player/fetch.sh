#!/bin/bash
# Force IPv4, max time 10s, fail silently, output JSON
QUERY="$1"
curl -s -4 -m 10 "http://de1.api.radio-browser.info/json/stations/search?${QUERY}"
