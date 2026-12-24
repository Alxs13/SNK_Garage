# SNK Bridge — experimental local companion

This optional companion is for a computer with an authorized, compatible USB serial ELM327/STN adapter. It does not support arbitrary ECU commands, programming, key services, remote access, or Bluetooth Classic. SNK Garage's direct BLE and USB options remain independent.

## Requirements
- Python 3.9+ and a compatible local serial adapter/driver.
- Install pyserial: `python -m pip install pyserial`.
- Download `snk_bridge.py` from this folder.
- Select the actual serial port on your computer. Do not guess wiring, power, or pinouts.

With the vehicle stationary and authorized, run:

```
python snk_bridge.py --port YOUR_SERIAL_PORT --baud 38400
```

Confirm the local authorization prompt. Open SNK Garage on the **same computer**, select the actual vehicle and Engineering, confirm authorization, paste the temporary pairing token into Hardware Manager, and press Connect Bridge. Stop the session before changing vehicles. Ctrl+C stops the companion. Keep the token private; restart the companion to rotate it.

The server listens on 127.0.0.1:8765 only; do not expose it through a proxy, tunnel or network forwarding. It accepts only the configured GitHub Pages origin and temporary bearer token. The browser may refuse HTTP loopback access from HTTPS or require local network permission. Do not disable browser security to work around a refusal. This initial implementation has not been validated on physical adapters or browsers. On a phone, use direct compatible BLE instead.

The only data operations are GET /v1/status and GET /v1/sample; the latter reads a fixed list of standard engine PIDs. No raw commands, ECU writes or DTC clearing are exposed. Bridge does not support DTC acquisition; direct USB/BLE does. Measurements are approximate and collected sequentially, not synchronized. Neither the service nor application is a safety-critical instrument. Do not operate the app while driving.

The companion does not persist measurements; saving a completed session in Garage stores it locally in the existing vehicle record. The companion does not access existing Garage documents.
